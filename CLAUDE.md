# CLAUDE.md — tcc-gamificacao

Undergraduate thesis (TCC, UNINTER) by Vagner: a PRISMA literature review plus a Python 3.10+ CLI (BeautifulSoup, PyYAML) that statically evaluates the HTML of gamified learning platforms against 44 heuristics (Nielsen, WCAG 2.1, gamification and Octalysis, UDL). The rules, map and commands are in AGENTS.md, imported below; this file adds how Claude Code works here.

@AGENTS.md

## Quick reference

- Install: `pip install -r requirements-dev.txt` (add `pip install -e .` for `tcc-avaliar`).
- Test: `pytest tests/ -v`. Lint: `pylint src/ --disable=import-error`, `black --check src/ tests/` (black 26.5.1), `mypy src/ --ignore-missing-imports`. There is no build step.
- Run: `python -m src.cli avaliar --plataforma exemplo_plataforma --output /tmp/relatorio.html`.
- Layout: `src/` (cli, analyzers, reporters, metrics, models, utils, config), `tests/unit` and `tests/integration`, `docs/` (thesis documents in Portuguese, `STATUS.md`), `exemplo_plataforma/`.
- Language: code, commits, PRs and agent docs in English; talk to Vagner in Portuguese.

## Memory: `.claude/MEMORY.md`

Plain text, committed, so it survives a new cloud container. It holds the current stage of the plan, the next step, the open PRs with their merge order, Vagner's decisions and the pending ones.

- Read it at the start of every session (the `SessionStart` hook prints it) and continue from its next step.
- Update it at the end of each stage and commit it with that stage's last PR.
- `docs/STATUS.md` stays the short public state of `main`; MEMORY.md is the working plan.

## Work rules

- **Stacked PRs.** One branch and one PR per task, each branch on top of the previous one, every PR with base `main` and the merge order in its description ("Stack: #A → #B → #C. This is 2 of 3.").
- **Never merge.** Ask Vagner to merge only when every PR of the stack has green CI and no conflict. After he merges, check that each branch's commits reached `main` (`git log origin/main..origin/<branch>` is empty); if a PR landed on an old branch, open a rescue PR.
- **Decisions are Vagner's.** Record open questions in MEMORY.md and STATUS; do not choose for him.
- **Compaction.** When a stage of the plan is done (PR open, CI checked, MEMORY.md updated and committed), compact the session (`/compact` with a summary of the next step; in a cloud session the context is also summarized automatically). Nothing needed later may live only in the conversation.

## Swarm in worktrees

The main session is the orchestrator: it plans, delegates, reviews and talks to Vagner. It does not write the code of a task itself.

1. **Plan.** Split the stage into small tasks, one PR each, in merge order. Write them into MEMORY.md.
2. **Implement.** For each task, start a subagent with an isolated git worktree (Agent tool with `isolation: "worktree"`; worktrees live in `.claude/worktrees/`, which git ignores). Give it the task, the branch name and the branch to start from (the previous task's branch, or `origin/main` for the first). It follows TDD and the definition of done in AGENTS.md, commits, and reports the branch and check results.
3. **Review.** A second subagent, or the orchestrator, reviews the diff against AGENTS.md (scope in `docs/`, IDs, language, tests, unchanged behaviour for refactors). Fixes go back to the implementer.
4. **Publish.** The orchestrator pushes the branch, opens the PR with base `main` and the merge order, and checks CI and conflicts.
5. **Close the stage.** Update MEMORY.md and STATUS, then compact.

## Claude Code notes

- **Session start.** The `SessionStart` hook (`.claude/hooks/session_start.sh`) prints the branch, warns when the session is on `main`, counts uncommitted files, hints at the venv and pastes `.claude/MEMORY.md` and `docs/STATUS.md` into the context. If it warns about `main`, create the task branch before editing.
- **Next task.** `/next-task [task]` takes the next step of `.claude/MEMORY.md` (or `docs/STATUS.md`, or the task you pass) to a commit. Only the owner invokes it; it never pushes or opens a PR without a yes.
- **Permissions** (`.claude/settings.json`). Tests, the CLI, pylint, mypy, `black --check`, `sha256sum` and local git (read, switch, add, commit, fetch) run without asking. Formatting with black, `pip install`, `git push`, `gh pr create`/`merge`, `gh api`, `rm -rf`, `git reset --hard` and edits to the four thesis documents or `src/config/heuristics.yaml` ask first. Reading `.env` files, force-pushing and pushing to `main` are denied.
- **Personal settings** go in `.claude/settings.local.json`, which git ignores.

## Branch names

- Name every branch in English, as `<type>/<short-description>` in lowercase kebab-case: `feat/spec-index`, `fix/lost-queue-reservation`, `docs/rule-traceability`.
- Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`, `style`, and `swarm` for parallel swarm tasks.
- A stage or roadmap task goes in the description, after the type: `feat/stage-04-presidio-anonymizer`, `feat/t-11-trama-plan`.
- No Portuguese words, no generated names such as `claude/modest-shannon-m98ybh`, and no bare numbers such as `pr-8`. If a tool creates a branch with such a name, rename it before the first push (`git branch -m <new-name>`).
