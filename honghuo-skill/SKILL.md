---
name: honghuo-skill
description: 查询红火粉丝经济与服务商数据，推送 UGC 推单方案并同步伤停解读。涵盖作者经营主表、知识付费内容样本、复盘内容样本、订单收入明细、大牛 UGC 和大神 PGC 的作者与用户日月统计，以及 addRcmd 推单、机审、p_uuid 回执和 BatchAddInjuryCustom 伤停入库。
license: MIT
metadata:
  version: "1.2.0"
  display_name_zh: "红火数据查询"
---

# 红火数据查询

红火粉丝经济数据、服务商数据统计、UGC 推单和伤停解读同步的统一入口。先按数据域或动作选择指南，再读取对应说明中的请求模板、参数和字段映射。四个子技能及其指南随主技能整体安装。

## 路由

数据分两类查询接口、一个推单接口和一个伤停入库接口。先读取 [references/routes.md](references/routes.md)，按用户的数据域、对象和动作选择指南，再完整读取该指南的参数、模板和字段映射。

- 二级子技能[粉丝经济数据](skills/mcn-api-skill/SKILL.md)：四个查询指南，覆盖作者经营、知识付费内容、复盘内容和订单收入。
- 二级子技能[服务商数据统计](skills/mcn-provider-skill/SKILL.md)：两个查询指南，覆盖大牛 UGC 和大神 PGC 的作者与用户日月统计。
- 二级子技能 [UGC 自动推单](skills/ugc-push-skill/SKILL.md)：按 `addRcmd` 接口强映射字段并逐条推送推单方案。
- 二级子技能[伤停解读同步](skills/sports-injury-skill/SKILL.md)：把已生成的伤停解读校验后按 `BatchAddInjuryCustom` 接口批量入库。

以下说法容易歧义，先澄清：

- “推单”：发布新方案是写操作，查询推单和经营数据是读操作。
- “伤停”：生成或润色解读文案是内容任务，同步/入库是写操作；仅当用户明确要求同步时调用接口。
- “作者数据”：作者经营快照，还是按日或按月的统计。
- “订单”：逐笔订单明细，还是订单量和金额等汇总指标。
- “内容”：知识付费作品，还是赛后复盘。
- “推单数据”：UGC 还是 PGC，日维度还是月维度。

用户询问支持哪些数据时，按 routes.md 的分组作答；请求文档尚未定义的能力时，说明当前支持范围。

## 凭据与请求

八个接口共用一组鉴权变量，统一从本地进程环境读取。

| 环境变量 | 位置 |
|---|---|
| `MCN_API_APP_ID` | HTTP 请求头 `app-id` |
| `MCN_API_APP_SECRET` | HTTP 请求头 `app-secret` |
| `MCN_API_ACCESS_TOKEN` | JSON 顶层 `access_token`；知识付费内容样本表是表单接口，不需要此变量 |

- 示例、答复和日志只使用变量名或占位符，不输出变量值。
- 缺少变量时，提示用户在本地进程环境中设置对应变量，不询问具体值。
- 知识付费内容样本表和服务商用户数据接口在飞书原文中使用 HTTP，鉴权信息会明文传输，仅在允许明文请求的受信网络中调用。
- 域名和完整 URL 固定在各接口指南中。调用模板使用 Bash、curl，JSON 请求另用 jq；推单脚本使用 Python 3。
- 伤停解读同步只使用两个鉴权请求头，不需要 `MCN_API_ACCESS_TOKEN`。
- UGC 推单另支持可选变量 `MCN_API_BASE_URL`、`MCN_API_TIMEOUT` 和 `MCN_API_MAX_MATCHES`；伤停同步支持 `INJURY_API_BASE_URL`。未设置时使用脚本默认值。
- 安装位置、不同 Agent 的调用方式和本地/云端凭据配置见 [references/installation.md](references/installation.md)。

## 查询流程

1. 判断数据域并选定指南。服务商统计先补齐数据对象（作者或用户）、推单模式（UGC 大牛或 PGC 大神）、日期维度（日或月）、作者数据粒度（明细或总数据）和查询日期；只对缺失、歧义或冲突的选项给出选择题，用户给出确定值或明确要求多个选项时直接采用。
2. 仅说明用法时展示对应模板。执行时按接口指南替换参数：日维度用 `yyyy-MM-dd`，月维度用 `yyyy-MM`，相对日期按对话中的业务时区换算，并检查日期是否为有效日历值。
3. 从第 1 页开始，先判断 HTTP 和业务结果，再依据记录和分页信息决定是否继续。按日回补使用业务时区的自然日，逐页完成当天后再进入下一天，避免长跨度触及分页深度限制。
4. 遇到未知响应结构、重复页或中途失败时，保留已完成的页和日期并注明缺口。按字段映射展示或导出，保留接口口径和原值。
5. 推单和伤停入库属于写操作。推单先干跑校验并展示账号、价格、场次、玩法和标题正文摘要；伤停同步先 `--dry-run` 校验并展示字段、警告和请求体。用户确认或明确要求后再发送；结果逐条回报 `p_uuid` 与机审结论，或 `errcode` 与入库结果。不把 HTTP 200 当成业务成功。

来源 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg) 和 [飞书《服务商数据统计 接口文档》](https://jnjr8fzspd.feishu.cn/docx/VevRdKlewodt7rxVljzcfyAgnmh)
