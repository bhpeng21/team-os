#!/usr/bin/env bash
# Team OS One-Command Portable Installer
# Symlinks Team OS into Antigravity, OpenAI Codex, and Claude Code global directories,
# and auto-bridges Claude.app's bundled native claude CLI when standalone CLI is absent.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$HOME/.local/bin"
export PATH="$HOME/.local/bin:$HOME/.claude/local:/opt/homebrew/bin:/usr/local/bin:$PATH"

echo "=== Installing Team OS from: $REPO_DIR ==="

# Ensure helper scripts are executable
chmod +x "$REPO_DIR/skills/project-kickoff/scripts/scaffold_project.py"
chmod +x "$REPO_DIR/skills/team-dispatch/scripts/init_task_workbench.py"
chmod +x "$REPO_DIR/skills/team-dispatch/scripts/dispatch_external.sh"

# 1. Antigravity Global Plugin (~/.gemini/config/plugins/team-os)
AGY_PLUGINS_DIR="$HOME/.gemini/config/plugins"
mkdir -p "$AGY_PLUGINS_DIR"
ln -sfn "$REPO_DIR" "$AGY_PLUGINS_DIR/team-os"
echo "[OK] Antigravity plugin linked -> $AGY_PLUGINS_DIR/team-os"

# 2. OpenAI Codex Global Skills (~/.codex/skills/*)
CODEX_SKILLS_DIR="$HOME/.codex/skills"
mkdir -p "$CODEX_SKILLS_DIR"
for skill_dir in "$REPO_DIR/skills"/*; do
  [[ -d "$skill_dir" ]] || continue
  sname="$(basename "$skill_dir")"
  ln -sfn "$skill_dir" "$CODEX_SKILLS_DIR/$sname"
  echo "[OK] Codex skill linked       -> $CODEX_SKILLS_DIR/$sname"
done

# 3. Claude Code Global Skills (~/.claude/skills/*)
CLAUDE_SKILLS_DIR="$HOME/.claude/skills"
mkdir -p "$CLAUDE_SKILLS_DIR"
for skill_dir in "$REPO_DIR/skills"/*; do
  [[ -d "$skill_dir" ]] || continue
  sname="$(basename "$skill_dir")"
  ln -sfn "$skill_dir" "$CLAUDE_SKILLS_DIR/$sname"
  echo "[OK] Claude skill linked      -> $CLAUDE_SKILLS_DIR/$sname"
done

# 4. Auto-bridge Claude.app bundled native CLI to ~/.local/bin/claude if missing
BUNDLED_CLAUDE="$(ls -td "$HOME/Library/Application Support/Claude/claude-code"/*/*/claude.app/Contents/MacOS/claude 2>/dev/null | head -n 1 || true)"
if ! command -v claude >/dev/null 2>&1 && [[ -n "$BUNDLED_CLAUDE" && -x "$BUNDLED_CLAUDE" ]]; then
  cat > "$HOME/.local/bin/claude" <<'WRAPPER'
#!/usr/bin/env bash
LATEST_CLAUDE="$(ls -td "$HOME/Library/Application Support/Claude/claude-code"/*/*/claude.app/Contents/MacOS/claude 2>/dev/null | head -n 1 || true)"
if [[ -n "$LATEST_CLAUDE" && -x "$LATEST_CLAUDE" ]]; then
  exec "$LATEST_CLAUDE" "$@"
fi
echo "Error: Claude Code binary not found inside ~/Library/Application Support/Claude/claude-code/" >&2
exit 1
WRAPPER
  chmod +x "$HOME/.local/bin/claude"
  echo "[OK] Bridged Claude.app native CLI -> $HOME/.local/bin/claude"
fi

# 5. Initialize Git repo in engine source if not already a git repository
if [[ ! -d "$REPO_DIR/.git" ]]; then
  git -C "$REPO_DIR" init -q
  echo "[OK] Initialized Git repository in $REPO_DIR"
fi

echo ""
echo "=== CLI Readiness Check ==="
if command -v codex >/dev/null 2>&1; then
  echo "[READY] codex CLI found: $(command -v codex) ($(codex --version 2>/dev/null || echo 'installed'))"
else
  echo "[WARN]  codex CLI not found on PATH."
fi

if command -v claude >/dev/null 2>&1; then
  echo "[READY] claude CLI found: $(command -v claude) ($(claude --version 2>/dev/null || echo 'installed'))"
else
  echo "[INFO]  claude CLI not found."
fi

echo ""
echo "=== Team OS 安装完成 ==="
