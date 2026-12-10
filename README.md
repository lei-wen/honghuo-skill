# 红火数据查询 Agent Skill

`honghuo-skill` 是遵循 [Agent Skills 开放格式](https://agentskills.io/) 的红火数据统一入口，覆盖粉丝经济数据、服务商数据统计、UGC 推单和伤停解读同步四类能力、八个接口。技能按两级组织：二级子技能按数据域或动作划分，三级接口指南对应具体数据表。Agent 先按用户意图路由到二级子技能，再读取三级指南中的请求模板、参数和字段映射，确认口径后按接口规则分页；推单和伤停入库在发送前需要确认。

## 能力范围

### 粉丝经济数据（二级子技能 `mcn-api-skill`）

覆盖作者经营、知识付费内容、复盘内容和订单收入四张数据表。

| 三级接口指南 | 能力 | 指南 |
|---|---|---|
| 作者经营主表 | 查询作者资料、认证和付费资格、粉丝数、推单及近 7 天和近 30 天经营指标 | [`mcn-api-creator-stat`](honghuo-skill/skills/mcn-api-skill/skills/mcn-api-creator-stat/SKILL.md) |
| 知识付费内容样本表 | 查询付费内容及访问、解锁、订单和转化数据，支持近一个月查询和按日历史回补 | [`mcn-api-content-sample`](honghuo-skill/skills/mcn-api-skill/skills/mcn-api-content-sample/SKILL.md) |
| 复盘内容样本表 | 查询复盘正文、关联作品和比赛结果，支持全量和日拉取 | [`mcn-api-review-content`](honghuo-skill/skills/mcn-api-skill/skills/mcn-api-review-content/SKILL.md) |
| 订单收入明细表 | 查询逐笔订单、实付金额、分账和退款，支持全量和按日拉取 | [`mcn-api-content-order`](honghuo-skill/skills/mcn-api-skill/skills/mcn-api-content-order/SKILL.md) |

子技能入口：[`mcn-api-skill`](honghuo-skill/skills/mcn-api-skill/SKILL.md)

### 服务商数据统计（二级子技能 `mcn-provider-skill`）

覆盖大牛 UGC 和大神 PGC 推单的作者与用户统计，均支持日维度和月维度。

| 三级接口指南 | 能力 | 指南 |
|---|---|---|
| 服务商作者数据 | 查询逐作者明细或整体汇总的方案数、阅读量、解锁量、订单、金额、涨粉、付费与复购指标 | [`mcn-provider-author-stats`](honghuo-skill/skills/mcn-provider-skill/skills/mcn-provider-author-stats/SKILL.md) |
| 服务商用户数据 | 查询付费用户、订单、金额、人均订单、客单价、单均金额和新增付费相关指标 | [`mcn-provider-user-stats`](honghuo-skill/skills/mcn-provider-skill/skills/mcn-provider-user-stats/SKILL.md) |

子技能入口：[`mcn-provider-skill`](honghuo-skill/skills/mcn-provider-skill/SKILL.md)

### 推单发布（二级子技能 `ugc-push-skill`）

该子技能没有三级指南，直接由自身入口提供完整说明。

| 能力 | 说明 | 指南 |
|---|---|---|
| UGC 自动推单 | 字段强映射、玩法与选项转换、干跑校验、逐条推送，返回 `p_uuid` 与机审结果 | [`ugc-push-skill`](honghuo-skill/skills/ugc-push-skill/SKILL.md) |

子技能入口：[`ugc-push-skill`](honghuo-skill/skills/ugc-push-skill/SKILL.md)

### 伤停解读同步（二级子技能 `sports-injury-skill`）

该子技能没有三级指南，直接由自身入口提供完整说明。

| 能力 | 说明 | 指南 |
|---|---|---|
| 伤停解读入库 | 字段映射、格式归一、文案与数据一致性校验，dry-run 通过后调用 `BatchAddInjuryCustom` 批量入库 | [`sports-injury-skill`](honghuo-skill/skills/sports-injury-skill/SKILL.md) |

子技能入口：[`sports-injury-skill`](honghuo-skill/skills/sports-injury-skill/SKILL.md)

完整的意图路由和决策边界见[接口指南路由表](honghuo-skill/references/routes.md)，统一鉴权和查询流程见[技能入口](honghuo-skill/SKILL.md)。

## 使用方式

- **数据域路由**：粉丝经济数据按数据表直接路由。服务商统计先确认数据对象（作者或用户）、推单模式（UGC 大牛或 PGC 大神）、日期维度（日或月）、作者数据粒度（明细或总数据）和查询日期。
- **日期口径**：日维度用 `yyyy-MM-dd`，月维度用 `yyyy-MM`。相对日期按对话中的业务时区换算，并检查是否为有效日历值。
- **分页与回补**：从第 1 页开始，先判断 HTTP 和业务结果，再依据记录和分页信息决定是否继续。按日回补使用业务时区的自然日，逐页完成当天后再进入下一天。
- **结果整理**：按各指南的字段映射展示或导出，保留接口口径和原值。遇到未知响应结构、重复页或中途失败时，保留已完成的页和日期并注明缺口。
- **推单发布**：属于写操作。先干跑校验并展示账号、价格、场次、玩法和标题正文摘要，用户确认或明确要求自动推单后再发送，结果逐条回报 `p_uuid` 和机审结论。
- **伤停入库**：属于写操作。只有用户明确要求同步、入库或上传时才调用接口；先 `--dry-run` 校验并展示字段与警告，有错误不提交，成功与否以 `errcode` 为准。

## 目录结构

```text
honghuo-skill/                            # 一级：技能入口
├── SKILL.md                              # 路由入口、统一鉴权、查询、推单与入库流程
├── agents/openai.yaml
├── references/
│   ├── installation.md                   # 安装位置、凭据与运行环境
│   └── routes.md                         # 接口指南路由表与决策边界
└── skills/
    ├── mcn-api-skill/                    # 二级：粉丝经济数据
    │   ├── SKILL.md
    │   └── skills/
    │       ├── mcn-api-creator-stat/     # 三级：作者经营主表
    │       ├── mcn-api-content-sample/   # 三级：知识付费内容样本表
    │       ├── mcn-api-review-content/   # 三级：复盘内容样本表
    │       └── mcn-api-content-order/    # 三级：订单收入明细表
    ├── mcn-provider-skill/               # 二级：服务商数据统计
    │   ├── SKILL.md
    │   └── skills/
    │       ├── mcn-provider-author-stats/ # 三级：服务商作者数据
    │       └── mcn-provider-user-stats/   # 三级：服务商用户数据
    ├── ugc-push-skill/                   # 二级：UGC 推单发布，无三级指南
    │   ├── SKILL.md
    │   ├── examples/plan.example.json
    │   ├── references/
    │   │   ├── api-contract.md
    │   │   └── option-codes.md
    │   └── scripts/push_ugc.py
    └── sports-injury-skill/              # 二级：伤停解读同步，无三级指南
        ├── SKILL.md
        ├── assets/example-injury.json
        ├── references/
        │   ├── api.md
        │   └── field-schema.md
        └── scripts/sync_injury.py
```

每个三级目录内都包含一份 `SKILL.md`，提供接口地址、请求参数、调用模板和响应字段映射。`ugc-push-skill` 和 `sports-injury-skill` 没有三级目录，由自身 `SKILL.md` 提供完整说明。

## 支持的 Agent

| Agent | 用户级安装目录 | 调用方式 |
|---|---|---|
| Codex | `${CODEX_HOME:-$HOME/.codex}/skills/honghuo-skill` | `$honghuo-skill` 或自然语言 |
| Claude Code | `~/.claude/skills/honghuo-skill` | `/honghuo-skill` 或自然语言 |
| GitHub Copilot | `~/.copilot/skills/honghuo-skill` 或 `~/.agents/skills/honghuo-skill` | 自然语言 |
| 其他兼容 Agent Skills 的客户端 | 客户端指定的技能根目录下的 `honghuo-skill/` | 按客户端规则调用 |

Claude Code 和 GitHub Copilot 也支持项目级安装。具体目录见 [Claude Code 技能文档](https://code.claude.com/docs/en/skills)和 [GitHub Copilot 技能文档](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)。

## 安装

### 让 Codex 自动安装

在提供 `$skill-installer` 的 Codex 中发送以下指令。

```text
使用 $skill-installer 从 GitHub 仓库 lei-wen/honghuo-skill 的 master 分支安装 honghuo-skill 目录，使用 git 安装方式。
```

对应的安装器参数如下。

```text
--repo lei-wen/honghuo-skill --ref master --path honghuo-skill --method git
```

### 使用安装脚本

```bash
git clone --depth 1 --branch master https://github.com/lei-wen/honghuo-skill.git
cd honghuo-skill
./scripts/install.sh codex
```

可将 `codex` 替换为 `claude`、`copilot` 或 `agents`。安装脚本也接受第二个参数作为技能根目录，例如 `./scripts/install.sh copilot "$PWD/.github/skills"`。安装器遇到同名目录时会停止，请先确认如何处理已有版本。

### 让其他 Agent 安装

```text
请用 Git 从 https://github.com/lei-wen/honghuo-skill 克隆 master 分支，将其中的 honghuo-skill/ 子目录完整复制到当前客户端的用户级技能根目录。安装后告诉我技能路径和调用方式。
```

也可以手动复制该子目录。保留 `SKILL.md`、`agents/`、`references/` 和 `skills/`，安装后开启新会话或按客户端要求刷新技能索引。安装位置、项目级目录和凭据配置详见[安装与运行环境](honghuo-skill/references/installation.md)。

## 本地配置

八个接口共用一组鉴权变量，让 Agent 进程继承即可。变量名见 [.env.example](.env.example)。

| 环境变量 | 用途 |
|---|---|
| `MCN_API_APP_ID` | `app-id` 请求头 |
| `MCN_API_APP_SECRET` | `app-secret` 请求头 |
| `MCN_API_ACCESS_TOKEN` | JSON 顶层 `access_token`；知识付费内容样本表不需要 |

伤停解读同步只使用 `MCN_API_APP_ID` 和 `MCN_API_APP_SECRET`，不需要 `MCN_API_ACCESS_TOKEN`。UGC 推单另支持可选变量 `MCN_API_BASE_URL`、`MCN_API_TIMEOUT` 和 `MCN_API_MAX_MATCHES`；伤停同步支持 `INJURY_API_BASE_URL`。未设置时使用脚本默认值。

`.env` 不会被技能自动加载，桌面应用需在继承变量的环境中启动。凭据配置、网络白名单和快速验证见[安装与运行环境](honghuo-skill/references/installation.md)。

调用模板使用 Bash、curl 和 jq；推单脚本使用 Python 3，仅依赖标准库。知识付费样本接口和服务商用户数据接口在飞书原文中使用 HTTP，鉴权信息会明文传输，仅在允许明文请求的受信网络内调用。

## 调用示例

```text
查询作者经营指标排名前 20 的作者。
拉取昨天各知识付费作品的销量。
查询 2026 年 11 月大牛推单逐作者的订单量。
查询昨天 PGC 付费用户数。
把这份 2 串 1 方案推送到账号 59238317，价格 28。
把这条伤停解读同步到后台。
```

接口依据 [飞书《粉丝经济数据 API》](https://jnjr8fzspd.feishu.cn/docx/Si2tdPkN5oHiXKxZuFBcLkJRnBg) 和 [飞书《服务商数据统计 接口文档》](https://jnjr8fzspd.feishu.cn/docx/VevRdKlewodt7rxVljzcfyAgnmh)
