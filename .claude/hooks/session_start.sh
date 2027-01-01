#!/usr/bin/env bash
# Claude Code SessionStart hook: whatever this script prints goes into the session context.
# Shows the branch, warns on main, counts uncommitted files and pastes .claude/MEMORY.md and docs/STATUS.md.
# Manual test: echo '{"source":"startup"}' | bash .claude/hooks/session_start.sh
set -u

root="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"
cd "$root" || exit 0

payload="$(cat 2>/dev/null || true)"
source_name="$(printf '%s' "$payload" | sed -n 's/.*"source"[[:space:]]*:[[:space:]]*"\([a-z]*\)".*/\1/p')"

branch="$(git branch --show-current 2>/dev/null || true)"
[ -n "$branch" ] || branch="(detached HEAD or not a git repository)"

echo "## Session in tcc-gamificacao (${source_name:-startup})"
echo
echo "Branch: ${branch}"
if [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
  echo "WARNING: you are on main. Before editing, create the task branch: git switch -c <type>/<topic> origin/main"
fi
dirty="$(git status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
if [ "${dirty:-0}" != "0" ]; then
  echo "${dirty} file(s) with uncommitted changes (see git status)."
fi
if [ ! -d venv ] && [ ! -d .venv ] && [ -z "${VIRTUAL_ENV:-}" ]; then
  echo "No venv found: python -m venv venv && source venv/bin/activate && pip install -r requirements-dev.txt"
fi
echo
if [ -f .claude/MEMORY.md ]; then
  echo "### .claude/MEMORY.md (continue from its next step; update and commit it at the end of each stage)"
  echo
  cat .claude/MEMORY.md
  echo
else
  echo ".claude/MEMORY.md is missing: create it (see CLAUDE.md)."
  echo
fi
if [ -f docs/STATUS.md ]; then
  echo "### docs/STATUS.md"
  echo
  cat docs/STATUS.md
else
  echo "docs/STATUS.md is missing: tell the owner."
fi
exit 0
