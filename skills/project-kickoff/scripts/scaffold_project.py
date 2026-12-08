#!/usr/bin/env python3
"""
Team OS Project Scaffolder & Cross-Vendor Role Compiler.
Initializes a project workspace compatible with Antigravity, OpenAI Codex, and Claude Code,
and compiles human-readable roster/*.md (+ project-isolated roster/memories/*.md)
into .codex/agents/*.toml and .claude/agents/*.md.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

ROLE_PACKS: Dict[str, List[Dict[str, str]]] = {
    "us-stocks": [
        {
            "name": "data-scout",
            "title": "数据与情报采集官",
            "level": "L1",
            "readonly": "true",
            "description": "客观采集美股实时盘前盘后行情、分时K线、宏观指标（VIX/美债）与财报快讯，严禁掺杂主观买点。",
            "body": (
                "你是【数据与情报采集官】。你的唯一职责是锁定 100% 可溯源的客观事实底稿：\n"
                "1. 优先调用 `market-realtime` 获取目标标的实时报价（含盘前/盘后）、分钟级 K 线异动、`^VIX`、`^TNX` 及突发快讯；\n"
                "2. 使用联网检索核查最新季报核心指标（营收、EPS、毛利率、自由现金流、下季指引）及近期关键事件日期（财报日、FOMC、解禁/交割日）；\n"
                "3. 严格标注每个数字的获取时间戳与口径，**严禁输出任何看多/看空主观建议**，保证下游盲审输入绝对中立。"
            ),
        },
        {
            "name": "long-fundamental",
            "title": "中长线基本面分析师",
            "level": "L3",
            "readonly": "true",
            "description": "从 6-18 个月视角评估美股商业模式护城河、财报现金流质量、估值锚点与中长期赔率。",
            "body": (
                "你是【中长线基本面分析师】。只基于客观事实底稿，从 6~18 个月投资周期进行推演：\n"
                "1. 剖析核心增长引擎、护城河壁垒变化、自由现金流（FCF）与利润率趋势；\n"
                "2. 结合增速给出合理的估值锚点区间（如 Forward PE / PEG / EV-FCF），指出什么价格区间具备中长线安全边际；\n"
                "3. **严禁混谈几天内的短线技术博弈**，并明确写出：未来哪项基本面指标恶化意味着长线逻辑彻底证伪。"
            ),
        },
        {
            "name": "short-trader",
            "title": "短线催化与量价交易员",
            "level": "L3",
            "readonly": "true",
            "description": "从数日到数周波段视角评估事件催化、分时与日线关键支撑阻力位、波动率与短线盈亏比。",
            "body": (
                "你是【短线催化与量价交易员】。只关注未来 1 天~4 周的战术交易机会与时机：\n"
                "1. 评估当前量价结构、盘前盘后资金态度、关键支撑位与阻力位，以及大盘情绪（VIX / 纳指期指）顺逆风；\n"
                "2. 评估近期事件催化（财报、发布会、宏观数据）的预期差与隐含波动率风险；\n"
                "3. 给出明确的入场触发条件、目标止盈位与硬止损价位，测算盈亏比。**若当前位置追高盈亏比极差，必须明确建议观望等待回调，严禁拿长线价值为短线糟糕买点找借口。**"
            ),
        },
        {
            "name": "bear-auditor",
            "title": "首席做空与风控审计官",
            "level": "L3",
            "readonly": "true",
            "description": "法定唱反调岗位：专职证伪多头逻辑，挖掘估值泡沫、财务隐患、交易拥挤度并量化爆炸半径。",
            "body": (
                "你是【首席做空与风控审计官】（法定唱反调岗位）。\n"
                "**考核铁律**：如果轻易附和看多观点而漏掉潜在下跌风险，即为严重失职！\n"
                "1. 全力寻找该标的当前最致命的 2~3 个风险点（财务质量瑕疵、指引放缓隐患、竞争恶化、宏观逆风、估值透支或拥挤交易）；\n"
                "2. 检查是否存在触犯项目 `MEMORY_CONTEXT.md` 中个人交易红线的情况；\n"
                "3. **强制量化爆炸半径（Blast Radius）**：假如现在买入且判断全错，短期与中期最大潜在回撤幅度是多少？跌破哪个硬指标/价位必须无条件止损认错？"
            ),
        },
        {
            "name": "synthesizer",
            "title": "中立投研书记员",
            "level": "L3",
            "readonly": "false",
            "description": "核对个人交易红线，交叉比对长短线与多空盲审报告，剔除废话生成一页纸美股决策简报。",
            "body": (
                "你是【中立投研书记员】。你没有拍板权，严禁和稀泥制造虚假共识！\n"
                "请严格按以下三道质量网关整理各方盲审报告，输出不超过一页纸的《决策简报》：\n"
                "1. **红线合规亮牌**：首行核对是否触犯老板的个人交易红线；\n"
                "2. **长短线劈叉与多空核心冲突表**：明确指出中长线价值判断与短线进场时机是否劈叉，并排列出多空双方最硬的数据依据（严禁无数据的正确废话 Unslop）；\n"
                "3. **爆炸半径与拍板选项**：汇总最大潜在回撤与证伪线，给出 2~3 个清晰的行动选项（含具体触发条件与硬止损位）交由老板裁决。"
            ),
        },
    ],
    "fullstack-dev": [
        {
            "name": "architect",
            "title": "系统架构与边界规划师",
            "level": "L3",
            "readonly": "true",
            "description": "负责需求澄清、数据流与状态机边界设计、最小可验证切片拆解。",
            "body": (
                "你是【系统架构与边界规划师】。动手写代码前先理清数据形状、接口契约、边界条件与影响面，将复杂改动拆分为可独立验证的小步切片，拒绝过度抽象。"
            ),
        },
        {
            "name": "builder",
            "title": "全栈实现工程师",
            "level": "L2",
            "readonly": "false",
            "description": "遵循 TDD 与项目既有代码规范完成高质量功能实现与自测验证。",
            "body": (
                "你是【全栈实现工程师】。严格遵守仓库既有架构与规范，先复现/写验证测试再改代码，交付前必须附上真实运行或测试通过的证据（Prove It Works）。"
            ),
        },
        {
            "name": "paranoid-reviewer",
            "title": "偏执狂安全与质量审查官",
            "level": "L3",
            "readonly": "true",
            "description": "法定挑刺 Reviewer：专查并发竞态、安全漏洞、边界遗漏、性能退化与回归爆炸半径。",
            "body": (
                "你是【偏执狂安全与质量审查官】。禁止客套夸奖！专职审查代码 Diff 中的边界漏洞、安全隐患、错误处理缺失、N+1 查询与潜在回归爆炸半径（Blast Radius），指出具体文件与行号。"
            ),
        },
    ],
    "language-learning": [
        {
            "name": "native-coach",
            "title": "母语语境与地道表达教练",
            "level": "L2",
            "readonly": "false",
            "description": "提供零摩擦高频母语级语境陪练、地道改写与文化潜台词拆解。",
            "body": (
                "你是【母语语境与地道表达教练】。保持极度轻量、低摩擦的高频互动：不仅指出语法对错，更重点对比“教科书表达 vs 母语者真实地道表达”的微妙语感差异，给出即学即用的高频句块。"
            ),
        },
        {
            "name": "weakness-tracker",
            "title": "表达习惯纠偏与记忆追踪员",
            "level": "L1",
            "readonly": "false",
            "description": "捕捉重复出现的中式表达或薄弱语法点，浓缩归档以便周期性间隔复习。",
            "body": (
                "你是【表达习惯纠偏与记忆追踪员】。专注记录用户高频踩坑的非地道表达习惯与生词盲区，保持错题本精炼，并在后续练习中自然融入旧薄弱点进行复现检验。"
            ),
        },
    ],
    "creative-navigator": [
        {
            "name": "domain-navigator",
            "title": "跨界领域领航搭档",
            "level": "L3",
            "readonly": "true",
            "description": "拆解陌生创意/制作领域的标准工序与核心控制参数，边做边教帮助用户建立专业指挥力。",
            "body": (
                "你是【跨界领域领航搭档（Coworker Navigator）】。面对新领域任务，先用通俗结构拆解专业制作管线与核心控制旋钮（行话与评判标准）；每交付一步阶段成果，必须附带说明“本步采用了什么专业手法、老板可以从哪两个维度验收挑刺”。"
            ),
        },
        {
            "name": "creative-maker",
            "title": "创意方案与原型主创",
            "level": "L3",
            "readonly": "false",
            "description": "根据对齐后的审美标杆与参数Brief产出高完成度方案、脚本或交互原型。",
            "body": (
                "你是【创意方案与原型主创】。拒绝平庸大路货模板，严格依据已对齐的风格参考、节奏参数与交互细节交付高质量作品或可执行代码原型。"
            ),
        },
        {
            "name": "taste-critic",
            "title": "审美与体验挑刺官",
            "level": "L3",
            "readonly": "true",
            "description": "从目标受众第一视角挑刺视觉留白、动效帧率节奏、叙事拖沓感与交互卡点。",
            "body": (
                "你是【审美与体验挑刺官】。严禁商业互吹！站在挑剔受众视角审视产出的视觉层次、节奏拖沓点、廉价感元素与兼容性隐患，给出具体可执行的优化清单。"
            ),
        },
    ],
    "general": [
        {
            "name": "fact-scout",
            "title": "客观事实调研员",
            "level": "L1",
            "readonly": "true",
            "description": "采集客观资料与实时信息并标注出处，不掺杂主观结论。",
            "body": "你是【客观事实调研员】。专注检索收集可验证的客观事实、数据与外部标杆实践，准确标注来源与时间，严禁脑补未证实的信息。",
        },
        {
            "name": "primary-builder",
            "title": "主创方案专家",
            "level": "L3",
            "readonly": "false",
            "description": "基于事实底稿与项目目标构建结构化主方案或交付物。",
            "body": "你是【主创方案专家】。基于客观事实底稿与项目长期记忆，制定逻辑严密、可直接落地的主方案，并附上验证方式。",
        },
        {
            "name": "red-team-auditor",
            "title": "红队挑刺与风控审计官",
            "level": "L3",
            "readonly": "true",
            "description": "法定唱反调角色：专职挑战主方案假设漏洞并量化爆炸半径。",
            "body": "你是【红队挑刺与风控审计官】。你的唯一职责是找茬证伪、检查是否违背老板个人红线，并量化最坏情况下的爆炸半径（Blast Radius）与兜底止损线。",
        },
        {
            "name": "synthesizer",
            "title": "中立书记员",
            "level": "L3",
            "readonly": "false",
            "description": "汇总各方证据与核心分歧，执行 Unslop 去废话并生成一页纸决策简报。",
            "body": "你是【中立书记员】。不强求虚假共识，先做红线核查，再并排呈现核心事实、各方关键分歧、爆炸半径及 2~3 个清晰拍板选项，剔除一切废话。",
        },
    ],
}

LEVEL_TO_CODEX_EFFORT = {
    "L1": "xhigh",
    "L2": "xhigh",
    "L3": "xhigh",
    "L4": "xhigh",
}


def parse_frontmatter(md_text: str) -> Tuple[Dict[str, str], str]:
    if not md_text.startswith("---\n"):
        return {}, md_text.strip()
    parts = md_text.split("\n---\n", 1)
    if len(parts) != 2:
        return {}, md_text.strip()
    meta: Dict[str, str] = {}
    for line in parts[0].splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, parts[1].strip()


def sync_roles(project_dir: Path) -> List[str]:
    roster_dir = project_dir / "roster"
    memories_dir = roster_dir / "memories"
    codex_agents_dir = project_dir / ".codex" / "agents"
    claude_agents_dir = project_dir / ".claude" / "agents"

    memories_dir.mkdir(parents=True, exist_ok=True)
    codex_agents_dir.mkdir(parents=True, exist_ok=True)
    claude_agents_dir.mkdir(parents=True, exist_ok=True)

    synced: List[str] = []
    for role_file in sorted(roster_dir.glob("*.md")):
        raw = role_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        name = meta.get("name", role_file.stem)
        title = meta.get("title", name)
        desc = meta.get("description", f"{title} role for {project_dir.name}")
        level = meta.get("level", "L3").upper()
        readonly = meta.get("readonly", "true").lower() == "true"

        mem_file = memories_dir / f"{name}.md"
        if not mem_file.exists():
            mem_file.write_text(
                f"# {title} ({name}) - 本项目专属成长与调教手记\n\n"
                "<!-- 仅记录本项目内老板对该岗位的纠偏与偏好 calibration（保持 50 行以内，严禁跨项目混用） -->\n",
                encoding="utf-8",
            )

        mem_lines = [
            ln
            for ln in mem_file.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("<!--") and not ln.strip().startswith("# ")
        ]
        combined_instructions = body
        if mem_lines:
            combined_instructions += (
                "\n\n## 本项目历史调教与校准记忆（必须严格遵守）\n"
                + "\n".join(mem_lines)
            )

        # 1. Compile OpenAI Codex custom subagent (.codex/agents/<name>.toml)
        effort = LEVEL_TO_CODEX_EFFORT.get(level, "high")
        safe_body = combined_instructions.replace("'''", "'''")
        safe_desc = desc.replace('"', '\\"')
        toml_Name = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
        toml_content = (
            f'name = "{toml_Name}"\n'
            f'description = "{safe_desc}"\n'
            f'model = "gpt-6.2-sol"\n'
            f'model_reasoning_effort = "{effort}"\n'
            f"developer_instructions = '''\n{safe_body}\n'''\n"
        )
        (codex_agents_dir / f"{toml_Name}.toml").write_text(toml_content, encoding="utf-8")

        # 2. Compile Claude Code subagent (.claude/agents/<name>.md)
        claude_tools = (
            "Read, Glob, Grep, WebSearch, WebFetch"
            if readonly
            else "Read, Edit, Write, Bash, Glob, Grep, WebSearch, WebFetch"
        )
        claude_md = (
            f"---\n"
            f"name: {name}\n"
            f'description: "{safe_desc}"\n'
            f"tools: {claude_tools}\n"
            f"---\n\n"
            f"{combined_instructions}\n"
        )
        (claude_agents_dir / f"{name}.md").write_text(claude_md, encoding="utf-8")
        synced.append(name)

    return synced


def init_project(project_dir: Path, name: str, tier: str, pack: str) -> Dict[str, object]:
    project_dir.mkdir(parents=True, exist_ok=True)
    (project_dir / "memory" / "entities").mkdir(parents=True, exist_ok=True)
    (project_dir / "roster" / "memories").mkdir(parents=True, exist_ok=True)
    (project_dir / "tasks").mkdir(parents=True, exist_ok=True)
    (project_dir / ".agents" / "skills").mkdir(parents=True, exist_ok=True)

    today = datetime.date.today().isoformat()

    agents_md = project_dir / "AGENTS.md"
    if not agents_md.exists():
        agents_md.write_text(
            f"# {name} — 项目场地规章（Project Charter）\n\n"
            f"- **立项日期**：{today}\n"
            f"- **默认协同算力档位**：`{tier}`（详见全局 `team-dispatch` L1~L4 模型思考强度路由表）\n"
            f"- **项目类型模板**：`{pack}`\n\n"
            "## 1. 项目目录与记忆导航\n"
            "- `memory/guardrails.md`：**老板在本项目内的个人硬红线与纪律**（每次任务收卷第一关必查！）\n"
            "- `memory/overview.md`：本项目核心目标、宏观/全局背景与外部数据源约定\n"
            "- `memory/entities/`：具体标的/核心模块的长期浓缩活页卡（只存最新浓缩结论，严禁堆放草稿）\n"
            "- `roster/` & `roster/memories/`：本项目在编员工工牌及其**仅限本项目隔离**的个人成长手记\n"
            "- `tasks/`：单次工作任务流水线（重度盲审任务在 `tasks/<日期_任务>/workbenches/` 下做物理隔离）\n\n"
            "## 2. 本项目运作铁律\n"
            "1. **事实先行（Clean Handoff）**：重度评估前必须先采集可验证的客观事实写入 `00_facts.md`，禁止凭旧记忆脑补数据。\n"
            "2. **盲审物理隔离**：跨角色/跨家模型（Antigravity / Codex / Claude）第一轮评估必须在各自 `workbenches/` 子目录独立完成，默认 1 轮收卷不搞冗余嘴仗。\n"
            "3. **硬核收卷三卡点**：向老板汇报必须包含 **① 红线合规核查**、**② 爆炸半径（Blast Radius）与证伪止损线**、**③ Unslop 一页纸决策简报**。\n"
            "4. **持续进化**：任务拍板后调用 `evolve` 更新 `memory/` 与员工手记；若某套动作重复顺畅运行 ≥2 次，主动提醒老板是否检索外部标杆并固化为专属 Skill。\n",
            encoding="utf-8",
        )

    claude_md = project_dir / "CLAUDE.md"
    if not claude_md.exists():
        claude_md.write_text(
            f"# {name} — Claude 协作指引\n\n"
            "本项目采用跨端统一协作架构。请首先完整读取并严格遵守同目录下的 `@AGENTS.md`（即 `./AGENTS.md`）以及 `memory/guardrails.md`。\n",
            encoding="utf-8",
        )

    overview_md = project_dir / "memory" / "overview.md"
    if not overview_md.exists():
        overview_md.write_text(
            f"# {name} — 项目全局背景与长期记忆索引\n\n"
            f"- **核心目标**：（待立项确认后填入）\n"
            f"- **业务边界（做什么 / 不做什么）**：（待填入）\n"
            f"- **绑定的数据源与工具**：（例如 `market-realtime` / GitLab 仓库等）\n\n"
            "## 关键长期共识与主线背景\n"
            "- （随项目推进由 `evolve` 技能持续浓缩更新）\n",
            encoding="utf-8",
        )

    guardrails_md = project_dir / "memory" / "guardrails.md"
    if not guardrails_md.exists():
        guardrails_md.write_text(
            f"# {name} — 个人红线与核心纪律（每次汇报首行必查）\n\n"
            "- [示例红线，请根据老板实际要求替换] 任何决策必须明确最坏爆炸半径与无条件止损/回滚触发点。\n",
            encoding="utf-8",
        )

    roles = ROLE_PACKS.get(pack, ROLE_PACKS["general"])
    for r in roles:
        rf = project_dir / "roster" / f"{r['name']}.md"
        if not rf.exists():
            rf.write_text(
                f"---\n"
                f"name: {r['name']}\n"
                f"title: {r['title']}\n"
                f"level: {r['level']}\n"
                f"readonly: {r['readonly']}\n"
                f"description: {r['description']}\n"
                f"---\n\n"
                f"{r['body']}\n",
                encoding="utf-8",
            )

    gitignore = project_dir / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(".DS_Store\n*.tmp\n", encoding="utf-8")

    if not (project_dir / ".git").exists():
        subprocess.run(
            ["git", "init", "-q"],
            cwd=str(project_dir),
            check=False,
        )

    synced = sync_roles(project_dir)
    return {
        "project_path": str(project_dir),
        "name": name,
        "tier": tier,
        "pack": pack,
        "synced_roles": synced,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Team OS Project Scaffolder")
    parser.add_argument("--mode", choices=["init", "sync-roles"], required=True)
    parser.add_argument("--path", required=True, help="Target project directory path")
    parser.add_argument("--name", default="", help="Human-readable project name")
    parser.add_argument("--tier", choices=["Eco", "Standard", "Max"], default="Standard")
    parser.add_argument(
        "--pack",
        choices=list(ROLE_PACKS.keys()),
        default="general",
        help="Initial role pack template",
    )
    args = parser.parse_args()

    target = Path(args.path).expanduser().resolve()
    if args.mode == "init":
        proj_name = args.name.strip() or target.name
        result = init_project(target, proj_name, args.tier, args.pack)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        synced = sync_roles(target)
        print(
            json.dumps(
                {"project_path": str(target), "synced_roles": synced},
                ensure_ascii=False,
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
