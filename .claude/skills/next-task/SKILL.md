---
name: next-task
description: Takes the next step of .claude/MEMORY.md or docs/STATUS.md (or the task given as argument) to a commit on a new branch, with a test, the checks and STATUS updated. Never pushes or opens a PR without the owner.
disable-model-invocation: true
argument-hint: "[optional task; without it, step 1 of Next steps]"
---

# Next task in tcc-gamificacao

Follow `AGENTS.md`. Requested task: $ARGUMENTS

1. **Starting point.** `git status` must be clean; if it is not, stop and show what is pending. Run `git fetch origin`.
2. **Pick.** Without an argument, the task is the next step in `.claude/MEMORY.md`, or else step 1 of "Next steps" in `docs/STATUS.md`. If a step is the owner's (closing, merging or rebasing open PRs, repository settings), skip to the first step an agent can do and say so.
3. **Scope.** Check the task against `docs/heuristicas.md` and `docs/metodologia.md`. Stop and ask if it needs a new heuristic, a change to the thesis documents or `src/config/heuristics.yaml`, a module outside the methodology, a new dependency, or a rename of an existing subcommand, flag, category or heuristic ID: those decisions are the owner's.
4. **Branch.** `git switch -c <type>/<short-topic> origin/main` (for example `docs/readme-avaliar-command`), or from the previous task's branch when the task continues an open stack.
5. **Test first.** Write the test in `tests/unit/` or `tests/integration/` and confirm with `pytest tests/ -v` that it fails for the right reason.
6. **Smallest change.** Implement only what the task asks. New code, comments and docstrings in English; user-facing CLI and report text in Portuguese, like the rest of the tool. Do not change `exemplo_plataforma/` in the same commit as the check it validates.
7. **Checks.**
   - `pytest tests/ -v` green.
   - `pylint src/ --errors-only --disable=import-error` clean.
   - `black --check` on the files you touched (black 26.5.1). If `.github/workflows/ci.yml` is already on `main`, `black --check src/ tests/` on the whole tree.
   - `mypy src/ --ignore-missing-imports`: no new errors in the files you touched.
   - If the CLI changed: `python -m src.cli avaliar --plataforma exemplo_plataforma --categorias usabilidade acessibilidade gamificacao educacional --formato json --output /tmp/relatorio.json` ends with "Relatório salvo em", and `python -m src.cli recomendar --resultado /tmp/relatorio.json --output /tmp/recomendacoes.md` works.
8. **Docs.** Update `docs/STATUS.md` (date and next steps, at most 30 lines) and the README if a command changed.
9. **Commit.** `git add` only the task's files and `git commit -m "<type>(<scope>): <English description>"`; formatting goes in a separate `style:` commit.
10. **Hand-off.** Show `git log --oneline origin/main..HEAD`, `git diff --stat origin/main` and the check results. Propose the PR title and body from `.github/pull_request_template.md`, base `main`. Run `git push` or `gh pr create` only after the owner says yes.
