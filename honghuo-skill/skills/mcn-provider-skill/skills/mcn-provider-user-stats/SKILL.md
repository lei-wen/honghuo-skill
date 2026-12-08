---
name: mcn-provider-user-stats
description: 查询红火服务商用户数据，支持大牛 UGC 和大神 PGC 的日月付费用户、订单、金额与客单价统计。
---

# 服务商用户数据

## 接口

- 方法 `POST`
- URL `http://api.17honghuoyun.com/api/feishu/getrcmduserstat`
- 请求格式 `application/json`

鉴权变量统一由[主技能](../../../../SKILL.md#凭据与请求)定义。飞书文档使用 HTTP，仅在允许凭据明文传输的受信网络内调用。查询口径见[子技能入口](../../SKILL.md)。

## 请求参数

| 推单模式 | `data.stat_type` |
|---|---|
| UGC（大牛推单） | `rcmd` |
| PGC（大神推单） | `dstd_new` |

| 日期维度 | `data.date_type` | `data.stat_day` |
|---|---|---|
| 日 | `day` | `yyyy-MM-dd` |
| 月 | `month` | `yyyy-MM` |

这三个参数均为 JSON `data` 对象下的字符串。用户数据无需选择明细或总数据。

## 调用模板

示例为 UGC 日维度。执行前用已确认的口径替换三个参数。

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地设置 MCN_API_APP_ID}"
: "${MCN_API_APP_SECRET:?请在本地设置 MCN_API_APP_SECRET}"
: "${MCN_API_ACCESS_TOKEN:?请在本地设置 MCN_API_ACCESS_TOKEN}"
stat_type=rcmd
date_type=day
stat_day=2026-12-06

jq -n --arg stat_type "$stat_type" --arg date_type "$date_type" --arg stat_day "$stat_day" \
  '{access_token: env.MCN_API_ACCESS_TOKEN, data: {$stat_type, $date_type, $stat_day}}' |
curl --fail-with-body --silent --show-error --request POST \
  'http://api.17honghuoyun.com/api/feishu/getrcmduserstat' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/json' \
  --data-binary @-
```

## 响应字段映射

UGC 和 PGC 的日、月维度使用相同字段。

| API 字段 | 含义 |
|---|---|
| `paid_user_cnt` | 付费用户 |
| `order_cnt` | 总订单量 |
| `amount` | 总金额 |
| `order_per_user` | 人均订单 |
| `arppu` | 客单价 |
| `avg_order_amount` | 单均金额 |
| `new_paid_user_cnt` | 新增付费用户 |
| `new_paid_order_cnt` | 新增付费用户订单 |
| `new_paid_amount` | 新增付费用户订单总额 |
| `new_paid_order_per_user` | 新增付费用户人均订单 |
| `new_paid_arppu` | 新增付费用户客单价 |
| `new_paid_avg_order_amount` | 新增付费用户单均金额 |
| `new_user_paid_user_cnt` | 新用户付费数 |
| `new_user_paid_order_cnt` | 新用户付费订单 |
| `new_user_paid_amount` | 新用户付费订单总额 |
| `new_user_paid_order_per_user` | 新用户人均订单 |
| `new_user_paid_arppu` | 新用户客单价 |
| `new_user_paid_avg_order_amount` | 新用户单均金额 |
