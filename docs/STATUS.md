# Project status

Updated 2026-12-30. At most 30 lines.

## On main

- Checks: Nielsen H1–H10, WCAG A1/B1/C1/D1, gamification G1–G10 aligned with `heuristics.yaml`, plus Octalysis cd1–cd8 and old g11–g15, and UDL E1–E3 (40 results). 231 tests pass; pylint (all but the design metrics in `.pylintrc`), black and mypy are clean; CI (tests 3.10–3.12, lint) runs on every PR.
- `avaliar --config` loads `heuristics.yaml` (severity and name); `--formato` adds `csv`; reports show the weighted scorecard of `docs/metodologia.md` §8; `--categorias` defaults to all four.
- README has English diagrams of the tool and the PRISMA protocol (#29, #30).
- `recomendar` groups recommendations by priority (`RecommendationEngine`) and shows the scorecard.
- Sample platform: scorecard 81.0% (Bom); example report and screenshot in `docs/exemplo/`.

## Open PRs (stack, all with base `main`; merge in this order)

- #31 small pylint C/R fixes ← #32 stable order of the report recommendations ← #33 lines over 100 characters ← #34 `.pylintrc` and full pylint in CI, and this STATUS.

## Owner decisions

1. Keep or drop cd1–cd8 and g11–g15: not in `docs/heuristicas.md`, they still count toward the gamification score, and g11–g15 clash with "new heuristics continue from G11".
2. The severity criterion formula of the scorecard (not spelled out in §8): see `src/metrics/scorecard.py`.
3. WCAG A2, B2, C2, D2 are in `docs/heuristicas.md` but not in `heuristics.yaml`; only the owner edits the YAML, so those checks wait for the entries or an ok.
4. Trim `requirements.txt` to what `src/` imports (selenium, playwright, pandas and others are unused).
5. `src/metrics/engagement.py` and `retention.py` (usage-log metrics, since 2026-12-16) are outside `docs/metodologia.md`; AGENTS.md asks for the owner's approval to keep them.
6. AGENTS.md still says "no stacked PRs"; the stacks of 24/12 followed the owner's instruction.

## Next steps (no owner decision needed)

1. Once the owner decides on items 1, 3, 4 and 5 above, one small PR each.
2. Design metrics turned off in `.pylintrc`: split `avaliar()` (79 statements) and `gamification.py` (1135 lines), then re-enable the checks one by one.
