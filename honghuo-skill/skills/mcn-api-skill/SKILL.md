---
name: mcn-api-skill
description: 查询或集成红火粉丝经济数据 API，涵盖作者经营主表、知识付费内容样本、复盘内容样本和订单收入明细。按接口约定分页和历史回补。
metadata:
  version: "1.0.0"
  display_name_zh: "红火粉丝经济数据"
---

# 红火粉丝经济数据

根据用户要查的数据，读取对应接口指南中的请求模板、参数和字段映射。嵌套的 `skills/` 目录随主技能整体安装。

## 路由

| 用户意图 | 接口指南 |
|---|---|
| 作者资料、推单、粉丝和经营指标 | [作者经营主表](skills/mcn-api-creator-stat/SKILL.md) |
| 知识付费作品、销量和内容表现 | [知识付费内容样本表](skills/mcn-api-content-sample/SKILL.md) |
| 赛后复盘正文、关联作品和复盘结果 | [复盘内容样本表](skills/mcn-api-review-content/SKILL.md) |
| 逐笔订单、收入、支付、分账和退款 | [订单收入明细表](skills/mcn-api-content-order/SKILL.md) |

## 凭据与请求

鉴权变量统一由[主技能](../../SKILL.md#凭据与请求)定义：`MCN_API_APP_ID` 对应请求头 `app-id`，`MCN_API_APP_SECRET` 对应请求头 `app-secret`，三个红火云 JSON 接口另需 `MCN_API_ACCESS_TOKEN` 作为 JSON 顶层 `access_token`。知识付费表单接口使用两个请求头即可。

从本地进程环境读取凭据。示例、答复和日志只使用变量名或占位符。域名和完整 URL 固定在各接口指南中。

## 查询与结果

1. 根据用户意图确认查询模式、日期或范围。仅说明用法时提供对应模板。
2. 从第 1 页开始，先判断 HTTP 和业务结果，再依据记录和分页信息决定是否继续。遇到未知响应结构、重复页或中途失败时，保留已完成的页和日期并注明缺口。
3. 按日回补使用业务时区的自然日。按需使用字段映射展示或导出，保留原始值和相应的日期口径。

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg)
