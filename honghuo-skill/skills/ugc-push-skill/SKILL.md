---
name: ugc-push-skill
description: 将用户或上下文提供的推单方案（标题、正文、价格、比赛玩法）按红火云 addRcmd 接口字段强映射后自动推单，返回 p_uuid 与机审结果。用户提到“推单 / 发布方案 / UGC / 红火云 / addRcmd / 机审 / p_uuid”时使用。
---

# UGC 自动推单（红火云 addRcmd）

把用户/上下文已经给出的推单方案推送至红火云。方案内容全部来自用户消息或上下文。

技能分两部分：Agent 负责把用户的“推单策略/方案描述”解析成下面的 JSON；`scripts/push_ugc.py` 负责字段强映射、严格校验、逐条推送。不得臆造比赛ID、账号、价格和正文。

## 第一条铁律：字段与接口强对应

最终发送的 `data` 只能包含下面这些字段，**不新增、不改名、不夹带内部字段**：

```
data
├── article_id      string   方案ID；缺失时脚本自动生成 24 位数字
├── creator_uid     string   发布账号 UID
├── price           string   价格（数字字符串，如 "28"）
├── title           string   购买理由 / 标题
├── content         string   解锁内容 / 正文
└── matches         array    1~6 场
    ├── match_id2   string   比赛ID（注意字段名是 match_id2，不是 match_id）
    └── play_option array    该场玩法，每个玩法一项
        ├── lottery_type string   SportteryNWDL / SportteryWDL / SportteryScore / SportteryHalfFull / SportteryTotalGoals
        └── option       array    选项代码字符串数组，如 ["3","1"]、["10","21"]
```

以下字段**绝对不能**出现在 payload 里：`bet_type`、`strategy`、`auth_name`、`sale_time`、`match_date`、`formula`、`公式类型`、`选号风格` 等。接口没有这些参数。脚本会统一丢弃并提示。

### 与原飞书字段的对应关系（只用于理解输入，不用于读飞书）

| 飞书列 | API 字段 |
|---|---|
| id | `article_id` |
| 发布账号 | `creator_uid` |
| 价格 | `price` |
| 购买理由 | `title` |
| 解锁内容 | `content` |
| 比赛ID-N | `matches[].match_id2` |
| 胜平负-N | `play_option[].lottery_type = SportteryNWDL` |
| 让球胜平负-N | `play_option[].lottery_type = SportteryWDL` |
| 比分-N | `play_option[].lottery_type = SportteryScore` |
| 半全场-N | `play_option[].lottery_type = SportteryHalfFull` |
| 总进球-N | `play_option[].lottery_type = SportteryTotalGoals` |
| 玩法列的多个选项（如“胜、平”） | `play_option[].option = ["3","1"]` |

## 玩法与选项代码

选项代码是字符串，**必须保留前导零**（如比分 `"00"`、半全场 `"03"`），不能写成数字。

| 玩法 | lottery_type | 常用选项（中文 → 代码） |
|---|---|---|
| 胜平负 | `SportteryNWDL` | 胜=3，平=1，负=0 |
| 让球胜平负 | `SportteryWDL` | 让胜=3，让平=1，让负=0 |
| 半全场 | `SportteryHalfFull` | 胜胜=33，胜平=31，胜负=30，平胜=13，平平=11，平负=10，负胜=03，负平=01，负负=00 |
| 比分 | `SportteryScore` | 1:0=10，2:0=20，2:1=21，3:0=30，3:1=31，3:2=32，4:0=40，4:1=41，4:2=42，5:0=50，5:1=51，5:2=52，胜其他=43；0:0=00，1:1=11，2:2=22，3:3=33，平其他=44；0:1=01，0:2=02，1:2=12，0:3=03，1:3=13，2:3=23，0:4=04，1:4=14，2:4=24，0:5=05，1:5=15，2:5=25，负其他=34 |
| 总进球 | `SportteryTotalGoals` | 0~6 原样，7+=7 |

完整映射见 `references/option-codes.md`。脚本同时接受中文标签和代码，并会把中文统一转成代码。

## 推单策略 → payload 的转换规则

用户通常用自然语言描述策略，按下面的规则落到字段上：

