---
name: mcn-provider-author-stats
description: 查询红火服务商作者数据，支持大牛 UGC 和大神 PGC 的逐作者明细和汇总，以及日和月统计。
---

# 服务商作者数据

## 接口

- 方法 `POST`
- URL `https://api.51aitou.com/api/feishu/getrcmdstatall`
- 请求格式 `application/json`

鉴权变量统一由[主技能](../../../../SKILL.md#凭据与请求)定义。查询口径见[子技能入口](../../SKILL.md)。

## 请求参数

| 推单模式 | 明细数据 `stat_type` | 总数据 `stat_type` |
|---|---|---|
| UGC（大牛推单） | `user_detail` | `total` |
| PGC（大神推单） | `user_detail_dstd` | `total_dstd` |

| 日期维度 | `date_type` | `date_key` |
|---|---|---|
| 日 | `day` | `yyyy-MM-dd` |
| 月 | `month` | `yyyy-MM` |

`stat_type`、`date_type`、`date_key` 都是 JSON 顶层字符串。筛选指定作者时，从明细响应中按已返回的作者信息匹配。遇到同名且无法区分时，说明匹配歧义。

## 调用模板

示例为 UGC 日明细。执行前用已确认的口径替换三个参数。

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地设置 MCN_API_APP_ID}"
: "${MCN_API_APP_SECRET:?请在本地设置 MCN_API_APP_SECRET}"
: "${MCN_API_ACCESS_TOKEN:?请在本地设置 MCN_API_ACCESS_TOKEN}"
stat_type=user_detail
date_type=day
date_key=2026-12-06

jq -n --arg stat_type "$stat_type" --arg date_type "$date_type" --arg date_key "$date_key" \
  '{access_token: env.MCN_API_ACCESS_TOKEN, $stat_type, $date_type, $date_key}' |
curl --fail-with-body --silent --show-error --request POST \
  'https://api.51aitou.com/api/feishu/getrcmdstatall' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/json' \
  --data-binary @-
```

## 响应字段映射

下表列出作者接口各组合的共同字段。按日期维度、数据粒度或推单模式返回的字段见后一张表。

| API 字段 | 含义 |
|---|---|
| `all_rcmd_count` | 总方案数 |
| `all_view_count` | 总阅读量 |
| `all_unlock_count` | 总解锁量 |
| `all_order_count` | 总订单量 |
| `all_pay_amount` | 总金额 |
| `all_fans_count` | 总涨粉量 |
| `pay_user_count` | 付费用户（日总数据为总付费用户） |
| `all_fg_count` | 总复购用户 |
| `pay_order_per` | 人均订单 |
| `pay_rcmd_count` | 付费方案数 |
| `pay_view_count` | 付费阅读量（日总数据为付费总阅读量） |
| `free_rcmd_count` | 免费总方案数 |
| `free_view_count` | 免费总阅读量 |
| `new_user_paid_order_count` | 6 月 1 日后注册用户总订单 |
| `first_order_order_count` | 近 30 天首购用户总订单 |
| `new_user_paid_amount` | 6 月 1 日后注册用户总金额 |
| `first_order_amount` | 近 30 天首购用户总金额 |
| `first_order_user_count` | 近 30 天首购用户 |
| `new_user_fg_count` | 6 月 1 日后注册的复购用户 |
| `new_user_paid_order_per_user` | 6 月 1 日后注册用户的人均订单 |
| `refund_amount` | 退款金额 |
| `refund_user_count` | 退款用户数 |

| 适用口径 | API 字段 | 含义 |
|---|---|---|
| 日明细、月明细 | `nick_name`、`author_source` | 昵称、作者来源 |
| 日明细 | `current_total_hit_desc` | 总命中 |
| 日总数据、月总数据 | `rcmd_creator_count`、`pay_creator_count`、`free_creator_count` | 发推作者数、付费发推作者数、免费发推作者数 |
| 日总数据 | `free_unlock_count` | 总免费解锁用户数 |
| 日明细、日总数据、月明细 | `new_user_paid_user_count` | 6 月 1 日后注册付费用户 |
| 月总数据 | `new_paid_user_count` | 6 月 1 日后注册付费用户 |
| 月明细、月总数据 | `buydays_more2`、`buydays_more7`、`buydays_more10` | 购买天数分别 ≥2、≥7、≥10 |
| 月明细、月总数据 | `buytimes_more15` | 购买次数 ≥15 |
| 月明细、PGC 月总数据 | `buydays_more15` | 购买天数 ≥15 |
| 月明细、PGC 月总数据 | `buytimes_more2`、`buytimes_more7`、`buytimes_more10` | 购买次数分别 ≥2、≥7、≥10 |
| 月总数据 | `first_order_order_per_user` | 近 30 天购买用户的人均订单 |
| 月总数据 | `first_order_repurchase_user_count` | 近 30 天购买且有复购的用户 |
