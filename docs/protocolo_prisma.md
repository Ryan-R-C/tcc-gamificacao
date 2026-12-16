# Protocolo PRISMA - Revisão Sistemática da Literatura

**Tema:** Estratégias de Gamificação em Plataformas de Ensino de Computação  
**Versão:** 1.0  
**Data:** Dezembro 2026

---

## 1. Pergunta de Pesquisa

Como as estratégias de gamificação empregadas em plataformas de ensino de computação têm sido avaliadas na literatura científica e em que medida uma plataforma gamificada se alinha a heurísticas consolidadas de usabilidade e engajamento?

---

## 2. Bases de Dados

| Base | URL | Escopo | Última Busca |
|------|-----|--------|--------------|
| Scopus | https://www.scopus.com | Artigos revisados por pares, alto impacto |  |
| ACM Digital Library | https://dl.acm.org | Computação e engenharia de software |  |
| IEEE Xplore | https://ieeexplore.ieee.org | Engenharia, tecnologia, educação |  |
| Web of Science | https://webofscience.com | Multidisciplinar, indexação ampla |  |
| Google Scholar | https://scholar.google.com | Busca ampla complementar |  |

---

## 3. Strings de Busca

### String Combinada (Scopus)
```
TITLE-ABS-KEY((gamification OR "gamified learning" OR "game-based learning" OR "serious games") 
AND ("computer science education" OR "programming education" OR "CS education" OR "coding education") 
AND ("learning outcomes" OR "engagement" OR "motivation" OR "retention"))
```

### String para ACM Digital Library
```
(gamification OR "game-based learning") AND ("computer science" OR programming OR computing) AND (education OR learning OR classroom)
```

### String para IEEE Xplore
```
(("gamification" OR "game-based learning") AND ("computer science" OR programming OR computing) AND (education OR learning))
```

### String para Web of Science
```
TS=(gamification OR "game-based learning" OR "serious games") AND TS=("computer science education" OR "programming education") AND TS=(engagement OR motivation OR "learning outcomes")
```

### String para Google Scholar
```
"gamification" "computer science" education engagement motivation
```

---

## 4. Critérios de Inclusão

- [ ] Estudos sobre gamificação aplicada ao ensino de computação
- [ ] Artigos revisados por pares (peer-reviewed)
- [ ] Estudos que apresentem métricas de avaliação ou análise de impacto
- [ ] Publicados entre 2015 e 2026 (últimos 10 anos)
- [ ] Disponível em inglês, português ou espanhol

---

## 5. Critérios de Exclusão

- [ ] Estudos não relacionados à educação em computação
- [ ] Descrições superficiais sem dados analíticos
- [ ] Publicações não científicas (blogs, white papers, teses não revisadas)
- [ ] Duplicatas entre bases de dados
- [ ] Artivos em idiomas diferentes de inglês, português ou espanhol

---

## 6. Fluxo PRISMA

```
Identificação → Triagem → Elegibilidade → Inclusão
     ↓             ↓           ↓           ↓
  Registros   Títulos/Resumos   Texto Completo   Estudos Incluídos
     ↓             ↓           ↓           ↓
  Remoção de   Exclusão por   Exclusão por   Síntese
  duplicatas   critérios      critérios      qualitativa/quantitativa
```

### Etapas:

1. **Identificação:** Busca em todas as bases de dados (N registros)
2. **Remoção de duplicatas:** Deduplicação entre bases (N registros únicos)
3. **Triagem por título e resumo:** Aplicação de critérios de inclusão/exclusão (N estudos selecionados)
4. **Leitura completa:** Avaliação detalhada dos estudos selecionados (N estudos incluídos)
5. **Síntese:** Extraída e analisada dados de todos os estudos incluídos

---

## 7. Extração de Dados

Para cada estudo incluído, extrair:

- **Metadados:** Título, autores, ano, base de dados, país
- **Objetivo:** Objetivo principal do estudo
- **Estratégia de Gamificação:** Mecânicas utilizadas (pontos, badges, níveis, etc.)
- **Metodologia:** Tipo de estudo, participantes, duração
- **Métricas:** Métricas de avaliação utilizadas
- **Resultados:** Principais achados sobre eficácia
- **Qualidade:** Avaliação de qualidade metodológica

---

## 8. Síntese dos Resultados

- **Síntese Narrativa:** Descrição qualitativa das estratégias encontradas
- **Síntese Quantitativa:** Meta-análise dos tamanhos de efeito (quando possível)
- **Mapeamento:** Distribuição de estratégias por tipo de conteúdo computacional

---

## 9. Referências do Protocolo

- PRISMA 2020 Statement: http://www.prisma-statement.org/
- Page MJ, et al. (2021). PRISMA 2020 explanation and elaboration. BMJ.
- Moher D, et al. (2009). Preferred reporting items for systematic reviews and meta-analyses: the PRISMA statement.