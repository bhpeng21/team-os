#!/usr/bin/env python3
"""
Initializes an isolated task directory with per-vendor sandboxed workbenches
(workbenches/agy, workbenches/codex, workbenches/claude) so blind reviews cannot peek at siblings.
"""

import argparse
import datetime
import json
import re
import shutil
from pathlib import Path
from typing import Dict, List


def collect_memory_context(project_dir: Path) -> str:
    mem_dir = project_dir / "memory"
    chunks: List[str] = []
    for fname in ["guardrails.md", "overview.md"]:
        fpath = mem_dir / fname
        if fpath.exists():
            chunks.append(fpath.read_text(encoding="utf-8").strip())

    entities_dir = mem_dir / "entities"
    if entities_dir.exists():
        entity_files = sorted(entities_dir.glob("*.md"))[:10]
        if entity_files:
            chunks.append("## 相关历史标的/模块浓缩档案")
            for ef in entity_files:
                chunks.append(f"### {ef.stem}\n" + ef.read_text(encoding="utf-8").strip())
    return "\n\n---\n\n".join(chunks) if chunks else "（暂无历史项目记忆）"


def build_role_brief(project_dir: Path, role_name: str, question: str) -> str:
    role_path = project_dir / "roster" / f"{role_name}.md"
    mem_path = project_dir / "roster" / "memories" / f"{role_name}.md"

    role_text = (
        role_path.read_text(encoding="utf-8").strip()
        if role_path.exists()
        else f"# 角色：{role_name}\n请以专业、独立、严苛的视角完成本次任务。"
    )
    mem_notes = ""
    if mem_path.exists():
        lines = [
            ln
            for ln in mem_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("<!--") and not ln.strip().startswith("# ")
        ]
        if lines:
            mem_notes = "\n\n## 你在本项目内的历史调教手记（必须严格遵守）\n" + "\n".join(lines)

    return (
        f"# 本次独立工位任务书（角色：`{role_name}`）\n\n"
        f"## 1. 老板核心问题\n{question}\n\n"
        f"## 2. 你的岗位职责与考核立场\n{role_text}{mem_notes}\n\n"
        "## 3. 强制交付契约（Unslop & Evidence Gate）\n"
        "- 严禁脑补未证实的数字！一切分析必须锚定同目录下的 `00_facts.md`（如需二次联网查证新证据，必须注明精确来源与时间）。\n"
        "- 先检查是否触犯 `MEMORY_CONTEXT.md` 中的老板个人红线。\n"
        "- **必须量化爆炸半径（Blast Radius）与证伪条件**：如果判断错误，最坏代价是什么？出现什么信号必须止损/回滚？\n"
        "- 砍掉一切正确的废话与客套铺垫，直奔核心论据与数字。\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize isolated multi-agent workbenches")
    parser.add_argument("--project", required=True, help="Project root directory")
    parser.add_argument("--slug", required=True, help="Short task slug, e.g. TSLA_earnings")
    parser.add_argument("--facts-file", default="", help="Path to locked objective facts markdown")
    parser.add_argument("--question", required=True, help="Core question or brief for this run")
    parser.add_argument(
        "--assign",
        action="append",
        default=[],
        help="Vendor-to-roles mapping, e.g. --assign codex:bear-auditor --assign agy:long-fundamental,short-trader",
    )
    args = parser.parse_args()

    project_dir = Path(args.project).expanduser().resolve()
    safe_slug = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fff]", "_", args.slug.strip())
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    task_dir = project_dir / "tasks" / f"{stamp}_{safe_slug}"
    task_dir.mkdir(parents=True, exist_ok=True)

    master_facts = task_dir / "00_facts.md"
    if args.facts_file and Path(args.facts_file).expanduser().exists():
        src_facts = Path(args.facts_file).expanduser().resolve()
        if src_facts != master_facts:
            shutil.copyfile(src_facts, master_facts)
    elif not master_facts.exists():
        master_facts.write_text(
            f"# 客观事实底稿（任务：{args.question}）\n\n（请数据情报官在此填入带时间戳的确定性数据）\n",
            encoding="utf-8",
        )

    memory_snapshot = collect_memory_context(project_dir)
    assignments: Dict[str, List[str]] = {}
    for item in args.assign:
        if ":" not in item:
            continue
        vendor, roles_csv = item.split(":", 1)
        v = vendor.strip().lower()
        roles = [r.strip() for r in roles_csv.split(",") if r.strip()]
        if v and roles:
            assignments.setdefault(v, []).extend(roles)

    if not assignments:
        assignments = {"agy": ["primary-builder"], "codex": ["red-team-auditor"], "claude": ["red-team-auditor"]}

    workbenches_info: Dict[str, Dict[str, object]] = {}
    for vendor, roles in assignments.items():
        wb = task_dir / "workbenches" / vendor
        wb.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(master_facts, wb / "00_facts.md")
        (wb / "MEMORY_CONTEXT.md").write_text(memory_snapshot, encoding="utf-8")

        role_files: List[str] = []
        for r in roles:
            brief = build_role_brief(project_dir, r, args.question)
            rf = wb / f"ROLE_TASK_{r}.md"
            rf.write_text(brief, encoding="utf-8")
            role_files.append(rf.name)

        # Convenience default ROLE_TASK.md when single role is assigned to a CLI vendor
        if len(roles) == 1:
            shutil.copyfile(wb / role_files[0], wb / "ROLE_TASK.md")
        else:
            combined = "\n\n====================\n\n".join(
                (wb / fn).read_text(encoding="utf-8") for fn in role_files
            )
            (wb / "ROLE_TASK.md").write_text(combined, encoding="utf-8")

        workbenches_info[vendor] = {
            "workbench_dir": str(wb),
            "roles": roles,
            "role_files": role_files,
        }

    print(
        json.dumps(
            {
                "task_dir": str(task_dir),
                "facts_file": str(master_facts),
                "decision_file": str(task_dir / "99_decision.md"),
                "workbenches": workbenches_info,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
