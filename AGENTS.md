# AGENTS.md — tcc-gamificacao

Rules for every coding agent (Claude Code, Codex, Cursor and others) and for human contributors. This file is the single source of the rules; `CLAUDE.md` imports it and only adds Claude Code notes.

Goal: undergraduate thesis (TCC) for UNINTER. A PRISMA systematic literature review plus a command-line tool that statically evaluates the HTML of gamified learning platforms against Nielsen (H1–H10), WCAG 2.1 (A1–D2), gamification (G1–G10) and UDL (E1–E3) heuristics.

## Map

- `docs/heuristicas.md`, `docs/metodologia.md`, `docs/protocolo_prisma.md`, `docs/templates_extracao.md`: the thesis plan and the source of truth for scope. Written in Portuguese.
- `docs/STATUS.md`: today's state and next steps, at most 30 lines. Read it before any task.
- `src/cli.py`: subcommands `avaliar` and `recomendar`. Run as `python -m src.cli` or `tcc-avaliar` (entry point in `setup.py`).
- `src/analyzers/`: `usability.py` (H1, H4, H5, H6, H8), `accessibility.py` (A1, B1, C1, D1), `gamification.py` (G1, G2, G3, G7, G10), `content.py` (E1–E3). 17 checks in total.
- `src/reporters/`: `html_report.py` (HTML, JSON and Markdown reporters) and `recommendations.py`.
- `src/models/`: `heuristic.py` and `result.py` (dataclasses for results and the report).
- `src/utils/scraper.py` (reads the platform files with BeautifulSoup and `html.parser`) and `src/utils/validators.py`.
- `src/config/heuristics.yaml`: heuristic catalogue. No code reads it yet, and `avaliar --config` is accepted but ignored.
- `src/config/search_strings.json` and `data/templates/extracao_prisma.csv`: the PRISMA review, done by hand.
- `exemplo_plataforma/`: sample platform the analyzers are tested against.
- `tests/unit/test_models.py` (17 tests) and `tests/integration/test_avaliacao.py` (4 tests): written with `unittest`, run by pytest.

## Commands

Python 3.10 or newer (the CI from PR #4 runs 3.10, 3.11 and 3.12). Run everything from the repository root.

```bash
# environment (Windows: venv\Scripts\activate)
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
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
pip install "pylint==3.3.*" "black==26.5.1" "mypy==2.3.1"
pylint src/ --errors-only --disable=import-error
black --check <files you touched>
mypy src/ --ignore-missing-imports
```

Traps:

- **`--categorias` default.** Without `--categorias`, `avaliar` skips `educacional` (UDL): the argparse default lists only `usabilidade acessibilidade gamificacao` (14 checks), while the `avaliar()` function defaults to all four (17 checks). Pass all four categories when you need the full evaluation.
- **Outputs.** Always pass `--output` outside the repository (`/tmp/...`). The defaults write `relatorio.html` or `recomendacoes.md` into the current folder, and those files are not ignored by git.
- **README.** `avaliar --heuristicas ...` from the README fails with `unrecognized arguments` (exit 2). Use the commands above.

State of `main` on 2026-12-19: 21 tests pass; `pylint --errors-only` is clean; `black --check src/ tests/` would reformat 21 files; `mypy` reports 3 errors (`src/cli.py` and `src/reporters/html_report.py`). The `black` in `requirements.txt` is unpinned: format only with black 26.5.1.

## Rules

- **Scope lives in `docs/`.** A new or changed heuristic goes into `docs/heuristicas.md` first, then into `src/config/heuristics.yaml`, then into code. Only the owner changes the four thesis documents.
- **Heuristic IDs.** `docs/heuristicas.md` uses `H1`, `A1`, `G10`, `E3`. The yaml and the code use `<id>_<slug>` in lower case with a Portuguese slug (`h1_visibilidade_estado`, `g10_personalizacao`); the prefix must equal the ID in `docs/`. Never renumber or rename an existing ID; new gamification heuristics continue from G11.
- **Language.** English for code, identifiers, comments, docstrings, file and folder names, commits, PR text and agent docs (this file, `CLAUDE.md`, `docs/STATUS.md`, `docs/spec/`, `docs/adr/`, skills, hooks). Two exceptions stay in Portuguese: the thesis documents in `docs/` listed in the map, and the tool's user-facing text (CLI help and messages, report content), which matches the thesis. Existing Portuguese identifiers, subcommands, flags, category values and heuristic slugs (`avaliar`, `--plataforma`, `usabilidade`) are a public interface: renaming them needs the owner's approval.
- **One branch per task**, created from an up-to-date `main`, merged before the next one starts. No stacked PRs: never branch from another open PR.
- **Dependencies.** Add a package to `requirements.txt` only with a real import in `src/`. Today `src/` imports only `beautifulsoup4` outside the standard library.
- **Methodology.** No module outside `docs/metodologia.md` (for example, usage-log or engagement metrics) without the owner's approval.
- **Formatting** goes in its own `style:` commit, never mixed with a behaviour change. Until the CI from PR #4 is on `main`, run black only on files your task touches.
- **Sample platform.** Do not change `exemplo_plataforma/` in the same commit as the check it validates.

## Commits and pull requests

- Conventional Commits in English, imperative mood, no trailing period: `type(scope): description`. Types: `feat`, `fix`, `refactor`, `test`, `docs`, `style`, `ci`, `chore`. Example: `docs(readme): show the avaliar command that works`. Older commits on `main` are in Portuguese; do not rewrite them.
- One pull request per task, base `main`, title in the same format as the commit, body from `.github/pull_request_template.md`. Agents never merge.

## Definition of done

- `pytest tests/ -v` green, with a new test for the behaviour that fails without the change.
- `pylint src/ --errors-only --disable=import-error` clean.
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

- The README tells users to run `avaliar --heuristicas ...` (rejected by the CLI) and shows `.github/workflows/ci.yml`, which is not on `main` yet (it comes with PR #4).
- `heuristics.yaml` is not loaded by any code and `--config` does nothing.
- `requirements.txt` installs packages `src/` never imports (selenium, playwright, pandas, numpy, matplotlib, seaborn and others).
- The argparse default of `--categorias` omits `educacional` (see Traps).
