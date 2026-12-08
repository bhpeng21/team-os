# L1–L4 跨厂商模型与思考强度分级路由表

本表定义 `Team OS` 在调度三家 Agent 时的统一模型与思考强度标准：

| 级别 | 典型任务定位 | Antigravity 子 Agent | Codex CLI 参数 (`dispatch_external.sh`) | Claude CLI 参数 (`dispatch_external.sh`) | 动态升级（Escalation）规则 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **L1** | **客观采集与整理**<br>抓 `market-realtime` 行情、拉快讯、格式清洗、记忆归档 | **Gemini 4 Neon (Extra High)**<br>*(API 传 `Model: "flash"`)* | **GPT-6.2-Sol 极高档**<br>`-m gpt-6.2-sol -c model_reasoning_effort="xhigh"` *(仅点名外部时唤醒)* | **Opus 5.5 超高档**<br>`--model opus --effort xhigh` *(仅点名外部时唤醒)* | L1 纯数据搬运默认由本端 Neon 直接秒办，不额外消耗外部额度 |
| **L2** | **常规单点执行 (`Eco`)**<br>日常语言陪练、单票快评、常规模块开发、战前领航扫盲 | **Gemini 4 Neon (Extra High)**<br>*(API 传 `Model: "flash"`)* | **GPT-6.2-Sol 极高档**<br>`-m gpt-6.2-sol -c model_reasoning_effort="xhigh"` | **Opus 5.5 超高档**<br>`--model opus --effort xhigh` | 保持默认高规格直出 |
| **L3** | **异构盲审挑刺 (`Standard` 默认)**<br>美股做空与风控独立审计、核心代码交叉 Review、Arena 比稿 | **Gemini 4 Neon (Extra High)**<br>*(API 传 `Model: "flash"`)*<br>↳ *不足时升 **Gemini 4 Carbon (High)** (`"pro"` / `"inherit"`)* | **GPT-6.2-Sol 极高档**<br>`-m gpt-6.2-sol -c model_reasoning_effort="xhigh"`<br>↳ *按需升 **GPT-6.2-Astra 极高档** (`--escalate`)* | **Opus 5.5 超高档**<br>`--model opus --effort xhigh` | 主管发现 Neon 推理深度不足时升 Carbon High；Codex 遇复杂逻辑加 `--escalate` 升 `gpt-6.2-astra` |
| **L4** | **极限决战攻坚 (`Max` / 手动点名)**<br>重仓美股终审、极难诡异 Bug 溯源、核心底层架构定型 | **Gemini 4 Neon (Extra High)**<br>↳ *默认按需直升 **Gemini 4 Carbon (High)** (`"pro"` / `"inherit"`)* | **GPT-6.2-Sol 极高档**<br>↳ *优先升 **GPT-6.2-Astra 极高档** (`-m gpt-6.2-astra`, `xhigh`)* | **Opus 5.5 超高档**<br>`--model opus --effort xhigh` | 三家旗舰顶配火力全开 |

## 平台底层接口说明与配额提示
1. **Antigravity 子 Agent 接口说明**：`invoke_subagent` 底层接口的 `Model` 字段仅接受枚举值 `"flash"`（对应 **Gemini 4 Neon**）、`"pro"` / `"inherit"`（对应主窗口 **Gemini 4 Carbon High**）与 `"flash_lite"`，子 Agent 的内部思考强度由平台自动托管，不可传入非枚举自定义字符串。
2. **Codex 会话侧边栏显示**：正式盲审与赛马不传 `--ephemeral`，记录自动出现在 Codex 桌面端对应项目侧边栏；临时杂活可传 `--ephemeral` 无痕运行。
3. **会员限额提醒**：由于三端均采用 `xhigh` + `Opus 5.5` / `GPT-6.2` 极高规格，在 Pro / Plus 会员 5 小时滚动限额窗口下，L1/L2 日常轻量任务优先在本端闭环，把外部唤醒集中留给 L3/L4 高价值盲审与赛马。
