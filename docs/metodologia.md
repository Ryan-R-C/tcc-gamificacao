# Metodologia de Avaliação Heurística Automatizada

**TCC:** Avaliação Heurística e Revisão Sistemática de Estratégias de Gamificação em Plataformas de Ensino de Computação  
**Versão:** 1.0  
**Data:** Dezembro 2026

---

## 1. Visão Geral

A avaliação heurística automatizada consiste em desenvolver uma ferramenta em Python que varre arquivos de uma plataforma gamificada e verifica o cumprimento de heurísticas previamente selecionadas (Nielsen, WCAG 2.1, gamificação específicas, educacionais).

---

## 2. Componentes da Ferramenta

### 2.1 Coletor de Dados (Scraper)

Extrai elementos relevantes dos arquivos da plataforma (HTML, CSS, JavaScript, JSON de configuração).

**Responsabilidades:**
- Ler arquivos HTML da plataforma
- Extrair elementos DOM relevantes
- Coletar metadados de arquivos de configuração
- Detectar estrutura de navegação

### 2.2 Analisadores de Heurísticas

Quatro módulos de análise:

1. **Usabilidade (Nielsen)** - Verificação dos 10 princípios
2. **Acessibilidade (WCAG 2.1)** - Verificação dos 4 princípios
3. **Gamificação** - Verificação de mecânicas específicas (feedback, progressão, narrativa)
4. **Conteúdo** - Análise de texto e feedback educacional

### 2.3 Gerador de Relatórios

Saída em formato:
- HTML (relatório visual com cores por severidade)
- JSON (dados brutos para integração)
- CSV (para planilhas, `--formato csv`)
- Markdown (para documentação)

---

## 3. Arquitetura de Código

```
src/
├── __init__.py
├── cli.py                  # Interface de linha de comando
├── config/
│   ├── heuristics.yaml     # Regras e thresholds
│   └── search_strings.json # Strings de busca PRISMA
├── analyzers/
│   ├── __init__.py
│   ├── accessibility.py    # WCAG checks
│   ├── usability.py        # Nielsen heuristics
│   ├── gamification.py     # Gamification rules
│   └── content.py          # Content analysis
├── reporters/
│   ├── __init__.py
│   ├── html_report.py      # HTML report generator
│   └── recommendations.py  # Recommendation engine
├── utils/
│   ├── __init__.py
│   ├── scraper.py          # File/DOM scraping utilities
│   └── validators.py       # Data validation helpers
└── models/
    ├── __init__.py
    ├── heuristic.py        # Heuristic data model
    └── result.py           # Evaluation result model
```

---

## 4. Configuração de Heurísticas (heuristics.yaml)

```yaml
heuristicas:
  usabilidade:
    h1_visibilidade_estado:
      descricao: "Feedback sobre progresso do usuário"
      severidade: "alta"
      seletor: "[data-progress], .progress-bar, .level-indicator"
      obrigatorio: true
    h2_correspondencia_mundo_real:
      descricao: "Terminologia alinhada ao contexto"
      severidade: "media"
      palavras_chave: ["nivel", "pontos", "badge", "ranking"]
      obrigatorio: true

  acessibilidade:
    a1_alternativas_texto:
      descricao: "Imagens com atributo alt"
      severidade: "alta"
      wcag_criterio: "1.1.1"
      seletor: "img:not([alt])"
      obrigatorio: true
    b1_navegacao_teclado:
      descricao: "Elementos interativos focáveis por teclado"
      severidade: "alta"
      wcag_criterio: "2.1.1"
      seletor: "button, a, input, select, textarea"
      obrigatorio: true

  gamificacao:
    g1_clareza_objetivos:
      descricao: "Objetivos de jogo claros"
      severidade: "alta"
      seletor: "[data-objetivo], .objective, .goal"
      obrigatorio: true
    g2_feedback_imediato:
      descricao: "Feedback imediato após ação"
      severidade: "alta"
      seletor: ".feedback, .toast, .notification, [data-feedback]"
      obrigatorio: true
    g3_progressao_visivel:
      descricao: "Elementos de progressão visíveis"
      severidade: "alta"
      seletor: ".progress-bar, .level, .badge, .xp"
      obrigatorio: true
```

---

## 5. Modelo de Dados

### Heuristic (modelo)

```python
@dataclass
class Heuristic:
    id: str
    nome: str
    categoria: str  # usabilidade, acessibilidade, gamificacao, educacional
    descricao: str
    severidade: str  # baixa, media, alta, critico
    seletor_css: Optional[str]
    obrigatorio: bool
    peso: float
```

### EvaluationResult (modelo)

```python
@dataclass
class EvaluationResult:
    heuristica_id: str
    cumprida: bool
    score: float  # 0.0 a 1.0
    evidencias: List[str]
    recomendacoes: List[str]
    severidade: str
```

---

## 6. Fluxo de Execução

```
1. Carregar configuração (heuristics.yaml)
2. Escanear plataforma (arquivos HTML/JS/CSS)
3. Para cada heurística:
   a. Aplicar regras de validação
   b. Coletar evidências
   c. Calcular score (0-100%)
4. Agrupar resultados por categoria
5. Gerar relatório (HTML/JSON/CSV)
6. Gerar recomendações
```

---

## 7. Exemplo de Uso (CLI)

```bash
# Avaliar plataforma local
python -m src.cli avaliar \
    --plataforma ./platform \
    --config src/config/heuristics.yaml \
    --output relatorio.html \
    --formato html

# Avaliar com regras específicas
python -m src.cli avaliar \
    --plataforma ./platform \
    --categorias usabilidade gamificacao \
    --severidade-minima alta \
    --output relatorio.json \
    --formato json

# Gerar apenas recomendações
python -m src.cli recomendar \
    --resultado relatorio.json \
    --output recomendacoes.md
```

---

## 8. Critérios de Avaliação (Scorecard)

| Critério | Peso | Fórmula |
|----------|------|---------|
| Conformidade geral | 40% | (heurísticas cumpridas / total) × 100 |
| Gravidade média | 30% | média ponderada de severidade |
| Cobertura de gamificação | 20% | (regras gamificação cumpridas / total gamificação) × 100 |
| Acessibilidade | 10% | (regras WCAG cumpridas / total WCAG) × 100 |

**Gravidade:** calculada como `100 × (1 − Σ peso das não cumpridas / Σ peso de todas)`, com peso por severidade baixa=1, media=2, alta=3, critico=4. Assim, "maior é melhor", como nos demais critérios.

**Acessibilidade:** usa os resultados da categoria `acessibilidade` (as verificações WCAG).

**Categoria não avaliada:** se a avaliação não incluir gamificação ou acessibilidade, o critério correspondente fica "não avaliado" e o seu peso é redistribuído proporcionalmente entre os demais.

Implementação: `src/metrics/scorecard.py`. O scorecard aparece nos relatórios HTML, Markdown e JSON (`scorecard`); o relatório CSV (`--formato csv`) traz uma linha por heurística.

**Classificação Final:**
- 90-100%: Excelente
- 75-89%: Bom
- 60-74%: Regular
- Abaixo de 60%: Precisa de melhorias

---

## 9. Referências

- Nielsen, J. (1994). Heuristic evaluation.
- W3C (2018). WCAG 2.1 Guidelines.
- Oliveira, T. L., & Notargiacomo, A. (2020). Heuristic usability evaluation applied to educational games.
- Sobrino-Duque, D., et al. (2022). Heureka: Evaluating gamification proposals.