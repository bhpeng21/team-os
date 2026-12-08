---
name: team-dispatch
description: >-
  跨厂商多 Agent 分级调度与硬核质量网关。在项目内执行重度分析、多空盲审挑刺（如美股个股/财报/异动评估）、跨模型交叉 Code Review、或同题创意赛马（Arena）时调用。内置 L1-L4 模型与思考强度路由表、物理沙盒工位隔离（防偷看串味），以及红线核查、爆炸半径量化与 Unslop 一页纸决策简报卡点。
---

# Team Dispatch（多 Agent 分级调度与质量网关）

本技能用于在项目日常运营中调度内部子 Agent 与外部异构 Agent（Codex CLI / Claude CLI），确保**事实先行、盲审物理隔离、额度精准分级、汇报零废话**。

详细的三家模型与思考强度参数映射见 [model-routing.md](./references/model-routing.md)。

## Step 1：选择三大通用调度模式（拒绝过度流程化）

根据用户请求的轻重与项目默认档位（`Eco` / `Standard` / `Max`），自动选择其一：

1. **模式 A：单兵快办（L1~L2，`Eco` 或随手快问）**
   - *适用*：查实时行情异动、快讯解读、日常语言对练、小范围代码微调。
   - *执行*：主管直接调用工具或派 1 个内部 **`flash`（Gemini 4 Neon）** 子 Agent 秒级闭环，**默认不唤醒外部 CLI 浪费配额**。
2. **模式 B：主创 + 1 轮沙盒盲审挑刺（L3 主力，重仓/攻关升 L4）**
   - *适用*：美股标的深度评估、关键架构方案定型、GitLab 核心代码合并前交叉审查。
   - *铁律*：**默认只跑 1 轮背靠背物理隔离盲审，直接收卷提炼分歧表**；严禁默认拉多轮群聊嘴仗（仅当用户看完简报主动点名追问某条分歧时，才单点定向追问）。
3. **模式 C：同题赛马竞技场（Arena，L3~L4）**
   - *适用*：无唯一标准答案的设计与巧思任务（如电子请柬动效方案、动画分镜创意、棘手算法的多路线实现）。
   - *执行*：给 Antigravity、Codex、Claude 下发**完全相同的需求工单**，在各自隔离工位（代码仓库则用独立 `git worktree`）独立产出成品，并排呈交用户挑选。

---

## Step 2：执行模式 B / 模式 C 的标准四步流水线

### 1. 读项目记忆 & 锁定唯一客观事实底稿（L1 Fact Lock）
- 先读取项目 `<project>/memory/` 下的长期背景、个人红线 `guardrails.md` 及相关标的/模块活页档案。
- 派出内部 **`flash` 级子 Agent（数据情报官）** 采集最新确定性事实（如美股项目调用 `market-realtime` 获取实时盘前盘后价、分时 K 线、`^VIX`、`^TNX`、突发新闻，并结合 `search_web` 核查最新财报/指引；代码项目提取相关文件与 Git Diff）。
- **事实底稿严禁掺杂主观买点或推荐倾向**，确保干净交接（Clean Handoff）。

### 2. 初始化物理隔离工位（防偷看 / 防串味）
运行 [init_task_workbench.py](./scripts/init_task_workbench.py) 生成本次任务目录与各 Agent 独立工位：

```bash
python3 "<本技能目录>/scripts/init_task_workbench.py" \
  --project "<项目根目录>" \
  --slug "<任务简短标识，如 TSLA_eval>" \
  --facts-file "<已生成的客观事实文件路径>" \
  --question "<用户的原始问题与本次需回答的核心焦点>" \
  --assign "agy:<角色名1>,<角色名2>" \
  --assign "codex:<角色名>" \
  --assign "claude:<角色名>"
```

该脚本会在 `<project>/tasks/<YYYY-MM-DD_slug>/workbenches/{agy,codex,claude}/` 下分别投递：
- `00_facts.md`（锁死的客观事实底稿）
- `MEMORY_CONTEXT.md`（项目长期记忆与红线快照）
- `ROLE_TASK.md`（自动拼合了该角色的 `roster/<角色>.md` 工牌 + **该项目内 `roster/memories/<角色>.md` 的个人调教手记** + 本次输出要求）

### 3. 跨端并发沙盒唤醒
**同时并发**启动各路角色（写作期间其他方报告尚未生成，且工作区被沙盒锁定在各自工位子目录内，100% 物理防偷看）：

- **Antigravity 内部席位**：使用 `invoke_subagent` 并行启动（例如美股同时启动 `long-fundamental` 中长线多头与 `short-trader` 短线量价交易员，物理拆开长短线视角）。**L1~L4 默认统一传 `Model: "flash"`（即 Gemini 4 Neon）**；在 **L3 / L4** 若主管判断任务逻辑复杂度超出 Neon 承载范围，可动态上调传 **`Model: "pro"` 或 `"inherit"`（即 Gemini 4 Carbon High）**。
- **Codex 与 Claude 外部异构席位**：调用 [dispatch_external.sh](./scripts/dispatch_external.sh) 并行运行（默认统一为 Codex `gpt-6.2-sol` + `xhigh` 极高档，L3/L4 复杂任务可加 `--escalate` 上调为 `gpt-6.2-astra` + `xhigh`；Claude 统一为 `opus` 即 Opus 5.5 + `xhigh` 超高档）：
  ```bash
  "<本技能目录>/scripts/dispatch_external.sh" \
    --vendor codex \
    --workbench "<任务目录>/workbenches/codex" \
    --level L3 \
    --sandbox read-only

  "<本技能目录>/scripts/dispatch_external.sh" \
    --vendor claude \
    --workbench "<任务目录>/workbenches/claude" \
    --level L3 \
    --sandbox read-only
  ```
  *(注：纯投研审计与代码审查一律用 `--sandbox read-only`；需要写代码或跑验算脚本的赛马任务用 `--sandbox workspace-write`，代码仓配合 `git worktree add` 挂载独立工作树。若某外部 CLI 尚未登录或触发限额，脚本会写入状态提示而不阻塞整体流程，如实告知用户即可。)*

### 4. 硬核三卡点收卷汇报（Two-Stage Review + Blast Radius + Unslop）
收齐各工位的 `report_*.md` 后，主管（或中立书记员子 Agent）必须执行三道质量网关，写入 `<任务目录>/99_decision.md` 并直接向用户呈报**不超过一页纸的《决策简报》**：

1. **第一关：个人红线合规检查（前置亮牌）**
   对照 `memory/guardrails.md`，若当前标的或方案触犯用户定下的硬红线（如“财报前 3 天禁开短线重仓”），**必须在简报第一行醒目亮黄牌警告**。
2. **第二关：爆炸半径与证伪线（Blast Radius —— 必填）**
   严禁只谈收益/好处！必须明确量化：*“假如本次看多/设计判断全错，最坏损失或波及范围有多大？出现什么具体价格/指标信号证明逻辑彻底证伪、必须无条件止损或回滚？”*
3. **第三关：`Unslop` 去废话一页纸结构**
   剔除一切无具体数据/代码行号支撑的套话，严格按 4 块输出：
   - **客观事实快照**（带时间戳的核心数据）
   - **视角是否劈叉**（如：中长线基本面 vs 短线进场时机是否冲突）
   - **跨模型核心分歧表**（多头/主创核心依据 ⚡ Codex / Claude 独立抓出的致命隐患）
   - **待董事长拍板的 2~3 个行动选项**（每个选项附带触发条件与止损/兜底线）
