---
name: mcn-api-content-order
description: 查询红火粉丝经济数据的订单收入明细表，适用于逐笔订单、收入、支付、分账和退款。
---

# 订单收入明细表

## Endpoint

- 方法：`POST`
- URL：`https://api.17honghuoyun.com/api/feishu/getRcmdContentOrder`
- 请求格式：`application/json`

## 鉴权

鉴权变量统一由[主技能](../../../../SKILL.md#凭据与请求)定义，调用模板已按变量名引用。

## 请求参数

| 参数 | 类型 | 用法 |
|---|---|---|
| `data.partner` | string | 原文示例为 `itou`。 |
| `data.start_time` | string | `YYYY-MM-DD HH:mm:ss`，全量起点为 `2026-05-08 00:00:00`。 |
| `data.end_time` | string | 全量省略，按天拉取时填当日 `23:59:59`。 |
| `data.page` | integer | 从 1 开始。 |
| `data.page_size` | integer | 原文示例为 500。 |

按天拉取时将起止时间设为同一自然日的 `00:00:00` 和 `23:59:59`。按日分别分页，避免长跨度触及分页深度限制。

## 调用模板

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地配置 MCN_API_APP_ID}"
: "${MCN_API_APP_SECRET:?请在本地配置 MCN_API_APP_SECRET}"
: "${MCN_API_ACCESS_TOKEN:?请在本地配置 MCN_API_ACCESS_TOKEN}"
start_time='2026-05-08 00:00:00'
end_time=''
page=1
page_size=500
jq -n --argjson page "$page" --argjson page_size "$page_size" --arg start_time "$start_time" --arg end_time "$end_time" \
  '{access_token: env.MCN_API_ACCESS_TOKEN, data: ({partner: "itou", $start_time, $page, $page_size} + (if $end_time == "" then {} else {$end_time} end))}' | \
curl --fail-with-body --silent --show-error --request POST \
  'https://api.17honghuoyun.com/api/feishu/getRcmdContentOrder' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/json' \
  --data-binary @-
```

## 响应字段映射

| 业务列 | API 字段 | 转换 |
|---|---|---|
| 订单号 | `order_id` |  |
| 购买时间 | `pay_time` |  |
| 消费用户 | `user_nick_name` |  |
| 消费用户口袋UID | `consumer_uid` |  |
| 消费用户有料UID | `consumer_you_uid` |  |
| 作品编号 | `content_id` |  |
| 创作人 | `creator_nick_name` |  |
| 作者UID | `author_uid` |  |
| 有料UID | `creator_uid` |  |
| 购买板块 | `buy_section` |  |
| 金额 | `amount` |  |
| 实付金额 | `actual_amount` |  |
| 支付类型 | `pay_type` |  |
| 分账状态 | `split_status_cn` |  |
| 内容来源 | `content_partner` |  |
| 作品类型 | `content_type` |  |
| 状态 | `status` |  |
| 退款类型 | `refund_type` |  |
| 退款备注 | `refund_remark` |  |
| 折扣额 | `discount_amount` |  |
| 是否退款订单 | `is_refund` | 1 为是，0 为否 |
| 订单日期 | `order_date` |  |
| 订单周次 | `order_week` |  |
| 订单月份 | `order_month` |  |
| 对应彩种 | `lottery_type` |  |
| 对应内容类型 | `content_type` |  |
| 比赛ids | `match_ids` |  |

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg)
