# AGENTS.md — tcc-gamificacao

Rules for every coding agent (Claude Code, Codex, Cursor and others) and for human contributors. This file is the single source of the rules; `CLAUDE.md` imports it and adds the Claude Code workflow (memory in `.claude/MEMORY.md`, compaction, subagents in worktrees).

Goal: undergraduate thesis (TCC) for UNINTER. A PRISMA systematic literature review plus a command-line tool that statically evaluates the HTML of gamified learning platforms against Nielsen (H1–H10), WCAG 2.1 (A1–D2), gamification (G1–G15, CD1–CD8) and UDL (E1–E3) heuristics.

## Map

- `docs/heuristicas.md`, `docs/metodologia.md`, `docs/protocolo_prisma.md`, `docs/templates_extracao.md`: the thesis plan and the source of truth for scope. Written in Portuguese.
- `docs/STATUS.md`: today's state and next steps, at most 30 lines. Read it before any task.
- `.claude/MEMORY.md`: the working plan (current stage, next step, open PRs and merge order, owner decisions). Read it at the start of a session; update and commit it at the end of each stage.
- `src/cli.py`: subcommands `avaliar` and `recomendar`. Run as `python -m src.cli` or `tcc-avaliar` (entry point in `setup.py`).
- `src/analyzers/`: `usability.py` (H1–H10), `accessibility.py` (A1–D2), `gamification.py` (G1–G15 and Octalysis CD1–CD8), `content.py` (E1–E3). 44 checks in total, one per entry of `heuristics.yaml`.
- `src/reporters/`: `html_report.py` (HTML, JSON, Markdown and CSV reporters), `recommendations.py` and `comparison.py`.
- `src/metrics/scorecard.py`: the weighted scorecard of `docs/metodologia.md` §8.
- `src/models/`: `heuristic.py` and `result.py` (dataclasses for results and the report).
- `src/utils/scraper.py` (reads the platform files with BeautifulSoup and `html.parser`) and `src/utils/validators.py`.
- `src/config/heuristics.yaml`: heuristic catalogue, loaded by `src/config/loader.py` when `avaliar --config` is given (severity and name).
- `src/config/search_strings.json` and `data/templates/extracao_prisma.csv`: the PRISMA review, done by hand.
- `exemplo_plataforma/`: sample platform the analyzers are tested against.
- `tests/unit/` (12 files, 226 tests) and `tests/integration/test_avaliacao.py` (4 tests): written with `unittest`, run by pytest.

## Commands

