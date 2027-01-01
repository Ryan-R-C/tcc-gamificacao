# Working memory — tcc-gamificacao

Read at the start of every session; update and commit at the end of each stage.
Last update: 2026-12-31.

## Current stage

Stage: Claude Code workflow setup (owner's plan of 2026-12-31 for all projects):
CLAUDE.md, this memory file, compaction after each stage, subagents in worktrees.
Done in the PR "docs(claude): add the working memory, the worktree swarm and stacked PRs".

## Next step

1. Once Vagner merges the PR above: check it reached main.
2. Then the only step that needs no decision: add a sample page to
   exemplo_plataforma/ with a timer + pause control and a custom ARIA
   role with its state, so B2 and D2 are exercised (own PR; the example
   report and scorecard may change, regenerate them in a separate commit).
   Vagner was asked on 2026-12-31 whether he wants it; no answer yet.
3. Otherwise wait for the pending decisions below.

## Open PRs and merge order

- #50 docs(claude): working memory, worktree swarm and stacked PRs (1 of 1)

## Vagner's decisions (taken)

- 2026-12-30: keep cd1-cd8 and g11-g15; put A2-D2 in heuristics.yaml; trim requirements.txt.
- 2026-12-31: §5 of heuristicas.md uses the 40/30/20/10 weights of metodologia.md §8.
- 2026-12-31: engagement.py and retention.py stay as future work, outside the tool and the methodology.
- 2026-12-31: A2-D2 severities alta, alta, media, alta (checks merged in #42-#45).
- 2026-12-31: PRs are stacked with the merge order in each description; AGENTS.md updated to say so.
- 2026-12-31: every project has CLAUDE.md, .claude/MEMORY.md, compaction per stage, worktree swarm.

## Pending decisions (ask, do not choose)

1. cd1-cd8 and g11-g15 ids keep English slugs; AGENTS.md wants Portuguese slugs but forbids renaming ids.
2. The severity criterion formula of the scorecard (metodologia.md §8 does not spell it out).
3. pylint design checks still off: too-many-arguments/locals (public avaliar() with 7 parameters,
   cli.main, the future-work metrics), too-many-instance-attributes (dataclasses mirroring the JSON),
   too-few-public-methods (one-method reporters). Each needs an ok to change a signature or future-work code.
4. The sample page of "Next step" 2.

## History (merged stacks)

- #37-#40 catalogue, Portuguese text, requirements; #41-#46 weights, A2-D2; #47-#49 common helpers, octalysis.py.
