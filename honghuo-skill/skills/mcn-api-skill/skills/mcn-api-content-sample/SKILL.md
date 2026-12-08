---
name: mcn-api-content-sample
description: 查询红火粉丝经济数据的知识付费内容样本表，适用于知识付费作品、销量和内容表现。
---

# 知识付费内容样本表

## Endpoint

- 方法：`POST`
- URL：`http://api.51aitou.com/api/feishu/getContentSample`
- 请求格式：`application/x-www-form-urlencoded`

## 鉴权

鉴权变量统一由[主技能](../../../../SKILL.md#凭据与请求)定义，调用模板已按变量名引用。该接口原文使用 HTTP，鉴权头会以明文传输。仅在允许明文请求的受信网络中调用。

## 请求参数

| 参数 | 类型 | 用法 |
|---|---|---|
| `start_date`、`end_date` | string | 按天模式使用，格式为 `YYYY-MM-DD`，两者填同一天。 |
| `is_all` | integer | 近一个月用 `1`，省略两个日期字段。 |
| `page` | integer | 从 1 开始。 |
| `page_size` | integer | 原文示例为 200。 |

历史回补按自然日请求，范围为 2026-09-01 之后，最新可取昨天。逐页完成当天后再进入下一天。原文的「全量」参数 `is_all=1` 只覆盖近一个月。

## 调用模板

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地配置 MCN_API_APP_ID}"
: "${MCN_API_APP_SECRET:?请在本地配置 MCN_API_APP_SECRET}"
sample_date='2026-10-25'
page=1
page_size=200
curl --fail-with-body --silent --show-error --request POST \
  'http://api.51aitou.com/api/feishu/getContentSample' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "page=$page" \
  --data-urlencode "page_size=$page_size" \
  --data-urlencode "start_date=$sample_date" \
  --data-urlencode "end_date=$sample_date"
```

查询近一个月时，将模板最后两个日期参数替换为 `--data-urlencode 'is_all=1'`。

## 响应字段映射

| 业务列 | API 字段 | 转换 |
|---|---|---|
| 内容样本ID | `content_sample_id` |  |
| 作品编号 | `project_id` |  |
| 作者UID | `uid` |  |
| 有料UID | `ycontent_uid` |  |
| 创作者名称 | `nick_name` |  |
| 发单时间 | `ctime` |  |
| 售卖截止时间 | `etime` |  |
| 赛事名称 | `match_list` |  |
| 彩种 | `lottery_type` |  |
| 内容类型 | `text_type` |  |
| 免费/付费 | `fee_type` |  |
| 设置金额 | `price` |  |
| 标题 | `title` |  |
| 内容摘要 | `summary` |  |
| 内容正文 | `content` |  |
| 命中结果 | `match_hit_desc` |  |
| 近期战绩 | `hit_new` |  |
| 选号详情 | `p_detail` |  |
| 内容字数 | `content_length` |  |
| 是否串关 | `pass_type_text` |  |
| 访问量 | `visit_num` |  |
| 解锁数 | `unlock_num` |  |
| 跟单数 | `f_num` |  |
| 订单数 | `order_num` |  |
| 转化率 | `conversion_rate` |  |
| 总金额 | `amount` |  |
| 粉丝数 | `fans_num` |  |
| 是否推流 | `high_status` |  |
| 是否精选 | `selected_is_show` |  |
| 精选权重值 | `selected_sort_val` |  |
| 比赛ids | `match_ids` |  |

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg)
