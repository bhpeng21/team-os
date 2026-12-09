---
name: project-kickoff
description: >-
  立项与团队装配引擎。当用户要求创建、初始化或开启一个新项目（如美股投研、英语/日语进阶、动画短片、电子请柬、全栈开发），或为现有代码仓库初始化多 Agent 协作体系时调用。支持五维信息对齐、陌生领域 Coworker 战前领航扫盲与外部开源 Skill 检索借鉴，以及一键生成兼容 Antigravity、Codex、Claude 的项目目录与角色配置。
---

# Project Kickoff（立项与跨端团队装配）

本技能负责将一个新工作方向（或现有代码仓）初始化为结构完整、三端兼容（Antigravity + Codex + Claude）、带独立长期记忆与专属角色池的项目基地。

## Step 1：战前判断与五维关键信息确认（严禁跳过）

动手生成文件前，先判断用户对该领域的熟悉度，并用**不超过 3~5 个精炼问题**完成关键对齐（用户没想好的维度直接提供推荐默认值，允许后续随时补充）：

1. **目标与业务边界**：核心交付目标是什么？做什么、明确不做什么？（例如美股：正股/ETF 还是含期权？长短线兼顾还是单一周期？语言学习：读写看财报还是母语口语写作？）
2. **熟悉度与协作姿态（决定是否先触发领航）**：
   - **若属于用户陌生/跨界领域**（如首次做动画短片、电子请柬交互动效等）：**暂停建项**，立即先执行【战前 Coworker 领航扫盲】：
     1. 先联网检索（`search_web` / `search_marketplace`）该领域是否有成熟的开源 `SKILL.md`、工具链或行业标准工序；
     2. 用大白话向用户拆解：专业人士做这件事分哪 3~5 道工序？最核心的控制旋钮（行话与验收标准）是哪几个？成熟开源方案是怎么做的？
     3. 用户建立基本认知后，再敲定项目结构。
3. **个人红线与硬约束**：有哪些必须写进项目熔断铁律的底线？（如止损纪律、禁用技术栈、禁碰目录等）
4. **默认协同算力档位**：
   - `Eco`：日常轻量单主力高频闭环（推荐：日常语言学习、轻量笔记）；
   - `Standard`（推荐默认）：主力采数据与主创 + 关键节点拉 Codex/Claude 做 1 轮 L3 沙盒盲审挑刺（推荐：美股投研、全栈开发、跨界创作）；
   - `Max`：三家 L4 顶配思考强度全开（适合重仓终审、核心架构攻关）。
5. **现有工具、仓库协作与编译运行拓扑**：
   - 需绑定哪些已安装 MCP/CLI 工具（如美股绑定 `market-realtime`）或初始资料？
   - **若为代码/工程开发项目**，确认其代码托管与编译运行属于以下哪种拓扑：
     1. **场景一（本地完整闭环 / GitHub & GitLab 克隆协作）**：代码与编译测试均在本机完成；若为团队公共仓库，确认是“团队共享 AI 配置（纳入 Git）”还是“个人私用防污染（写入本地 `.git/info/exclude`）”。
     2. **场景二（本地 AI 开发 + 远端 SSH 编译测试混合模式）**：适用于远端内网/Linux 服务器无法直连外网 AI 服务，但编译工具链、依赖或测试环境在远端服务器、本机配有免密 SSH 的场景。需确认：**① SSH Host 别名/地址**、**② 远端专属隔离沙盒目录**、**③ 远端环境加载脚本与编译测试命令**。
     3. **场景三（纯远端 SSH Host 直连模式）**：远端服务器自身可直连外网 AI 服务、直接在远端工作区开发（需在远端机器执行一次 `team-os/install.sh` 并准备远端 `codex` / `claude` CLI）。

## Step 2：运行确定性脚手架生成项目基地

对齐后，确定项目目标路径（若用户已在目标空项目目录内，直接用当前目录 `.`；否则按用户指定路径如 `~/Desktop/work/<project-slug>`），运行脚手架脚本 [scaffold_project.py](./scripts/scaffold_project.py)：

```bash
python3 "<本技能目录>/scripts/scaffold_project.py" \
  --mode init \
  --path "<目标项目绝对路径>" \
  --name "<项目名称>" \
  --tier "<Eco|Standard|Max>" \
  --pack "<us-stocks|fullstack-dev|language-learning|creative-navigator|general>"
```

