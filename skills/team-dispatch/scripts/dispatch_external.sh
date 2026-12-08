#!/usr/bin/env bash
# Team OS External Heterogeneous Agent Dispatcher (Codex CLI & Claude CLI)
# Unified high-tier model & xhigh reasoning effort routing with L3/L4 escalation support.

set -euo pipefail

export PATH="$HOME/.local/bin:$HOME/.claude/local:/opt/homebrew/bin:/usr/local/bin:$PATH"

VENDOR=""
WORKBENCH=""
LEVEL="L3"
SANDBOX="read-only"
ROLE_FILE="ROLE_TASK.md"
OUTPUT=""
EPHEMERAL="false"
ESCALATE="false"
CUSTOM_MODEL=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --vendor) VENDOR="$2"; shift 2 ;;
    --workbench) WORKBENCH="$2"; shift 2 ;;
    --level) LEVEL="$2"; shift 2 ;;
    --sandbox) SANDBOX="$2"; shift 2 ;;
    --role-file) ROLE_FILE="$2"; shift 2 ;;
    --output) OUTPUT="$2"; shift 2 ;;
    --model) CUSTOM_MODEL="$2"; shift 2 ;;
    --escalate) ESCALATE="true"; shift 1 ;;
    --ephemeral) EPHEMERAL="true"; shift 1 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "$VENDOR" || -z "$WORKBENCH" ]]; then
  echo "Usage: dispatch_external.sh --vendor <codex|claude> --workbench <dir> [--level L1|L2|L3|L4] [--escalate] [--model <slug>] [--sandbox read-only|workspace-write] [--role-file ROLE_TASK.md] [--output report.md] [--ephemeral]" >&2
  exit 2
fi

if [[ ! -d "$WORKBENCH" ]]; then
  echo "Workbench directory does not exist: $WORKBENCH" >&2
  exit 2
fi

WORKBENCH="$(cd "$WORKBENCH" && pwd)"
[[ -z "$OUTPUT" ]] && OUTPUT="report_${VENDOR}.md"
STATUS_FILE="$WORKBENCH/status_${VENDOR}.txt"

PROMPT="请严格读取本工作目录下的 ${ROLE_FILE}、MEMORY_CONTEXT.md 与 00_facts.md，按岗位职责与交付契约独立完成深度分析报告（直接输出正文干货，严禁客套废话）。"

if [[ "$VENDOR" == "codex" ]]; then
  if ! command -v codex >/dev/null 2>&1; then
    msg="SKIPPED: 本机未找到 codex CLI，请确认 ~/.local/bin/codex 已安装。"
    echo "$msg" | tee "$STATUS_FILE"
    exit 0
  fi

  # L1~L4 unified default: gpt-6.2-sol + xhigh; L3/L4 with --escalate -> gpt-6.2-astra + xhigh
  if [[ -n "$CUSTOM_MODEL" ]]; then
    CODEX_MODEL="$CUSTOM_MODEL"
  elif [[ "$ESCALATE" == "true" && ( "$LEVEL" == "L3" || "$LEVEL" == "L4" ) ]]; then
    CODEX_MODEL="${TEAM_OS_CODEX_ESCALATE_MODEL:-gpt-6.2-astra}"
  else
    CODEX_MODEL="${TEAM_OS_CODEX_MODEL:-gpt-6.2-sol}"
  fi
  CODEX_EFFORT="${TEAM_OS_CODEX_EFFORT:-xhigh}"

  EXTRA_ARGS=()
  [[ "$EPHEMERAL" == "true" ]] && EXTRA_ARGS+=("--ephemeral")

  echo "[Team-OS] Dispatching Codex (level=${LEVEL}, model=${CODEX_MODEL}, effort=${CODEX_EFFORT}, sandbox=${SANDBOX})..."
  if codex exec \
    --skip-git-repo-check \
    -C "$WORKBENCH" \
    --sandbox "$SANDBOX" \
    -m "$CODEX_MODEL" \
    -c "model_reasoning_effort=\"${CODEX_EFFORT}\"" \
    "${EXTRA_ARGS[@]}" \
    -o "$WORKBENCH/$OUTPUT" \
    "$PROMPT" > "$WORKBENCH/run_${VENDOR}.log" 2>&1; then
    echo "SUCCESS: $WORKBENCH/$OUTPUT" | tee "$STATUS_FILE"
  else
    echo "ERROR: Codex 调用失败或达到会员限额，详见 $WORKBENCH/run_${VENDOR}.log" | tee "$STATUS_FILE"
    exit 0
  fi

elif [[ "$VENDOR" == "claude" ]]; then
  if ! command -v claude >/dev/null 2>&1; then
    msg="SKIPPED: 未找到 claude CLI，请运行 Team OS 的 ./install.sh 自动桥接 Claude.app 内置引擎并执行 claude auth login。"
    echo "$msg" | tee "$STATUS_FILE"
    exit 0
  fi

  # L1~L4 unified: Opus 5.5 (opus alias) + xhigh
  if [[ -n "$CUSTOM_MODEL" ]]; then
    CLAUDE_MODEL="$CUSTOM_MODEL"
  else
    CLAUDE_MODEL="${TEAM_OS_CLAUDE_MODEL:-opus}"
  fi
  CLAUDE_EFFORT="${TEAM_OS_CLAUDE_EFFORT:-xhigh}"

  if [[ "$SANDBOX" == "read-only" ]]; then
    ALLOWED_TOOLS="Read,Glob,Grep,WebSearch,WebFetch"
  else
    ALLOWED_TOOLS="Read,Edit,Write,Bash,Glob,Grep,WebSearch,WebFetch"
  fi

  echo "[Team-OS] Dispatching Claude (level=${LEVEL}, model=${CLAUDE_MODEL}, effort=${CLAUDE_EFFORT}, sandbox=${SANDBOX})..."
  if (cd "$WORKBENCH" && claude -p "$PROMPT" \
      --model "$CLAUDE_MODEL" \
      --effort "$CLAUDE_EFFORT" \
      --allowedTools "$ALLOWED_TOOLS" \
      > "$WORKBENCH/$OUTPUT" 2> "$WORKBENCH/run_${VENDOR}.log"); then
    echo "SUCCESS: $WORKBENCH/$OUTPUT" | tee "$STATUS_FILE"
  else
    echo "ERROR: Claude 调用失败、尚未执行 'claude auth login' 或达到会员限额，详见 $WORKBENCH/run_${VENDOR}.log" | tee "$STATUS_FILE"
    exit 0
  fi

else
  echo "Unsupported vendor: $VENDOR (expected codex or claude)" >&2
  exit 2
fi
