# Project status

Updated 2026-12-31. At most 30 lines.

## On main (with the open stack merged)

- Checks: Nielsen H1–H10, WCAG A1–D2, gamification G1–G15 and Octalysis CD1–CD8, UDL E1–E3: 44 results, one per entry of `heuristics.yaml` and `docs/heuristicas.md`.
- 355 tests pass; pylint (all but the design checks in `.pylintrc`), black and mypy are clean; CI runs tests on 3.10–3.12 and lint.
- `docs/heuristicas.md` §5 uses the scorecard weights of `docs/metodologia.md` §8 (40/30/20/10).
- `src/metrics/engagement.py` and `retention.py` are future work, outside the tool and the methodology.
- Sample platform: 35 of 44 met, scorecard 82.5% (Bom); example report in `docs/exemplo/`.

## Open PRs (stack, all with base `main`; merge in this order)

- #41 §5 weights and future-work metrics ← #42 A2 ← #43 B2 ← #44 C2 ← #45 D2 ← #46 example report and this STATUS.

## Owner decisions

1. The ids of cd1–cd8 and g11–g15 keep their English slugs (`g11_level_progression`); AGENTS.md asks for Portuguese slugs but forbids renaming an id.
2. The severity criterion formula of the scorecard (not spelled out in §8): see `src/metrics/scorecard.py`.
3. AGENTS.md still says "no stacked PRs"; the stacks follow the owner's instruction of 24/12.

## Next steps (no owner decision needed)

1. Design checks still off in `.pylintrc`: re-enable one per PR where the code allows.
2. `exemplo_plataforma/` has no timer, custom ARIA role or unlabeled field, so B2 and D2 pass there trivially; a second sample page could exercise them (own PR, not with a check).
