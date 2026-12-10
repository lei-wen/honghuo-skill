# 安装与运行环境

本 Skill 遵循 Agent Skills 开放格式。安装时必须复制完整的 `honghuo-skill/` 目录，不能只复制入口 `SKILL.md`，否则总 Skill 无法读取路由表、鉴权说明、六个查询接口指南、推单子技能和伤停同步子技能。

## 安装位置

| 宿主 | 用户级目录 | 项目级目录 | 调用方式 |
|---|---|---|---|
| Codex | `${CODEX_HOME:-$HOME/.codex}/skills/honghuo-skill` | 由当前 Codex 版本及项目配置决定 | `$honghuo-skill` 或自然语言 |
| Claude Code | `~/.claude/skills/honghuo-skill` | `.claude/skills/honghuo-skill` | `/honghuo-skill` 或自然语言 |
| GitHub Copilot | `~/.copilot/skills/honghuo-skill` 或 `~/.agents/skills/honghuo-skill` | `.github/skills/honghuo-skill`、`.claude/skills/honghuo-skill` 或 `.agents/skills/honghuo-skill` | 自然语言 |
| 其他兼容 Agent Skills 的客户端 | 客户端声明的用户级 Skill 根目录 | `.agents/skills/honghuo-skill`（如果客户端支持） | 按客户端规则 |

仓库根目录的 `scripts/install.sh` 可完成用户级安装，也可以接收一个明确的 Skill 根目录作为第二个参数。安装完成后，按宿主要求刷新 Skill 索引或开启新会话。

不支持 Agent Skills 的 Agent 不能直接“安装”本目录。此时需要把 `SKILL.md` 作为系统/开发者指令加载，并让 Agent 能读取全部附带文件；或者把数据接口另行封装成该 Agent 支持的 CLI、MCP Server 或函数工具。

## 凭据

本地运行前，在启动 Agent 的同一进程环境中设置：

```bash
export MCN_API_APP_ID='你的应用 ID'
export MCN_API_APP_SECRET='你的应用密钥'
export MCN_API_ACCESS_TOKEN='你的访问令牌'
```

`.env` 不会被本 Skill 自动加载。桌面应用必须在继承这些变量的环境中启动；云端 Agent 必须在平台的 Secrets 或 Environment Variables 中单独配置。本机 shell 配置不会自动同步到云端。

UGC 推单和伤停同步另支持可选变量，未设置时使用脚本默认值：

```bash
export MCN_API_BASE_URL='https://api.17honghuoyun.com/api/feishu/addRcmd'
export MCN_API_TIMEOUT='30'
export MCN_API_MAX_MATCHES='6'
export INJURY_API_BASE_URL='https://api.17honghuoyun.com'
```

调用还需要：

- 允许访问 `https://api.17honghuoyun.com`、`http://api.51aitou.com` 和 `http://api.17honghuoyun.com`；
- 如果服务端启用了 IP 白名单，将 Agent 的实际出口 IP 加入允许列表；
- Bash 与 curl。JSON 请求模板另需 jq。
- 推单与伤停同步脚本使用 Python 3，仅依赖标准库（伤停同步要求 3.8+）；干跑校验不联网、不需要凭据。
- 知识付费内容样本表和服务商用户数据接口在飞书原文中使用 HTTP，鉴权信息会明文传输，仅在允许明文请求的受信网络中调用。

不要把真实凭据写入仓库、Skill、聊天消息、命令参数或长期日志。

## 快速验证

只检查变量是否存在，不输出变量值：

```bash
test -n "$MCN_API_APP_ID" && echo 'MCN_API_APP_ID 已配置'
test -n "$MCN_API_APP_SECRET" && echo 'MCN_API_APP_SECRET 已配置'
test -n "$MCN_API_ACCESS_TOKEN" && echo 'MCN_API_ACCESS_TOKEN 已配置'
python3 --version
```

查询作者经营主表第 1 页：

```bash
set -euo pipefail
: "${MCN_API_APP_ID:?请在本地进程环境中配置}"
: "${MCN_API_APP_SECRET:?请在本地进程环境中配置}"
: "${MCN_API_ACCESS_TOKEN:?请在本地进程环境中配置}"
jq -n --argjson page 1 --argjson page_size 1 \
  '{access_token: env.MCN_API_ACCESS_TOKEN, data: {partner: "all", $page, $page_size}}' |
curl --fail-with-body --silent --show-error --request POST \
  'https://api.17honghuoyun.com/api/feishu/getRcmdCreatorStat' \
  --header "app-id: $MCN_API_APP_ID" \
  --header "app-secret: $MCN_API_APP_SECRET" \
  --header 'Content-Type: application/json' \
  --data-binary @-
```

返回 JSON 后还要检查 HTTP 状态和响应中的业务字段。飞书文档未统一描述响应外层结构和错误码，调用时以实际响应为准。

在技能根目录校验伤停同步示例（不联网、不需要凭据）：

```bash
python3 skills/sports-injury-skill/scripts/sync_injury.py \
  --input skills/sports-injury-skill/assets/example-injury.json \
  --dry-run --no-ledger
```
