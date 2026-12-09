# Team OS 后续进化路线备忘录（ROADMAP）

本文档记录已充分论证并拍板定型、留待后续按需实装的四大进化模块。所有架构取舍与工程细节均已锁定，未来需要启用任意模块时，直接让主管按对应编号（`B1`~`B4`）落地开发即可。

---

## B1：2 层扁平 · 跨厂商混编工蜂池（顶配会员算力满血架构）

### 1. 设计目标
当 Antigravity、OpenAI Codex、Claude 三方均配备高额度/顶配会员时，打破“外部 Codex/Claude 仅在模式 B 做只读审稿”的算力闲置状态，让三家旗舰模型在大型工程与 `Max` 档任务中**同台下场实干**。

### 2. 核心架构红线（防踩坑铁律）
- **砍掉第 2 层“中间小队长”，严禁 3 层科层套娃**：
  - 不搞“大总管 → Codex/Claude 小队长 → 小队内部子工蜂”的三层结构，杜绝多层转述导致的细节丢失（Game of Telephone）、外部黑盒失控以及高达 4~15 倍的无效协调税（Coordination Tax）。
  - *唯一例外*：仅在**纯只读全仓大检索 / 巨型代码库盘点**场景下，可按需放开外部 Claude 的内置只读搜索子 Agent 辅助翻找文件、隔离脏数据（Context Pollution Defense）；凡涉及**动手写业务代码**，一律不搞三层嵌套。
- **不搞单机多开同平台个人订阅账号**：
  - 单个顶配账号已支持本机并发跑 3~5 个重度 CLI 进程，真实瓶颈在于人类验收与合并速度；单机多个人号切 `CODEX_HOME` 摩擦高且有厂商风控风险。极端批处理峰值采用按量 API Key 做溢出兜底。

### 3. 标准拓扑：1 个扁平总管 + 跨厂商平级工蜂池（最多 2 层）

```text
                     【董事长（你）】
                            │
          【第 1 层：Antigravity 主窗口（唯一扁平大总管 / 总架构师）】
           （负责与老板对齐、锁死代码契约、拆解切片任务书，直接一对一管到每只工蜂）
                            │
     ┌──────────────────────┼──────────────────────┬──────────────────────┐
     ▼                      ▼                      ▼                      ▼
【第 2 层：平级跨厂商混编工蜂池（各自挂 roster 工牌，在独立 git worktree 闭环交付）】
 Gemini 工蜂 1         Codex 工蜂 1          Codex 工蜂 2          Claude 工蜂 1
(本端 subagent)      (独立 codex 进程 1)   (独立 codex 进程 2)   (独立 claude 进程 1)
 擅长：本端 MCP 工具   擅长：后端核心算法、  擅长：数据迁移、      擅长：复杂前端交互、
 联动与胶水层集成       并发逻辑与严苛单测    边界用例补全          大模块重构与审计
```

- **岗位（`roster`）与执行者解耦**：`roster/*.md` 是“岗位工牌”，底下的 Gemini 子 Agent、多个并发 `codex` 进程、多个并发 `claude` 进程是平级员工。需要 Codex 多出力时，由大总管直接在终端并发拉起多个独立 `codex` 工位进程，每只工蜂拿一手需求、回传一手测试报错日志。

### 4. 待实装改动清单
- [ ] 升级 `skills/team-dispatch/scripts/init_task_workbench.py`：支持同厂商多实例工位分配（如 `codex_1`、`codex_2`、`claude_1`）及自动创建/挂载独立 `git worktree` 分支目录。
- [ ] 升级 `skills/team-dispatch/scripts/dispatch_external.sh`：支持绑定指定 `git worktree` 工作目录进行施工模式（`workspace-write`）并发调度，并在完工后支持跨厂商交叉互审各自 Worktree 的 Git Diff。

---

## B2：新增第 4 核心技能 `spec-build`（带三档分流阀与双编译后端的工程构建 Skill）

### 1. 架构定位
- **必须固化为独立 Skill（`skills/spec-build/SKILL.md`）**：不放缺乏执行约束力的普通参考文档，不塞进每轮必读的全局 `AGENTS.md`，也不揉成抽掉硬核工程检查点的泛化通用 Skill。
- **四大核心技能闭环分工**：
  - `project-kickoff`：管 Day 0 立项建房、开发拓扑与团队装配；
  - `spec-build`（新增）：管软件与工程项目从模糊想法、代码契约骨架到多工蜂切片 TDD 落地；
  - `team-dispatch`：管调研决策、架构定型与 PR 合入前的跨家沙盒盲审与赛马；
  - `evolve`：管事后记忆浓缩、员工调教、新技能沉淀与旧对话归档。

### 2. Step 0：三档规模自适应分流阀（防杀鸡用牛刀）
1. **微任务（预计 < 100 行 / 单文件小脚本 / 明确小 Bug）**
   → **直接放行**：跳过重流程，当前对话直接快写快测。
2. **中型特性（涉及 2~4 个文件联动、单模块新功能）**
   → **轻量切片模式**：反问 2~3 句对齐边界 → 拆 3~5 个纵向小切片（Vertical Slices）→ 单工作区串行接力派干净工蜂（每片跑通测试变绿后再派新工蜂写下一片，彻底免疫长对话上下文腐烂）。
