# Project status

Updated 2026-12-31. At most 30 lines.

## On main (with the open stack merged)

- Checks: Nielsen H1–H10, WCAG A1/B1/C1/D1, gamification G1–G15 and Octalysis CD1–CD8, UDL E1–E3 (40 results). All are in `docs/heuristicas.md` and `heuristics.yaml` (44 entries; A2, B2, C2, D2 are catalogued but not checked yet).
- 307 tests pass; pylint (all but the design checks in `.pylintrc`), black and mypy are clean; CI runs tests on 3.10–3.12 and lint.
- `requirements.txt` holds only the four packages `src/` imports; tools are in `requirements-dev.txt`.
- Sample platform: scorecard 81.0% (Bom); example report in `docs/exemplo/`.

## Open PRs (stack, all with base `main`; merge in this order)

- #37 catalogue G11–G15, CD1–CD8 and A2–D2 ← #38 cd/g11–g15 report text in Portuguese ← #39 trim `requirements.txt` ← #40 this STATUS.

## Owner decisions

1. Weights: `docs/heuristicas.md` §5 gives 30/30/25/15 (usability, accessibility, gamification, pedagogy), while `docs/metodologia.md` §8 and the tool use 40/30/20/10 (compliance, severity, gamification, accessibility). Which one the thesis keeps.
2. Severities and selectors proposed for A2–D2 in `heuristics.yaml` (alta, alta, media, alta): confirm before the checks are written.
3. `src/metrics/engagement.py` and `retention.py`: usage-log metrics outside `docs/metodologia.md` (see the PR #40 description).
4. The ids of cd1–cd8 and g11–g15 keep their English slugs (`g11_level_progression`); AGENTS.md asks for Portuguese slugs but forbids renaming an id.
5. The severity criterion formula of the scorecard (not spelled out in §8): see `src/metrics/scorecard.py`.
6. AGENTS.md still says "no stacked PRs"; the stacks follow the owner's instruction of 24/12.

## Next steps (no owner decision needed)

1. Once item 2 is confirmed: checks for A2, B2, C2 and D2, one PR each.
2. Design checks still off in `.pylintrc`: re-enable one per PR where the code allows.
