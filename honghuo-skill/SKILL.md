---
name: honghuo-skill
description: 查询红火粉丝经济与服务商数据，涵盖作者经营主表、知识付费内容样本、复盘内容样本、订单收入明细，以及大牛 UGC 和大神 PGC 的作者、用户日月统计。
metadata:
  version: "1.0.0"
  display_name_zh: "红火数据查询"
---

# 红火数据查询

红火粉丝经济数据与服务商数据统计的统一入口。先按下表判断数据域，再读取对应指南中的请求模板、参数和字段映射。两个子技能及其接口指南随主技能整体安装。

## 路由

| 数据域 | 用户意图 | 指南 |
|---|---|---|
| 粉丝经济 | 作者资料、推单、粉丝和经营指标 | [作者经营主表](skills/mcn-api-skill/skills/mcn-api-creator-stat/SKILL.md) |
| 粉丝经济 | 知识付费作品、销量和内容表现 | [知识付费内容样本表](skills/mcn-api-skill/skills/mcn-api-content-sample/SKILL.md) |
| 粉丝经济 | 赛后复盘正文、关联作品和复盘结果 | [复盘内容样本表](skills/mcn-api-skill/skills/mcn-api-review-content/SKILL.md) |
| 粉丝经济 | 逐笔订单、收入、支付、分账和退款 | [订单收入明细表](skills/mcn-api-skill/skills/mcn-api-content-order/SKILL.md) |
| 服务商统计 | 逐作者明细或整体汇总的推单、阅读、解锁、订单和金额 | [服务商作者数据](skills/mcn-provider-skill/skills/mcn-provider-author-stats/SKILL.md) |
| 服务商统计 | 付费用户、订单、金额、人均订单和客单价 | [服务商用户数据](skills/mcn-provider-skill/skills/mcn-provider-user-stats/SKILL.md) |

两个子技能的入口分别是[粉丝经济数据](skills/mcn-api-skill/SKILL.md)和[服务商数据统计](skills/mcn-provider-skill/SKILL.md)。

## 凭据与请求

六个接口共用一组鉴权变量，统一从本地进程环境读取。

| 环境变量 | 位置 |
|---|---|
| `MCN_API_APP_ID` | HTTP 请求头 `app-id` |
| `MCN_API_APP_SECRET` | HTTP 请求头 `app-secret` |
| `MCN_API_ACCESS_TOKEN` | JSON 顶层 `access_token`；知识付费内容样本表是表单接口，不需要此变量 |

- 示例、答复和日志只使用变量名或占位符，不输出变量值。
- 缺少变量时，提示用户在本地进程环境中设置对应变量，不询问具体值。
- 知识付费内容样本表和服务商用户数据接口在飞书原文中使用 HTTP，鉴权信息会明文传输，仅在允许明文请求的受信网络中调用。
- 域名和完整 URL 固定在各接口指南中。调用模板使用 Bash、curl，JSON 请求另用 jq。

## 查询流程

1. 判断数据域并选定指南。服务商统计先补齐数据对象（作者或用户）、推单模式（UGC 大牛或 PGC 大神）、日期维度（日或月）、作者数据粒度（明细或总数据）和查询日期；只对缺失、歧义或冲突的选项给出选择题，用户给出确定值或明确要求多个选项时直接采用。
2. 仅说明用法时展示对应模板。执行时按接口指南替换参数：日维度用 `yyyy-MM-dd`，月维度用 `yyyy-MM`，相对日期按对话中的业务时区换算，并检查日期是否为有效日历值。
3. 从第 1 页开始，先判断 HTTP 和业务结果，再依据记录和分页信息决定是否继续。按日回补使用业务时区的自然日，逐页完成当天后再进入下一天，避免长跨度触及分页深度限制。
4. 遇到未知响应结构、重复页或中途失败时，保留已完成的页和日期并注明缺口。按字段映射展示或导出，保留接口口径和原值。

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg) 和 [飞书《服务商数据统计 接口文档》](https://jnjr8fzspd.feishu.cn/docx/VevRdKlewodt7rxVljzcfyAgnmh)
