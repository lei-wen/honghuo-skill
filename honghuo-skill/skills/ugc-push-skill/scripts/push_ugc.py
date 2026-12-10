#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UGC 自动推单(红火云 addRcmd)

职责：
  1. 读取用户/上下文提供的推单 JSON。
  2. 按 addRcmd 接口字段做严格校验与强映射（中文玩法/选项 -> API 代码）。
  3. 逐条推送到红火云，输出 p_uuid、机审结果、黑名单词。

用法：
  # 仅校验 + 打印将发送的 payload(默认，不联网)
  python3 push_ugc.py plans.json

  # 确认后真正推送
  python3 push_ugc.py plans.json --send

  # 结果落盘
  python3 push_ugc.py plans.json --send --out result.json

输入支持三种形态：
  1) 单个方案对象            {...}
  2) 方案数组               [{...}, {...}]
  3) {"records": [...]}     （也兼容 "plans" / "data" 数组）

鉴权（只从本地环境变量读取，脚本不内置任何密钥）：
  --send 时必填：
    MCN_API_APP_ID / MCN_API_APP_SECRET / MCN_API_ACCESS_TOKEN
  可选：
    MCN_API_BASE_URL / MCN_API_TIMEOUT / MCN_API_MAX_MATCHES
"""

import argparse
import json
import os
import random
import re
import string
import sys
import urllib.error
import urllib.request

DEFAULT_URL = "https://api.17honghuoyun.com/api/feishu/addRcmd"

ENV_APP_ID = "MCN_API_APP_ID"
ENV_APP_SECRET = "MCN_API_APP_SECRET"
ENV_ACCESS_TOKEN = "MCN_API_ACCESS_TOKEN"

# 鉴权值不设默认值：--send 时从本地环境变量读取，缺失即报错
APP_ID = ""
APP_SECRET = ""
ACCESS_TOKEN = ""
BASE_URL = os.environ.get("MCN_API_BASE_URL", DEFAULT_URL)
TIMEOUT = float(os.environ.get("MCN_API_TIMEOUT", "30"))
MAX_MATCHES = int(os.environ.get("MCN_API_MAX_MATCHES", "6"))

HEADERS = {
    "User-Agent": "none-browser itou_request project 1.0",
    "Accept-Encoding": "gzip",
}


def load_credentials():
    """从本地环境变量读取鉴权信息；缺失时抛出 ValidationError。"""
    missing = [
        name
        for name in (ENV_APP_ID, ENV_APP_SECRET, ENV_ACCESS_TOKEN)
        if not os.environ.get(name, "").strip()
    ]
    if missing:
        raise ValidationError(
            "缺少鉴权环境变量: %s; 请先在本地 shell export 后重试"
            "(不要把密钥写进代码、JSON 或结果文件)。" % ", ".join(missing)
        )
    return (
        os.environ[ENV_APP_ID].strip(),
        os.environ[ENV_APP_SECRET].strip(),
        os.environ[ENV_ACCESS_TOKEN].strip(),
    )

# ---------------------------------------------------------------------------
# 玩法与选项映射（与 match_ugc_write_source1.py 完全一致：中文 -> API 代码）
# ---------------------------------------------------------------------------
SPORTTERY_OPTIONS = {
    "SportteryNWDL": {"胜": "3", "平": "1", "负": "0"},
    "SportteryWDL": {"让胜": "3", "让平": "1", "让负": "0"},
    "SportteryHalfFull": {
        "胜胜": "33",
        "胜平": "31",
        "胜负": "30",
        "平胜": "13",
        "平平": "11",
        "平负": "10",
        "负胜": "03",
        "负平": "01",
        "负负": "00",
    },
    "SportteryScore": {
        "1:0": "10",
        "2:0": "20",
        "2:1": "21",
        "3:0": "30",
        "3:1": "31",
        "3:2": "32",
        "4:0": "40",
        "4:1": "41",
        "4:2": "42",
        "5:0": "50",
        "5:1": "51",
        "5:2": "52",
        "胜其他": "43",
        "0:0": "00",
        "1:1": "11",
        "2:2": "22",
        "3:3": "33",
        "平其他": "44",
        "0:1": "01",
        "0:2": "02",
        "1:2": "12",
        "0:3": "03",
        "1:3": "13",
        "2:3": "23",
        "0:4": "04",
        "1:4": "14",
        "2:4": "24",
        "0:5": "05",
        "1:5": "15",
        "2:5": "25",
        "负其他": "34",
    },
    "SportteryTotalGoals": {
        "0": "0",
        "1": "1",
        "2": "2",
        "3": "3",
        "4": "4",
        "5": "5",
        "6": "6",
        "7+": "7",
    },
}

# 常见口语别名 -> 标准中文标签（再走中文 -> 代码映射）
OPTION_ALIASES = {
    "SportteryNWDL": {
        "主胜": "胜",
        "主队胜": "胜",
        "平局": "平",
        "主负": "负",
        "客胜": "负",
        "客队胜": "负",
    },
    "SportteryWDL": {
        "让球胜": "让胜",
        "让球平": "让平",
        "让球负": "让负",
    },
    "SportteryTotalGoals": {
        "7+球": "7+",
    },
}

# 玩法别名（大小写不敏感） -> 标准 lottery_type
LOTTERY_TYPE_ALIASES = {
    "sportterynwdl": "SportteryNWDL",
    "胜平负": "SportteryNWDL",
    "spf": "SportteryNWDL",
    "nwdl": "SportteryNWDL",
    "sportterywdl": "SportteryWDL",
    "让球胜平负": "SportteryWDL",
    "让球": "SportteryWDL",
    "rqspf": "SportteryWDL",
    "wdl": "SportteryWDL",
    "sportteryscore": "SportteryScore",
    "比分": "SportteryScore",
    "波胆": "SportteryScore",
    "bf": "SportteryScore",
    "score": "SportteryScore",
    "sportteryhalffull": "SportteryHalfFull",
    "半全场": "SportteryHalfFull",
    "bcq": "SportteryHalfFull",
    "halffull": "SportteryHalfFull",
    "sportterytotalgoals": "SportteryTotalGoals",
    "总进球": "SportteryTotalGoals",
    "进球数": "SportteryTotalGoals",
    "zjq": "SportteryTotalGoals",
    "totalgoals": "SportteryTotalGoals",
}

TOP_KEYS = ("article_id", "creator_uid", "price", "title", "content", "matches")
MATCH_KEYS = ("match_id2", "play_option")
PLAY_KEYS = ("lottery_type", "option")


class ValidationError(Exception):
    """输入不符合 addRcmd 字段约定。"""


def _fail(path, message):
    raise ValidationError("%s: %s" % (path, message))


def _as_text(value, path, allow_number=False):
    if isinstance(value, bool) or value is None:
        _fail(path, "必须是字符串")
    if isinstance(value, str):
        text = value.strip()
    elif allow_number and isinstance(value, (int, float)):
        text = str(value).strip()
    else:
        _fail(path, "必须是字符串")
    if not text:
        _fail(path, "不能为空")
    return text


def normalize_price(value):
    if isinstance(value, bool) or value is None:
        _fail("price", "必须是数字或数字字符串")
    if isinstance(value, (int, float)):
        text = format(value, "g")
    elif isinstance(value, str):
        text = value.strip()
    else:
        _fail("price", "必须是数字或数字字符串")
    if not re.fullmatch(r"\d+(\.\d+)?", text):
        _fail("price", "必须是数字（字符串形式），当前为 %r" % (value,))
    return text


def normalize_lottery_type(value, path):
    if isinstance(value, bool) or value is None:
        _fail(path, "缺失或类型错误")
    text = str(value).strip()
    if not text:
        _fail(path, "不能为空")
    key = text.lower()
    if key in LOTTERY_TYPE_ALIASES:
        return LOTTERY_TYPE_ALIASES[key]
    _fail(
        path,
        "未知玩法 %r；可用值: %s" % (text, "、".join(sorted(set(LOTTERY_TYPE_ALIASES.values())))),
    )


def _split_option_tokens(raw, path):
    """把 "胜、平" / ["2:1", "1:0"] / 3 等统一拆成 token 列表。"""
    if isinstance(raw, bool) or raw is None:
        _fail(path, "option 不能为空")
    if isinstance(raw, (str, int, float)):
        raw = [raw]
    if not isinstance(raw, list):
        _fail(path, "option 必须是字符串数组或分隔字符串")

    tokens = []
    for item in raw:
        if isinstance(item, bool) or item is None:
            _fail(path, "option 含非法元素")
        if isinstance(item, (int, float)):
            tokens.append(str(item))
            continue
        if not isinstance(item, str):
            _fail(path, "option 含非法元素类型 %s" % type(item).__name__)
        text = item.strip()
        if not text:
            continue
        # 兼容 "1 : 0" 这类带空格的比分
        text = re.sub(r"\s*:\s*", ":", text)
        tokens.extend(part for part in re.split(r"[、,，;；/\s]+", text) if part)
    if not tokens:
        _fail(path, "option 不能为空")
    return tokens


def _normalize_token(token):
    return token.strip().replace("：", ":").replace("＋", "+").replace(" ", "")


def normalize_options(lottery_type, raw, path, allow_unknown=False):
    labels = SPORTTERY_OPTIONS[lottery_type]
    aliases = OPTION_ALIASES.get(lottery_type, {})
    valid_codes = set(labels.values())
    result = []
    for token in _split_option_tokens(raw, path):
        key = _normalize_token(token)
        # 比分兼容 1-0 写法
        if lottery_type == "SportteryScore" and re.fullmatch(r"\d+\s*-\s*\d+", key):
            key = key.replace("-", ":")
        key = aliases.get(key, key)
        if key in labels:
            code = labels[key]
        elif key in valid_codes:
            code = key
        elif allow_unknown:
            code = key
        else:
            _fail(
                path,
                "未知选项 %r（%s）；中文可选: %s；代码可选: %s"
                % (token, lottery_type, "、".join(labels.keys()), "、".join(sorted(valid_codes))),
            )
        if code not in result:  # 去重保序
            result.append(code)
    if not result:
        _fail(path, "option 不能为空")
    return result


def normalize_match(raw_match, index, allow_unknown):
    path = "matches[%d]" % index
    if not isinstance(raw_match, dict):
        _fail(path, "必须是对象")

    # 接口字段是 match_id2；输入阶段兼容 match_id 别名，输出只保留 match_id2
    if "match_id2" in raw_match and raw_match.get("match_id2") not in (None, ""):
        match_id = _as_text(raw_match.get("match_id2"), path + ".match_id2", allow_number=True)
    elif "match_id" in raw_match and raw_match.get("match_id") not in (None, ""):
        match_id = _as_text(raw_match.get("match_id"), path + ".match_id", allow_number=True)
    else:
        _fail(path, "缺少 match_id2（比赛ID）")

    raw_plays = raw_match.get("play_option")
    if not isinstance(raw_plays, list) or not raw_plays:
        _fail(path, "play_option 必须是非空数组")

    plays = []
    seen_types = set()
    for j, raw_play in enumerate(raw_plays):
        ppath = "%s.play_option[%d]" % (path, j)
        if not isinstance(raw_play, dict):
            _fail(ppath, "必须是对象")
        lottery_type = normalize_lottery_type(
            raw_play.get("lottery_type", raw_play.get("play")), ppath + ".lottery_type"
        )
        if lottery_type in seen_types:
            _fail(ppath, "同一场比赛的玩法 %s 重复" % lottery_type)
        seen_types.add(lottery_type)
        option = normalize_options(
            lottery_type,
            raw_play.get("option"),
            ppath + ".option",
            allow_unknown=allow_unknown,
        )
        plays.append({"lottery_type": lottery_type, "option": option})

    return {"match_id2": match_id, "play_option": plays}


def generate_article_id():
    """与原项目 generate_numeric_string(24) 一致：24 位数字，首位非 0。"""
    return str(random.randint(1, 9)) + "".join(random.choice(string.digits) for _ in range(23))


def normalize_record(raw, index, allow_unknown):
    path = "records[%d]" % index
    if not isinstance(raw, dict):
        _fail(path, "必须是对象")

    extra_keys = sorted(k for k in raw.keys() if k not in TOP_KEYS)
    dropped = list(extra_keys)

    raw_id = raw.get("article_id")
    article_id = "" if raw_id is None else str(raw_id).strip()
    generated_id = False
    if not article_id:
        article_id = generate_article_id()
        generated_id = True

    creator_uid = _as_text(raw.get("creator_uid"), path + ".creator_uid", allow_number=True)
    price = normalize_price(raw.get("price"))
    title = _as_text(raw.get("title"), path + ".title")
    content = _as_text(raw.get("content"), path + ".content")

    raw_matches = raw.get("matches")
    if not isinstance(raw_matches, list) or not raw_matches:
        _fail(path + ".matches", "必须是非空数组")
    if len(raw_matches) > MAX_MATCHES:
        _fail(
            path + ".matches",
            "最多支持 %d 场，当前 %d 场；请拆成多单" % (MAX_MATCHES, len(raw_matches)),
        )
    matches = [normalize_match(m, i, allow_unknown) for i, m in enumerate(raw_matches)]

    record = {
        "article_id": article_id,
        "creator_uid": creator_uid,
        "price": price,
        "title": title,
        "content": content,
        "matches": matches,
    }
    return record, {"generated_id": generated_id, "dropped": dropped}


def assert_api_shape(record):
    """确保发送出去的对象只含接口字段，避免夹带策略/内部字段。"""
    if tuple(record.keys()) != TOP_KEYS:
        raise AssertionError("顶层字段不符合接口约定: %s" % list(record.keys()))
    for match in record["matches"]:
        if tuple(match.keys()) != MATCH_KEYS:
            raise AssertionError("matches 字段不符合接口约定: %s" % list(match.keys()))
        for play in match["play_option"]:
            if tuple(play.keys()) != PLAY_KEYS:
                raise AssertionError("play_option 字段不符合接口约定: %s" % list(play.keys()))


def load_records(path):
    if path == "-":
        text = sys.stdin.read()
    else:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValidationError("JSON 解析失败: %s" % exc)

    if isinstance(data, list):
        records = data
    elif isinstance(data, dict):
        for key in ("records", "plans"):
            if isinstance(data.get(key), list):
                records = data[key]
                break
        else:
            if isinstance(data.get("data"), list):
                records = data["data"]
            else:
                records = [data]
    else:
        raise ValidationError("JSON 根节点必须是对象或数组")

    if not records:
        raise ValidationError("没有可推送的记录")
    return records


def post_record(record):
    body_dict = {"access_token": ACCESS_TOKEN, "data": record}
    body = json.dumps(body_dict, ensure_ascii=False).encode("utf-8")
    headers = dict(HEADERS)
    headers["Content-Type"] = "application/json; charset=utf-8"
    request = urllib.request.Request(BASE_URL, data=body, headers=headers, method="POST")

    status = None
    text = ""
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            status = response.getcode()
            text = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        # 服务端有响应，只是状态码非 2xx：照常解析响应体并交给 interpret 判定
        status = exc.code
        text = exc.read().decode("utf-8", errors="replace")

    try:
        response_json = json.loads(text)
    except ValueError:
        response_json = None
    return {
        "http_status": status,
        "response": response_json,
        "response_text": text,
    }


def interpret(result):
    payload = result.get("response")
    if not isinstance(payload, dict):
        return False, "", [], "响应不是 JSON 对象"
    data = payload.get("data")
    if not isinstance(data, dict):
        return False, "", [], "响应缺少 data 对象"
    p_uuid = str(data.get("p_uuid") or "").strip()
    black_words = data.get("black_words") or []
    if isinstance(black_words, str):
        black_words = [black_words]
    elif not isinstance(black_words, list):
        black_words = [str(black_words)]
    if p_uuid:
        return True, p_uuid, black_words, "通过"
    return False, "", black_words, "不通过"


def main(argv=None):
    global BASE_URL, APP_ID, APP_SECRET, ACCESS_TOKEN, TIMEOUT

    parser = argparse.ArgumentParser(
        description="UGC 推单：校验并推送 addRcmd（默认 dry-run）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n  python3 push_ugc.py plans.json\n  python3 push_ugc.py plans.json --send\n",
    )
    parser.add_argument("input", help="推单 JSON 文件路径，- 表示从 stdin 读取")
    parser.add_argument("--send", action="store_true", help="真正调用接口；缺省只做校验和打印")
    parser.add_argument("--out", help="把校验/推送结果写入 JSON 文件")
    parser.add_argument(
        "--allow-unknown-options",
        action="store_true",
        help="未知选项原样透传（默认报错，保持字段强对应）",
    )
    parser.add_argument("--skip-invalid", action="store_true", help="批处理时跳过校验失败的记录")
    parser.add_argument("--base-url", default=BASE_URL)
    parser.add_argument("--timeout", type=float, default=TIMEOUT)
    args = parser.parse_args(argv)

    BASE_URL = args.base_url
    TIMEOUT = args.timeout

    if args.send:
        try:
            APP_ID, APP_SECRET, ACCESS_TOKEN = load_credentials()
        except ValidationError as exc:
            sys.stderr.write("%s\n" % exc)
            return 1
        HEADERS["app-id"] = APP_ID
        HEADERS["app-secret"] = APP_SECRET

    try:
        raw_records = load_records(args.input)
    except (OSError, ValidationError) as exc:
        sys.stderr.write("读取失败: %s\n" % exc)
        return 1

    normalized = []
    errors = []
    for index, raw in enumerate(raw_records):
        try:
            record, meta = normalize_record(raw, index, args.allow_unknown_options)
            assert_api_shape(record)
            normalized.append((index, record, meta))
        except ValidationError as exc:
            errors.append(str(exc))

    if errors:
        sys.stderr.write("校验失败 %d 条:\n" % len(errors))
        for err in errors:
            sys.stderr.write("  - %s\n" % err)
        if not args.skip_invalid or not normalized:
            sys.stderr.write("未发送任何数据。\n")
            return 1
        sys.stderr.write("已跳过失败记录，继续处理 %d 条有效记录。\n" % len(normalized))

    print("=" * 72)
    print("待推送记录: %d 条 | 目标: %s" % (len(normalized), BASE_URL))
    print("=" * 72)
    for index, record, meta in normalized:
        print("\n--- record[%d] ---" % index)
        if meta["generated_id"]:
            print("提示: 未提供 article_id，已自动生成 %s" % record["article_id"])
        if meta["dropped"]:
            print("提示: 已忽略非接口字段: %s" % ", ".join(meta["dropped"]))
        print(json.dumps(record, ensure_ascii=False, indent=2))

    results = []
    if not args.send:
        print("\n[dry-run] 未发送。确认 payload 无误后加 --send 重新执行。")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(
                    {"sent": False, "records": [r for _, r, _ in normalized]},
                    fh,
                    ensure_ascii=False,
                    indent=2,
                )
            print("已写入 %s" % args.out)
        return 0

    ok_count = 0
    fail_count = 0
    for index, record, _meta in normalized:
        try:
            result = post_record(record)
        except (urllib.error.URLError, OSError) as exc:
            fail_count += 1
            item = {
                "index": index,
                "article_id": record["article_id"],
                "request": record,
                "error": "请求失败: %s" % exc,
            }
            results.append(item)
            print("\n[%d] article_id=%s 请求失败: %s" % (index, record["article_id"], exc))
            continue

        passed, p_uuid, black_words, audit = interpret(result)
        if passed:
            ok_count += 1
        else:
            fail_count += 1
        results.append(
            {
                "index": index,
                "article_id": record["article_id"],
                "request": record,
                "http_status": result["http_status"],
                "response": result["response"],
                "response_text": result["response_text"],
                "audit": audit,
                "audit_passed": passed,
                "p_uuid": p_uuid,
                "black_words": black_words,
            }
        )
        print(
            "\n[%d] article_id=%s HTTP=%s 机审=%s p_uuid=%s black_words=%s"
            % (
                index,
                record["article_id"],
                result["http_status"],
                audit,
                p_uuid or "-",
                json.dumps(black_words, ensure_ascii=False),
            )
        )
        print("响应: %s" % json.dumps(result["response"], ensure_ascii=False))

    print("\n" + "=" * 72)
    print("完成: 成功 %d 条，失败 %d 条" % (ok_count, fail_count))
    print("=" * 72)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(
                {"sent": True, "results": results},
                fh,
                ensure_ascii=False,
                indent=2,
            )
        print("结果已写入 %s" % args.out)

    if fail_count and ok_count:
        return 3
    if fail_count:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