Python 3.10 or newer (the CI from PR #4 runs 3.10, 3.11 and 3.12). Run everything from the repository root.

```bash
# environment (Windows: venv\Scripts\activate)
python -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt   # requirements.txt plus pytest and the linters
pip install -e .          # optional: adds the tcc-avaliar command

# tests (the check CI and Trama run)
pytest tests/ -v

# evaluate the sample platform
python -m src.cli avaliar --plataforma exemplo_plataforma --output /tmp/relatorio.html
python -m src.cli avaliar --plataforma exemplo_plataforma \
    --categorias usabilidade acessibilidade gamificacao educacional \
    --formato json --output /tmp/relatorio.json
tcc-avaliar avaliar --plataforma exemplo_plataforma --output /tmp/relatorio.html

# recommendations from the JSON written by avaliar (--resultado and --output are its only flags)
python -m src.cli recomendar --resultado /tmp/relatorio.json --output /tmp/recomendacoes.md

# lint, format and type check, pinned to the versions of the CI that arrives with PR #4
# (installed by requirements-dev.txt)
pylint src/ --disable=import-error
black --check <files you touched>
mypy src/ --ignore-missing-imports
```

Traps:

- **Outputs.** Always pass `--output` outside the repository (`/tmp/...`). The defaults write `relatorio.html` or `recomendacoes.md` into the current folder, and those files are not ignored by git.

State of `main` on 2026-12-30: 230 tests pass; `pylint` (all checks except the design metrics turned off in `.pylintrc`), `black --check src/ tests/` and `mypy src/ --ignore-missing-imports` are clean, and the CI from PR #4 runs them on every PR (mypy blocking since #24, pylint warnings since #28, pylint conventions with #34). Format only with black 26.5.1, the version pinned in `requirements-dev.txt`.

## Rules

- **Scope lives in `docs/`.** A new or changed heuristic goes into `docs/heuristicas.md` first, then into `src/config/heuristics.yaml`, then into code. Only the owner changes the four thesis documents.
- **Heuristic IDs.** `docs/heuristicas.md` uses `H1`, `A1`, `G10`, `E3`. The yaml and the code use `<id>_<slug>` in lower case with a Portuguese slug (`h1_visibilidade_estado`, `g10_personalizacao`); the prefix must equal the ID in `docs/`. Never renumber or rename an existing ID; new gamification heuristics continue from G11.
- **Language.** English for code, identifiers, comments, docstrings, file and folder names, commits, PR text and agent docs (this file, `CLAUDE.md`, `docs/STATUS.md`, `docs/spec/`, `docs/adr/`, skills, hooks). Two exceptions stay in Portuguese: the thesis documents in `docs/` listed in the map, and the tool's user-facing text (CLI help and messages, report content), which matches the thesis. Existing Portuguese identifiers, subcommands, flags, category values and heuristic slugs (`avaliar`, `--plataforma`, `usabilidade`) are a public interface: renaming them needs the owner's approval.
- **One branch and one PR per task, stacked.** The first branch of a stack starts from an up-to-date `main`; each next one starts from the previous task's branch. Every PR has base `main` and gives the merge order in its description. The owner merges in that order; after the merges, check that every branch reached `main` and open a rescue PR if one did not.
- **Dependencies.** `requirements.txt` lists exactly the third-party packages `src/` imports (beautifulsoup4, pyyaml, openpyxl, requests); `tests/unit/test_requirements.py` checks it. Test and lint tools go in `requirements-dev.txt`.
- **Methodology.** No module outside `docs/metodologia.md` (for example, usage-log or engagement metrics) without the owner's approval.
- **Formatting** goes in its own `style:` commit, never mixed with a behaviour change. Until the CI from PR #4 is on `main`, run black only on files your task touches.
- **Sample platform.** Do not change `exemplo_plataforma/` in the same commit as the check it validates.

## Commits and pull requests

- Conventional Commits in English, imperative mood, no trailing period: `type(scope): description`. Types: `feat`, `fix`, `refactor`, `test`, `docs`, `style`, `ci`, `chore`. Example: `docs(readme): show the avaliar command that works`. Older commits on `main` are in Portuguese; do not rewrite them.
- One pull request per task, base `main`, title in the same format as the commit, body from `.github/pull_request_template.md` with the merge order of the stack. Agents never merge, and ask for a merge only when every PR of the stack has green CI and no conflict.

## Definition of done

- `pytest tests/ -v` green, with a new test for the behaviour that fails without the change.
- `pylint src/ --disable=import-error` clean.
- `black --check` clean on every file you touched (black 26.5.1); once the CI from PR #4 is on `main`, `black --check src/ tests/` clean.
- No new `mypy` errors in the files you touched.
- The README shows only commands that work.
- `docs/STATUS.md` updated when the state or the next steps changed.

## Don't

- Don't edit `docs/heuristicas.md`, `docs/metodologia.md`, `docs/protocolo_prisma.md`, `docs/templates_extracao.md` or `src/config/heuristics.yaml` unless the owner asked for it.
- Don't add `|| true`, `--exit-zero` or a new `continue-on-error` to CI.
- Don't run `black src/ tests/` on the whole tree before PR #4 lands.
- Don't push to `main`, force-push, or merge pull requests.
- Don't commit evaluation outputs, `.env` files or `.claude/settings.local.json`.

## Known gaps

- `src/metrics/engagement.py` and `retention.py` are future work, outside the tool and the methodology (owner decision of 2026-12-31): keep them, do not wire them into the CLI or the scorecard. `tests/unit/test_docs_alignment.py` checks that nothing imports them.
