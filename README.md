# Avaliação Heurística e Revisão Sistemática de Estratégias de Gamificação em Plataformas de Ensino de Computação

![Visão geral do TCC: a revisão sistemática (PRISMA) e a ferramenta de avaliação heurística, que analisa os arquivos da plataforma e gera um relatório HTML com score, heurísticas cumpridas e classificação](docs/assets/cover.png)

Trabalho de Conclusão de Curso (TCC) - UNINTER / Escola Superior Politécnica

---

## Estrutura do Projeto

```
tcc-gamificacao/
├── .github/                 # Templates e workflows do GitHub
│   └── workflows/
│       └── ci.yml           # Integração contínua
├── docs/                    # Documentações do TCC
│   ├── protocolo_prisma.md
│   ├── templates_extracao.md
│   ├── heuristicas.md
│   └── metodologia.md
├── src/                     # Código fonte da ferramenta
│   ├── __init__.py
│   ├── config/
│   │   ├── heuristics.yaml
│   │   └── search_strings.json
│   ├── analyzers/
│   │   ├── accessibility.py   # WCAG 2.1 checks
│   │   ├── usability.py       # Nielsen heuristics
│   │   ├── gamification.py    # Gamification-specific rules
│   │   └── content.py         # Content analysis
│   ├── reporters/
│   │   ├── html_report.py
│   │   └── recommendations.py
│   └── utils/
│       └── scraper.py         # Web scraping utilities
├── data/                    # Dados (excluído do git por padrão)
│   ├── raw/
│   ├── processed/
│   └── templates/
│       └── extracao_prisma.csv
├── tests/                   # Testes unitários e de integração
│   ├── unit/
│   └── integration/
├── .gitignore
├── requirements.txt         # dependências da ferramenta
├── requirements-dev.txt     # testes e lint (inclui requirements.txt)
├── setup.py
└── README.md
```

---

## Como Iniciar

### 1. Configurar Ambiente

```bash
# Clonar o repositório
git clone https://github.com/seu-usuario/tcc-gamificacao.git
cd tcc-gamificacao

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt       # ou requirements-dev.txt, para testes e lint
```

### 2. Executar a Ferramenta de Avaliação

![Como a ferramenta avalia uma plataforma (imagem em inglês): os arquivos HTML, CSS e JS passam por quatro analisadores (usabilidade pelas heurísticas de Nielsen, 10; acessibilidade pela WCAG 2.1, 4; gamificação, 10; educacional pelo DUA, 3), o scorecard pondera conformidade geral (40%), gravidade das que falham (30%), gamificação (20%) e acessibilidade (10%), classifica de Excelente a Precisa de melhorias e gera o relatório em html, json, markdown ou csv](docs/assets/evaluation-tool.png)

```bash
python -m src.cli avaliar \
    --plataforma ./caminho/para/plataforma \
    --config src/config/heuristics.yaml \
    --formato html \
    --output ./relatorio_avaliacao.html
```

`--formato` aceita `html`, `json`, `markdown` ou `csv`. Com `--config`, a severidade e o nome de cada heurística vêm do YAML; IDs ausentes do arquivo são listados em um aviso e mantêm a severidade padrão do analisador.

### Exemplo de relatório

`docs/exemplo/relatorio_exemplo.html` é o relatório gerado para a plataforma de exemplo (`exemplo_plataforma/`), e `docs/exemplo/relatorio_exemplo.png` é um print dele:

![Relatório de exemplo gerado para exemplo_plataforma: score geral, heurísticas cumpridas e classificação no topo, e a tabela de heurísticas com categoria, severidade, score, status, evidências e recomendações](docs/exemplo/relatorio_exemplo.png)

Para gerar de novo: `python -m src.cli avaliar --plataforma exemplo_plataforma --output docs/exemplo/relatorio_exemplo.html`

### 3. Revisão Sistemática (PRISMA)

![Protocolo da revisão sistemática, PRISMA 2020 (imagem em inglês): busca em Scopus, ACM Digital Library, IEEE Xplore, Web of Science e Google Scholar, depois identificação, remoção de duplicatas, triagem por título e resumo, leitura do texto completo e inclusão, com os critérios de inclusão e exclusão do protocolo](docs/assets/prisma.png)

Execute a busca nas bases de dados utilizando as strings definidas em `src/config/search_strings.json` e registre os resultados no template `data/templates/extracao_prisma.csv`.

---

## Documentações Incluídas

| Documento | Local | Descrição |
|-----------|-------|-----------|
| Protocolo PRISMA | `docs/protocolo_prisma.md` | Diretrizes da revisão sistemática |
| Templates de Extração | `docs/templates_extracao.md` | Modelos para coleta de dados |
| Heurísticas | `docs/heuristicas.md` | Conjunto adaptado de heurísticas |
| Metodologia | `docs/metodologia.md` | Metodo completo de avaliação |

---

## Contribuição

1. Crie uma branch para cada tarefa (`git checkout -b feature/sua-feature`)
2. Faça commit das mudanças (`git commit -m 'feat: sua mudança'`)
3. Abra um Pull Request
4. Aguarde revisão e aprovação

---

## Licença

Este projeto é parte de um Trabalho de Conclusão de Curso (TCC) da UNINTER.