脚本会自动创建：
- `AGENTS.md` 与 `CLAUDE.md`（三端自动识别的项目场地规章）
- `memory/`（项目长期浓缩记忆区：`overview.md`、`guardrails.md`、`entities/`，严格与单次任务草稿分离，防记忆腐烂）
- `roster/`（本项目专属角色工牌 `*.md`）与 `roster/memories/`（**仅限本项目隔离**的员工个人调教成长手记）
- `tasks/`（日常单次隔离工作流水线目录）
- `.codex/agents/*.toml` 与 `.claude/agents/*.md`（同源自动编译出的原生子 Agent 定义）

## Step 3：注入用户定制信息并重编译三端角色

脚手架生成后，根据用户在 Step 1 确认的具体答案：
1. 编辑 `<目标项目>/AGENTS.md` 与 `<目标项目>/memory/guardrails.md`，填入该项目的真实数据源约束（如美股项目写明优先调用 `market-realtime` 获取实时盘前盘后报价、分时 K 线、VIX/美债与快讯）及个人红线；
2. **代码与远程编译拓扑专项配置（按 Step 1 第 5 维所选场景落地）**：
   - **团队公共 Git 仓个人私用防污染（场景一 / 场景二可选）**：若用户不希望将个人 AI 协作目录推送到公共 GitHub/GitLab 仓库，将 `AGENTS.md`、`CLAUDE.md`、`memory/`、`roster/`、`tasks/`、`.agents/`、`.codex/`、`.claude/` 追加写入 `<目标项目>/.git/info/exclude`（不触碰仓库公共 `.gitignore`）。
   - **本地 AI 开发 + 远端 SSH 编译测试桥接（场景二必配）**：
     - 在 `<目标项目>/AGENTS.md` 中固化**单向增量同步 + 非交互远端编译测试**标准范式（避免用零碎 `git commit/push` 传半成品，也防止非交互 SSH 挂起）：
       ```bash
       rsync -az --delete \
         --exclude='.git' --exclude='memory/' --exclude='roster/' --exclude='tasks/' \
         --exclude='.agents/' --exclude='.codex/' --exclude='.claude/' \
         ./ <SSH主机>:<远端沙盒目录>/ \
       && ssh -o BatchMode=yes -o ConnectTimeout=10 <SSH主机> \
         "source <远端环境脚本> && cd <远端沙盒目录> && <编译与测试命令>"
       ```
       *(注：后续多工蜂 `git worktree` 并行施工时，各工蜂分别同步至 `<远端沙盒目录>_wt<N>` 独立子目录防冲突；模式 B 异构只读盲审官仅在本地审查代码 Diff 与拉回的编译测试日志，无需连接 SSH。)*
     - 在 `<目标项目>/memory/guardrails.md` 中写入硬红线：**“远端 SSH 操作严格锁定在指定沙盒目录 `<远端沙盒目录>*` 内，严禁越界读写远端其他路径或执行高危系统命令。”**
   - **纯远端 SSH Host 直连（场景三）**：提醒确认远端机器已运行 `./install.sh` 完成技能与规则软链挂载。
3. 按需增删或微调 `<目标项目>/roster/*.md` 中的员工角色卡（**不要在立项第 1 天凭空编造一堆死板的行业剧本 Playbooks**，保持只用通用调度动作起步）；
4. 每次修改 `roster/` 后，执行一次角色同步编译：
   ```bash
   python3 "<本技能目录>/scripts/scaffold_project.py" --mode sync-roles --path "<目标项目绝对路径>"
   ```

## Step 4：校验并交付使用指引

确认目录文件生成无误后，简洁告知用户：
1. 已创建的项目路径、默认算力档位及装配入职的员工名单；
2. **界面挂载提示**：若当前对话不在该项目内，提醒用户在 Antigravity 左侧 **`Projects`** 点击添加/打开该目录（只需 1 次；Codex/Claude 桌面端若想可视化查看也可按需打开同一目录）；
3. **日常使用心法**：进入该项目后，**任意新建一个对话（New Conversation）天然就是满血主管**（建议一事一新对话，防长上下文衰减），且任何规则或新岗位后续均可随时口头补充。
