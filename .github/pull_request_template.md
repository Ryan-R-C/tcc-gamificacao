## What changes

<!-- One or two sentences. Which step of "Next steps" in docs/STATUS.md, Trama card or issue does this resolve? -->

## How to test

```bash
pytest tests/ -v
python -m src.cli avaliar --plataforma exemplo_plataforma --categorias usabilidade acessibilidade gamificacao educacional --formato json --output /tmp/relatorio.json
```

<!-- Replace or extend with the command that shows the change. -->

## Checklist

- [ ] Base `main`, with the merge order of the stack in the description ("Stack: #A → #B. This is 1 of 2.").
- [ ] New test for the behaviour, failing without the change.
- [ ] `pytest tests/ -v` green.
- [ ] `pylint src/ --disable=import-error` clean and `black --check` clean on the touched files (black 26.5.1; the whole `src/ tests/` once the CI from #4 is on `main`).
- [ ] A new or changed heuristic is already in `docs/heuristicas.md` and `src/config/heuristics.yaml`, with the same ID prefix.
- [ ] Code, comments, commits and this PR in English; user-facing CLI and report text in Portuguese.
- [ ] No new dependency without a real import in `src/`.
- [ ] `exemplo_plataforma/` unchanged in the same commit as the check it validates.
- [ ] Formatting, if any, in its own `style:` commit.
- [ ] `docs/STATUS.md` and the README updated if the state or a command changed.
