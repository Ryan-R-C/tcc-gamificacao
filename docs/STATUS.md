# Project status

Updated 2026-12-24. At most 30 lines. Describes the top of the open stack (#17), not `main`.

## State with the stack merged

- Checks: Nielsen H1–H10, WCAG A1/B1/C1/D1, gamification G1–G10 aligned with `heuristics.yaml`, plus Octalysis cd1–cd8 and old g11–g15, and UDL E1–E3 (40 results). 216 tests pass; CI (tests 3.10–3.12, lint) is green.
- `avaliar --config` loads `heuristics.yaml` (severity and name); `--formato` adds `csv`; reports show the weighted scorecard of `docs/metodologia.md` §8. `--categorias` now defaults to all four.
- Sample platform: scorecard 81.0% (Bom); example report in `docs/exemplo/`.

## Open PRs: one stack, merge from the bottom

- #10 (#2–#7) is merged into `main`. Open: #11 scorecard + CSV (base `main`) ← #12 `--config` ← #13 H5 fix ← #14 Nielsen H2/H3/H7/H9/H10 ← #15 default categories ← #16 example report ← #17 gamification G1–G10 ← this STATUS PR.
- After each merge, change the next PR's base to `main` and re-check CI and conflicts.

## Owner decisions

1. Keep or drop cd1–cd8 and g11–g15: not in `docs/heuristicas.md`, they still count toward the gamification score, and g11–g15 clash with "new heuristics continue from G11".
2. The severity criterion formula of the scorecard (not spelled out in §8): see `src/metrics/scorecard.py`.
3. WCAG A2, B2, C2, D2 are in `docs/heuristicas.md` but not in `heuristics.yaml`; only the owner edits the YAML (AGENTS.md), so adding those checks waits for the entries or an ok.

## Next steps (no owner decision needed)

1. `recomendar` should use `RecommendationEngine` (priority and severity groups).
2. Trim `requirements.txt` to the packages `src/` imports (needs the owner's ok to remove).
