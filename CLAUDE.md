# CLAUDE.md — tcc-gamificacao

@AGENTS.md

## Claude Code notes

- **Session start.** The `SessionStart` hook (`.claude/hooks/session_start.sh`) prints the branch, warns when the session is on `main`, counts uncommitted files, hints at the venv and pastes `docs/STATUS.md` into the context. If it warns about `main`, create the task branch before editing.
- **Next task.** `/next-task [task]` takes the first next step of `docs/STATUS.md` (or the task you pass) to a commit on a new branch from `main`. Only the owner invokes it; it never pushes or opens a PR without a yes.
- **Permissions** (`.claude/settings.json`). Tests, the CLI, pylint, mypy, `black --check`, `sha256sum` and local git (read, switch, add, commit, fetch) run without asking. Formatting with black, `pip install`, `git push`, `gh pr create`/`merge`, `gh api`, `rm -rf`, `git reset --hard` and edits to the four thesis documents or `src/config/heuristics.yaml` ask first. Reading `.env` files, force-pushing and pushing to `main` are denied.
- **Personal settings** go in `.claude/settings.local.json`, which git ignores.