1. **账号 / 价格 / 标题 / 正文**：用户给什么用什么；`price` 转成数字字符串。缺少任意一项必须向用户确认，**不得编造**。
2. **串关数**：`单关` → 1 场；`2串1` → 2 场；`3串1` → 3 场。串关数只决定 `matches` 的长度，**接口没有 `bet_type` 字段，不要传**。
3. **选号风格 / 公式**：`稳单型`、`高回报型`、`公式1~公式4` 只决定“选哪几场、选哪些玩法”，最终仍只体现在 `matches` 里；不要把风格/公式写进 payload。
4. **玩法口语**：
   - “主胜 / 胜 / 平 / 客胜 / 负” → `SportteryNWDL`
   - “让胜 / 让平 / 让负” → `SportteryWDL`
   - “比分 / 波胆 1:0” → `SportteryScore`
   - “半全场 胜胜” → `SportteryHalfFull`
   - “总进球 2~3 球 / 2、3” → `SportteryTotalGoals`
5. **多选**：`胜或平`、`胜、平`、`1:0/2:0` 都展开成 `option` 数组。
6. **比赛ID**：必须使用用户给出的真实比赛ID；**不得猜测或编造**。同一场比赛只能有一个 `play_option` 条目对应同一种玩法。
7. 一场比赛可以同时有多个玩法（例如同时买“胜平负”和“比分”），按数组顺序放入 `play_option`。

### 自然语言策略解析示例

用户说：

> 账号 59238317，价格 28，2串1；第一场 2738034 主胜 + 比分 1:0/2:0；第二场 2798218 让负；
>
> 标题“稳胆2串1”，
>
> 正文“感谢平台，感谢兄弟们支持，今天精选英冠+欧冠2场核心赛事。 XXXXXXXX”。

解析为：

```json
{
  "creator_uid": "59238317",
  "price": "28",
  "title": "稳胆2串1",
  "content": "<用户上面那段正文>",
  "matches": [
    {
      "match_id2": "2738034",
      "play_option": [
        {"lottery_type": "胜平负", "option": ["胜"]},
        {"lottery_type": "比分", "option": ["1:0", "2:0"]}
      ]
    },
    {
      "match_id2": "2798218",
      "play_option": [{"lottery_type": "让球胜平负", "option": ["让负"]}]
    }
  ]
}
```

注意：这里 `2串1` 只体现为两场 `matches`，不产生 `bet_type` 字段。

如果用户只给了部分信息（例如只有比赛和玩法，没有标题正文），先把已解析出的字段列出来，明确询问缺失项，不要自行补齐后推送。

## 工作流程

脚本随本技能安装，位于技能根目录下的 `skills/ugc-push-skill/scripts/push_ugc.py`。先按实际安装位置设置技能根目录：

```bash
skill_dir="$HOME/.claude/skills/honghuo-skill"   # 按实际安装位置替换，示例为 Claude Code 用户级目录
```

1. **整理 JSON**：把用户/上下文的方案写成临时 JSON（单对象、数组或 `{"records":[...]}` 均可）。建议放在 `/tmp/ugc_plan.json`，不要写进源码目录。
2. **干跑校验**：
   ```bash
   python3 "$skill_dir/skills/ugc-push-skill/scripts/push_ugc.py" /tmp/ugc_plan.json
   ```
   脚本会输出规范化后的 payload、自动生成的 `article_id`、被丢弃的非接口字段，以及所有字段/选项错误。
3. **向用户确认**：把规范化后的账号、价格、场次、玩法、选项、标题正文摘要展示给用户。推送是对外发布动作。
   - 用户明确说“直接推 / 不用确认 / 自动推单”时可直接进入下一步；
   - 否则等待用户确认。
4. **推送**：
   ```bash
   python3 "$skill_dir/skills/ugc-push-skill/scripts/push_ugc.py" /tmp/ugc_plan.json --send --out /tmp/ugc_push_result.json
   ```
5. **回报结果**：逐条说明 `article_id`、HTTP 状态、`p_uuid`、机审结论、`black_words`。机审判定规则：响应 `data.p_uuid` 非空 = 通过；为空 = 不通过（附驳回词）。

### 常用命令

```bash
# 只校验，不发送（默认）
python3 "$skill_dir/skills/ugc-push-skill/scripts/push_ugc.py" plan.json

# 真正推送
python3 "$skill_dir/skills/ugc-push-skill/scripts/push_ugc.py" plan.json --send

# 批量中跳过校验失败项（默认任何一条失败则整批不发送）
python3 "$skill_dir/skills/ugc-push-skill/scripts/push_ugc.py" plan.json --send --skip-invalid

# 从 stdin 读取
cat plan.json | python3 "$skill_dir/skills/ugc-push-skill/scripts/push_ugc.py" -
```

