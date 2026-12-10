# addRcmd 接口契约

来源：[https://jnjr8fzspd.feishu.cn/docx/H5lAdgRKVofmFixrrSHcNXeLn1D](https://jnjr8fzspd.feishu.cn/docx/H5lAdgRKVofmFixrrSHcNXeLn1D)。

## 请求

```
POST https://api.17honghuoyun.com/api/feishu/addRcmd
Content-Type: application/json
User-Agent: none-browser itou_request project 1.0
Accept-Encoding: gzip
app-id: <MCN_API_APP_ID>
app-secret: <MCN_API_APP_SECRET>
```

鉴权值只从本地环境变量读取，脚本不内置任何密钥：

| 环境变量 | 用途 |
|---|---|
| `MCN_API_APP_ID` | header `app-id` |
| `MCN_API_APP_SECRET` | header `app-secret` |
| `MCN_API_ACCESS_TOKEN` | body `access_token` |

可选：`MCN_API_BASE_URL`、`MCN_API_TIMEOUT`、`MCN_API_MAX_MATCHES`。`--send` 时缺少任一必填变量会直接报错。

Body：

```json
{
  "access_token": "<MCN_API_ACCESS_TOKEN>",
  "data": {
    "article_id": "728394056172839405617283",
    "creator_uid": "59238317",
    "price": "28",
    "title": "购买理由",
    "content": "解锁内容",
    "matches": [
      {
        "match_id2": "2738034",
        "play_option": [
          {"lottery_type": "SportteryNWDL", "option": ["3", "1"]},
          {"lottery_type": "SportteryScore", "option": ["21", "10"]}
        ]
      }
    ]
  }
}
```

原脚本逐条构造 `data` 并逐条 POST，不批量。

## data 字段

| 字段 | 类型 | 必填 | 说明 | 原飞书来源 |
|---|---|---|---|---|
| `article_id` | string | 是 | 方案ID；原样透传，本项目策略侧为 24 位数字 | `id` |
| `creator_uid` | string | 是 | 发布账号 UID | `发布账号` |
| `price` | string | 是 | 价格，`str()` 后的值 | `价格` |
| `title` | string | 是 | 购买理由 | `购买理由` |
| `content` | string | 是 | 解锁内容 | `解锁内容` |
| `matches` | array | 是 | 1~6 场比赛 | `比赛ID-1..6` + 玩法列 |
| `matches[].match_id2` | string | 是 | 比赛ID。字段名固定为 `match_id2` | `比赛ID-N` |
| `matches[].play_option` | array | 是 | 玩法列表 | 各玩法列 |
| `matches[].play_option[].lottery_type` | string | 是 | 5 种玩法之一 | 列名前缀 |
| `matches[].play_option[].option` | string[] | 是 | 选项代码数组 | 列值按 `、` 拆分并映射 |

### lottery_type 取值

- `SportteryNWDL`（胜平负）
- `SportteryWDL`（让球胜平负）
- `SportteryScore`（比分）
- `SportteryHalfFull`（半全场）
- `SportteryTotalGoals`（总进球）

### 原脚本的构造逻辑

```python
record["article_id"] = item.get("id")
record["creator_uid"] = item.get("发布账号")
record["price"] = str(item.get("价格", ""))
record["title"] = item.get("购买理由")
record["content"] = item.get("解锁内容")

match = {"match_id2": match_id, "play_option": [
    {"lottery_type": "SportteryNWDL", "option": ["3", "1"]},
    ...
]}
```

每个玩法仅在飞书对应列非空时加入 `play_option`；同一场比赛最多 5 种玩法。

## 响应

原脚本只关心 `response.json()["data"]` 是对象：

```python
response_json = response.json()
if "data" in response_json and isinstance(response_json["data"], dict):
    items_to_sync.append(response_json["data"])
```

回调结果字段（原脚本读取）：

| 字段 | 说明 |
|---|---|
| `article_id` | 用于回查飞书记录 |
| `p_uuid` | 机审通过后的方案 UUID；为空表示不通过 |
| `add_time` | 服务端时间 |
| `black_words` | 机审驳回词数组 |

机审判定（原脚本 `callback()`）：

```python
fields_to_update["机审状态"] = "通过" if p_uuid else "不通过"
fields_to_update["机审驳回理由"] = black_words
```

本 skill 的推送脚本按同样规则输出 `audit_passed` / `p_uuid` / `black_words`。

## 失败处理

- HTTP 非 2xx：记录状态码与 `response_text`，该条失败。
- 响应非 JSON：标记“响应不是 JSON 对象”。
- 响应缺少 `data` 对象：标记“响应缺少 data 对象”。
- 批量中部分失败：退出码 `3`，结果文件里逐条带 `error`。
