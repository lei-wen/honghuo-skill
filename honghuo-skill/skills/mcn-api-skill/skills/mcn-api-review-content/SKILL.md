---
name: mcn-api-review-content
description: 查询红火粉丝经济数据的复盘内容样本表，适用于赛后复盘正文、关联作品和复盘结果。
---

# 复盘内容样本表

## Endpoint

- 方法：`POST`
- URL：`https://api.17honghuoyun.com/api/feishu/getRcmdReviewContent`
- 请求格式：`application/json`

## 鉴权

鉴权变量统一由[主技能](../../../../SKILL.md#凭据与请求)定义，调用模板已按变量名引用。

## 请求参数

| 参数 | 类型 | 用法 |
|---|---|---|
| `data_type` | string | `all` 为全量，`day` 为日拉取。 |
| `page` | integer | 从 1 开始。 |
| `page_size` | integer | 原文示例为 200。 |

日拉取将 `data_type` 改为 `day`。原文的日拉取示例由服务决定数据日期，未定义可传入的日期字段。

## 调用模板

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地配置 MCN_API_APP_ID}"
: "${MCN_API_APP_SECRET:?请在本地配置 MCN_API_APP_SECRET}"
: "${MCN_API_ACCESS_TOKEN:?请在本地配置 MCN_API_ACCESS_TOKEN}"
data_type=all
page=1
page_size=200
jq -n --argjson page "$page" --argjson page_size "$page_size" --arg data_type "$data_type" \
  '{access_token: env.MCN_API_ACCESS_TOKEN, $data_type, $page, $page_size}' | \
curl --fail-with-body --silent --show-error --request POST \
  'https://api.17honghuoyun.com/api/feishu/getRcmdReviewContent' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/json' \
  --data-binary @-
```

## 响应字段映射

| 业务列 | API 字段 | 转换 |
|---|---|---|
| 复盘样本ID | `id` |  |
| 作者UID | `uid` |  |
| 有料UID | `creator_uid` |  |
| 创作者名称 | `nick_name` |  |
| 关联作品编号 | `project_uuid` |  |
| 复盘发布时间 | `create_time` |  |
| 对应比赛/内容 | `match_list` |  |
| 对应结果类型 | `prize_result` | -2 为未知，-1 为未开奖，1 为红单，0 为黑单 |
| 复盘正文 | `replay_content` |  |
| 复盘时间 | `replay_time` |  |

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg)