退出码：`0` 全部成功/干跑通过；`1` 输入校验失败；`2` 全部推送失败；`3` 部分失败。

## 输入示例

见 `examples/plan.example.json`。最小形态：

```json
{
  "creator_uid": "59238317",
  "price": "28",
  "title": "稳胆2串1",
  "content": "第一场……第二场……",
  "matches": [
    {
      "match_id2": "2738034",
      "play_option": [
        {"lottery_type": "胜平负", "option": "胜、平"},
        {"lottery_type": "比分", "option": ["2:1", "1:0"]}
      ]
    },
    {
      "match_id2": "2798218",
      "play_option": [
        {"lottery_type": "让球胜平负", "option": "让负"}
      ]
    }
  ]
}
```

脚本会输出并发送：

```json
{
  "article_id": "<缺失时自动生成的24位数字>",
  "creator_uid": "59238317",
  "price": "28",
  "title": "稳胆2串1",
  "content": "第一场……第二场……",
  "matches": [
    {
      "match_id2": "2738034",
      "play_option": [
        {"lottery_type": "SportteryNWDL", "option": ["3", "1"]},
        {"lottery_type": "SportteryScore", "option": ["21", "10"]}
      ]
    },
    {
      "match_id2": "2798218",
      "play_option": [
        {"lottery_type": "SportteryWDL", "option": ["0"]}
      ]
    }
  ]
}
```

## 接口与鉴权

- `POST https://api.17honghuoyun.com/api/feishu/addRcmd`
- 鉴权只从本地环境变量读取，脚本不内置任何密钥：
  - `MCN_API_APP_ID` → header `app-id`
  - `MCN_API_APP_SECRET` → header `app-secret`
  - `MCN_API_ACCESS_TOKEN` → body `access_token`
- 其余可选环境变量：`MCN_API_BASE_URL`、`MCN_API_TIMEOUT`、`MCN_API_MAX_MATCHES`。
- 变量定义与安装配置的完整说明见[主技能](../../SKILL.md#凭据与请求)。推单接口与三个查询接口共用同一组变量。
- Headers 还包括 `Content-Type: application/json`、`User-Agent: none-browser itou_request project 1.0`、`Accept-Encoding: gzip`。
- Body：`{"access_token": "<MCN_API_ACCESS_TOKEN>", "data": <上面的 data 对象>}`。
- 逐条发送（与原脚本一致），每条一个请求。
- dry-run 不联网、不需要鉴权；`--send` 时若三个变量缺失，脚本会直接报错并列出缺失项。

首次使用（在本地 shell 中设置，不要写进代码或 JSON）：

```bash
export MCN_API_APP_ID='...'
export MCN_API_APP_SECRET='...'
export MCN_API_ACCESS_TOKEN='...'
```

详细契约与响应示例见 `references/api-contract.md`。

## 输出与机审

脚本把每条的结果汇总为：

| 字段 | 含义 |
|---|---|
| `article_id` | 方案ID |
| `http_status` | HTTP 状态码 |
| `response` | 接口原始 JSON |
| `p_uuid` | 机审通过后的方案 UUID |
| `audit` / `audit_passed` | “通过/不通过” |
| `black_words` | 机审驳回词列表 |

注意：`response.data` 必须是对象才会被识别；若接口返回结构变化，脚本会标记“响应缺少 data 对象”，此时把原始响应贴给用户排查。

## 常见错误

| 报错 | 原因 / 处理 |
|---|---|
| `未知玩法` | `lottery_type` 不在 5 种之内；用标准名或中文名 |
| `未知选项` | 选项不在该玩法映射里；核对中文/代码，注意比分是 `1:0` 不是 `1-0` |
| `play_option 必须是非空数组` | 该场没有玩法 |
| `同一场比赛的玩法 ... 重复` | 同场同玩法合并成一个 `play_option` 条目，多选放 `option` 数组 |
| `最多支持 6 场` | 拆成多单或改为 ≤6 场 |
| `price 必须是数字` | 去掉“元/¥”等符号 |
| `响应缺少 data 对象` | 接口异常或鉴权失败，查看 `response_text` |

## 安全约束

- 不在未确认的情况下推送；干跑结果要展示给用户。
- 不编造比赛ID、账号、价格、正文。
- 鉴权信息只从 `MCN_API_APP_ID` / `MCN_API_APP_SECRET` / `MCN_API_ACCESS_TOKEN` 读取；不要写入代码、JSON、命令行参数或结果文件，也不要输出到聊天。
