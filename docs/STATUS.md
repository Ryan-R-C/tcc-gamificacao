# Project status

Updated 2026-12-19. At most 30 lines.

## On main

- Usability, accessibility, gamification and content (UDL) analyzers, HTML/JSON/Markdown reports, recommendations and the sample platform. 21 tests pass.
- No CI on `main`. The README shows `.github/workflows/ci.yml` and a broken `avaliar --heuristicas` command.
- `heuristics.yaml` is not read by the code; `--config` is ignored. Without `--categorias`, `avaliar` skips UDL.
- `black --check src/ tests/` would reformat 21 files; `mypy` reports 3 errors.

## Open PRs: a stack of seven, reviewed on 2026-12-19

- #1 (PRISMA literature) ← #2 (G10–G15) ← #3 (usage-log metrics) ← #4 (CI, `tmp/`) ← #5 (`comparar` spreadsheet) ← #6 (fixes) ← #7 (simpler CLI, English help).
- Review: #1, #4 and #7 need changes (patches are ready); close #2, #3, #5 and #6.
- No PR renames the `avaliar` and `recomendar` subcommands.

## Next steps

1. Owner: close #2, #3, #5 and #6.
2. #4 first: apply its review patch 0001, rebase onto `main`, format with black 26.5.1 in a `style:` commit, merge; require the check in `main` branch protection.
3. #1: apply its review patches, change the base to `main`, run black 26.5.1, merge.
4. #7: redo it from `main` as a small PR, with its review patch.
5. Fix the README: the real `avaliar` command and the structure that exists.
