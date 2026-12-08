---
name: mcn-api-creator-stat
description: 查询红火粉丝经济数据的作者经营主表，适用于作者资料、推单、粉丝和经营指标。
---

# 作者经营主表

## Endpoint

- 方法：`POST`
- URL：`https://api.17honghuoyun.com/api/feishu/getRcmdCreatorStat`
- 请求格式：`application/json`

## 鉴权

鉴权变量统一由[主技能](../../../../SKILL.md#凭据与请求)定义，调用模板已按变量名引用。

## 请求参数

| 参数 | 类型 | 用法 |
|---|---|---|
| `data.partner` | string | 原文示例为 `all`。 |
| `data.page` | integer | 从 1 开始。 |
| `data.page_size` | integer | 原文示例为 500。 |

以作者为单位汇总。逐笔订单使用订单收入明细表。

## 调用模板

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地配置 MCN_API_APP_ID}"
: "${MCN_API_APP_SECRET:?请在本地配置 MCN_API_APP_SECRET}"
: "${MCN_API_ACCESS_TOKEN:?请在本地配置 MCN_API_ACCESS_TOKEN}"
page=1
page_size=500
jq -n --argjson page "$page" --argjson page_size "$page_size" \
  '{access_token: env.MCN_API_ACCESS_TOKEN, data: {partner: "all", $page, $page_size}}' | \
curl --fail-with-body --silent --show-error --request POST \
  'https://api.17honghuoyun.com/api/feishu/getRcmdCreatorStat' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/json' \
  --data-binary @-
```

## 响应字段映射

| 业务列 | API 字段 | 转换 |
|---|---|---|
| 作者UID | `uid` |  |
| 有料UID | `creator_uid` |  |
| 创作者名称 | `nick_name` |  |
| 作者类型 | `creator_type_cn` |  |
| 是否认证 | `is_auth` | 1 为是，0 为否 |
| 首次全网推单时间 | `first_push_time` |  |
| 数据更新时间 | `—` | 当前系统时间 |
| 付费资格 | `is_pay` | 1 为是，0 为否 |
| 最近推单时间 | `last_push_time` |  |
| 发布免费单数量 | `free_content_num` |  |
| 免费解锁用户数 | `free_unlock_num` |  |
| 发布付费单数量 | `pay_content_num` |  |
| 赛后复盘数量 | `replay_num` |  |
| 粉丝数 | `fans_num` |  |
| 当前命中 | `recent_hit` |  |
| 最优回报 | `optimal_return` |  |
| 最高连红 | `max_lianhong_desc` |  |
| 近10单带红 | `c_hits_10p` |  |
| 近30单带红 | `c_hits_30p` |  |
| 累计带红 | `c_hits_total` |  |
| 自定义分析数量 | `diff_analysis_num` |  |
| 近7天推单数 | `d7_push_num` |  |
| 近30天推单数 | `d30_push_num` |  |
| 近7天付费订单数 | `d7_pay_order_num` |  |
| 近30天付费订单数 | `d30_pay_order_num` |  |
| 近7天付费金额 | `d7_pay_amount` |  |
| 近30天付费金额 | `d30_pay_amount` |  |
| 近7天发推天数 | `d7_push_days` |  |
| 近30天发推天数 | `d30_push_days` |  |
| 近10篇篇均访问量 | `p10_avg_visit` |  |
| 近10篇篇均订单数 | `p10_avg_order` |  |
| 近10篇篇均转化率 | `p10_avg_rate` |  |
| 近10篇篇均金额 | `p10_avg_amount` |  |

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg)
