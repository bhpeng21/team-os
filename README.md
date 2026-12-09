# Team OS — 跨厂商多 Agent 矩阵工作系统（可移植引擎仓）

本仓库是你个人的**可移植 AI 团队操作系统引擎（类似私人跨界版 `pstack`）**，将“系统能力引擎”与“具体业务项目数据”彻底解耦。支持 **Antigravity（主力总管） + OpenAI Codex + Claude** 跨厂商异构协同、物理沙盒工位盲审、项目级员工持久养成记忆及陌生领域战前领航。

---

## 一、一键安装与跨机移植

在终端（或让 Agent）运行：

```bash
chmod +x "./install.sh" && "./install.sh"
```

该脚本通过软链接（Symlink）将本仓库同步挂载至三端全局目录（改一处源码，三端实时生效）：
- **Antigravity**：`~/.gemini/config/plugins/team-os`（含全局《总宪章》`rules/AGENTS.md` 与三大核心技能）
- **Codex**：`~/.codex/skills/{project-kickoff,team-dispatch,evolve}`
- **Claude**：`~/.claude/skills/{project-kickoff,team-dispatch,evolve}`

> **授权登录 Claude 终端引擎（仅需 1 次）**：
> `./install.sh` 会自动将你本机 `Claude.app` 内置的原生 `claude` CLI 动态桥接至 `~/.local/bin/claude`（无需联网从 `claude.ai` 下载）。你只需在终端执行一次：
> ```bash
> claude auth login   # 在弹出的浏览器中选择 Claude.ai 订阅账号授权即可，无需 API Key
> ```

---

## 二、核心架构与三大技能闭环

| 核心模块 | 职责说明 |
| :--- | :--- |
| **`rules/AGENTS.md`** | **全局老板总宪章**：强制反讨好直谏、陌生领域先做 Coworker 领航扫盲、主动发现并提醒固化高频套路、硬核收卷三卡点。 |
| **`project-kickoff`** | **立项与团队装配引擎**：五维关键信息对齐（陌生领域先检索外部成熟开源方案并扫盲）→ 一键生成独立项目目录（`AGENTS.md`、`CLAUDE.md`、`memory/`、`roster/`、`tasks/`）并将角色同源编译为 `.codex/agents/*.toml` 与 `.claude/agents/*.md`。 |
| **`team-dispatch`** | **L1–L4 分级沙盒调度与质量网关**：支持**单兵快办**、**1 轮物理隔离盲审挑刺**、**Arena 同题赛马**；收卷强制检查个人红线、量化**爆炸半径（Blast Radius）**并通过 `Unslop` 输出一页纸《决策简报》。 |
| **`evolve`** | **记忆反哺与借力造 Skill**：拍板后浓缩更新项目 `memory/`、调教项目级隔离的下属个人手记 `roster/memories/`；需要沉淀新 Skill 时强制**“先外搜成熟开源 Skill 学习 → 拆解讲透 → 融合定制”**。 |

---

## 三、日常标准工作流

1. **开启新项目**：
   - 推荐先在 Antigravity 左侧 `Projects` 新建/打开一个空文件夹（如 `~/Desktop/work/us-stocks`），在对话中说：*“用 `project-kickoff` 初始化当前美股投研项目”*；
   - 或在任意窗口说：*“帮我在 `~/Desktop/work/us-stocks` 立项美股投研项目”*，建好后在左侧 `Projects` 打开该目录。
2. **项目内日常指挥**：
   - 在该项目下**任意新建一个对话（New Conversation）天然就是满血主管**（建议一事一新窗，既共享 `memory/` 长期记忆，又保持上下文清爽）。
3. **重度任务与记忆生长**：
   - 下达任务（如 *“深度评估一下 TSLA 中长线与本周短线机会”*）→ 团队自动锁事实、开沙盒工位盲审、呈报一页纸决策简报；
   - 你拍板或纠正某个分析师后，主管自动通过 `evolve` 更新项目记忆与该下属的成长手记。

---

## 四、当前模型与思考强度标准

- **Antigravity 子 Agent**：L1~L4 统一使用 **`Model: "inherit"`**（100% 继承你在主窗口选定的模型与思考强度，如日常高频用 `Gemini 4 Neon (Extra High)`，深度攻关用 `Gemini 4 Carbon (High)`）。
- **OpenAI Codex**：L1~L4 默认统一使用 **`gpt-6.2-sol` + `xhigh`（极高档）**；L3/L4 按需通过 `--escalate` 升级为 **`gpt-6.2-astra` + `xhigh`**。
- **Claude**：L1~L4 默认统一使用 **Opus 5.5（`--model opus --effort xhigh` 超高档）**。

详细映射见 `skills/team-dispatch/references/model-routing.md`。

---

## 五、后续进化路线备忘录

已论证定型的下一阶段架构升级（2 层扁平跨厂商工蜂池、`spec-build` 工程构建技能、`memory/` 冷热扩容、NotebookLM 人机双轨研习库）详见 [ROADMAP.md](./ROADMAP.md)。
