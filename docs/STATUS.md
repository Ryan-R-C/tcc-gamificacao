# Project status

Updated 2026-12-31. At most 30 lines.

## On main (with the open stack merged)

- Checks: Nielsen H1–H10, WCAG A1–D2, gamification G1–G15 and Octalysis CD1–CD8, UDL E1–E3: 44 results, one per entry of `heuristics.yaml` and `docs/heuristicas.md`.
- 359 tests pass; pylint (all but the design checks in `.pylintrc`), black and mypy are clean; CI runs tests on 3.10–3.12 and lint.
- `docs/heuristicas.md` §5 uses the scorecard weights of `docs/metodologia.md` §8 (40/30/20/10).
- `src/metrics/engagement.py` and `retention.py` are future work, outside the tool and the methodology.
- Sample platform: 35 of 44 met, scorecard 82.5% (Bom); example report in `docs/exemplo/`.

## Open PRs (stack, all with base `main`; merge in this order)

- #50 Claude Code workflow: `.claude/MEMORY.md`, stacked PRs in AGENTS.md, worktree swarm and compaction in CLAUDE.md.

## Owner decisions

1. The ids of cd1–cd8 and g11–g15 keep their English slugs (`g11_level_progression`); AGENTS.md asks for Portuguese slugs but forbids renaming an id.
2. The severity criterion formula of the scorecard (not spelled out in §8): see `src/metrics/scorecard.py`.

## Next steps (no owner decision needed)

1. Design checks still off: too-many-arguments/positional and too-many-locals (`avaliar()` has 7 public parameters, `cli.main`, and the future-work metrics modules), too-many-instance-attributes (dataclasses that mirror the JSON) and too-few-public-methods (one-method reporters). Fixing them changes a public signature or touches future-work code, so they stay off unless the owner wants that.
2. `exemplo_plataforma/` has no timer, custom ARIA role or unlabeled field, so B2 and D2 pass there trivially; a second sample page could exercise them (own PR, not with a check).