3. **大型系统 / 多模块新项目（从 0 到 1 或跨 4+ 模块大改造）**
   → **完整装甲模式（吸收 `obra/superpowers` 与 `gstack` 精髓）**：
   - **Phase 1 反问对齐与架构盲审**：苏格拉底式反问逼清边界 → 产出架构草案 → 调 `team-dispatch` 模式 B 做 1 轮跨家架构挑刺；
   - **Phase 2 单线程立最小可运行骨架（Walking Skeleton）**：绝不在空地上直接四路横切！先单线程搭好工程骨架、**编译器可校验的真实代码级接口契约（如 TypeScript 类型定义 / Python Protocol / Schema）**与测试基线并 `git commit`；
   - **Phase 3 纵向小切片排期（`PLAN.md`）**：将各模块拆为 2~5 分钟可独立编译验证的纵向小切片，标明串行依赖与可并行批次（无需人类手动开 4 个聊天窗当传话筒，全程盯 1 个主控总管窗口）；
   - **Phase 4 跨厂商工蜂池施工 + 强制 TDD**：调用 **B1 跨厂商工蜂池**，独立模块开 `git worktree` 并发写，有依赖切片串行接力写，严格执行“写测试/验证编译 → 写实现过测试 → 提交分支”；
   - **Phase 5 两段式卡点合入（Two-Stage Review）**：第一关核对接口契约与需求完整性；第二关调 `team-dispatch` 模式 B 异构只读审 Diff，通过后合入主干并触发 `evolve`。

### 3. 原生兼容双编译/测试执行后端（联动 `project-kickoff` 三种远程拓扑）
- **本地编测后端**：直接在本地主目录或各 `git worktree` 内运行编译器与测试套件。
- **本地 AI + 远端 SSH 混合编测后端**（针对远端内网服务器无外网、编译工具链在远端的场景）：
  - 每只工蜂完成代码修改后，自动执行 `rsync -az --delete`（排除 `memory/`、`roster/`、`tasks/` 等 AI 目录）增量同步至远端隔离目录 `<远端沙盒目录>_wt<工蜂编号>`；
  - 通过 `ssh -o BatchMode=yes -o ConnectTimeout=10` 显式 `source` 远端环境脚本并运行编译与测试，将一手编译器报错抓回本地工位自动闭环修复；
  - 模式 B 异构盲审官仅在本地审查代码 Diff 与拉回的构建测试日志，无需触碰远端 SSH。

---

## B3：长期项目 `memory/` 扩容与防膨胀机制

### 1. 待解决的现状痛点
目前 [init_task_workbench.py](./skills/team-dispatch/scripts/init_task_workbench.py) 采用 `sorted(entities_dir.glob("*.md"))[:10]` 按文件名字母序硬取前 10 张实体活页卡。当长期美股项目（50+ 标的）或大型代码仓库（30+ 模块）积累文件增多后，字母靠后的目标卡片（如 `TSLA.md`）会被挤出前 10 名而漏载；同时 `guardrails.md` 与 `overview.md` 长期追加也会缓慢变厚。

### 2. 三层扩容方案
- [ ] **1. 按需精准挂载（替代字母前 10 硬截断）**：
  为 `init_task_workbench.py` 增加 `--entities <A,B>` 显式指定参数 + 基于 `--question` 文本的实体名自动匹配逻辑，每次仅将当次任务相关的 1~5 张实体卡装入 `MEMORY_CONTEXT.md`（即使 `entities/` 存有数百张卡片也保持极低上下文开销）。
- [ ] **2. 冷热分层归档（`memory/archive/`）**：
  超过 60~90 天未触碰的已清仓标的、已废弃方案或冻结旧模块，移入 `memory/archive/` 冷库，平时不参与自动检索注入，仅在历史回溯时按需调阅。
- [ ] **3. 周期性记忆瘦身（Memory GC）**：
  在 `evolve` 中增加周期性“记忆合并大扫除”动作，将 `guardrails.md`、`overview.md` 与 `roster/memories/*.md` 中同类或过时的条目合并提纯，严格锁死单文件行数上限（如 ≤ 80 行）。

---

## B4：Google NotebookLM“人机双轨制”个人研习知识库联动

### 1. 人机双轨物理分工（互补而非替代）
- **本地 `memory/`（给 AI 看的作战指令卡）**：只存极短、极硬的结论、估值锚/接口约束与红线，服务于 AI 毫秒级高信噪比执行。
- **Google NotebookLM（给老板自己长脑子的私人研习库）**：按项目分类，专门沉淀项目中的**架构选型来龙去脉（ADR）、核心算法原理深度拆解、跨界领航学到的行业标准知识与高价值外部参考资料**——利用 NotebookLM 的零幻觉溯源问答、双人播客音频（Audio Overview，适合通勤复习）、闪卡与测验功能服务个人长期成长。

### 2. 两条候选打通路径（实装时二选一或组合）
- **路径 A：稳健云同步路线（推荐优先落地）**
  1. 在 `evolve` 或跨界领航节点增加可选动作：将值得长期研习的知识提炼为结构化教学笔记，存入 `<project>/learning/<主题>.md`；
  2. 配合 Antigravity 官方 **Google Drive 插件**（`antigravity-plugins-official/plugin/gdrive`）将 `learning/` 文档同步至云端对应项目目录，在 NotebookLM 中直接挂载 Drive 文档源。
- **路径 B：极客 CLI / MCP 全自动路线**
  - 接入开源社区 `notebooklm-mcp-cli`（`nlm` CLI / 本地 `notebooklm-mcp` 服务）或 Google 预览版 `notebook.googleapis.com/mcp`，由 Agent 直接通过命令行建本（`nlm notebook create`）、投喂知识源（`nlm source add`）乃至自动触发生成复习播客音频（注：个人版 CLI 依赖浏览器 Cookie 会话同步，过期时重跑一次 `nlm login` 即可）。
