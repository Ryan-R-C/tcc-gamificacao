# Templates de Extração de Dados (PRISMA)

## CSV Template para Extração (data/templates/extracao_prisma.csv)

```csv
id,estudo,autores,ano,base_dados,pais,objetivo,estrategia_gamificacao,mecanicas,metodologia,participantes,duracao,metricas,resultados,qualidade,notas
1,"Exemplo de Estudo","Autor A, Autor B",2022,Scopus,Brasil,"Avaliar gamificação em programação","Pontos, badges, níveis","Pontos, badges, ranking, níveis","Experimental, pré-teste pós-teste",50,8 semanas,"Engajamento, notas finais","Aumento de 23% no engajamento","Alta","Estudo controlado aleatório"
```

## Estrutura da Planilha PRISMA

| Coluna | Descrição | Exemplo |
|--------|-----------|---------|
| id | Identificador sequencial | 1 |
| estudo | Título do artigo | "Gamification in CS education" |
| autores | Lista de autores | "Smith J, Doe A" |
| ano | Ano de publicação | 2022 |
| base_dados | Base onde foi encontrado | Scopus |
| país | País dos autores | Brasil |
| objetivo | Objetivo principal do estudo | "Avaliar impacto..." |
| estrategia_gamificacao | Estratégia de gamificação utilizada | "Pontos e badges" |
| mecanicas | Mecânicas específicas | "Pontos, badges, ranking" |
| metodologia | Tipo de metodologia | "Experimental" |
| participantes | Número de participantes | 50 |
| duracao | Duração da intervenção | "8 semanas" |
| metricas | Métricas utilizadas | "Engajamento, notas" |
| resultados | Principais achados | "Aumento de 23%" |
| qualidade | Avaliação de qualidade | Alta/Média/Baixa |
| notas | Observações adicionais | "Estudo controlado" |

## Templates de Extração por Estudo

### Formato Markdown (para leitura completa)

```markdown
# Estudo #{{id}}

## Metadados
- **Título:** 
- **Autores:** 
- **Ano:** 
- **Base:** Scopus / ACM / IEEE / WoS / Google Scholar
- **País:** 

## Estratégia de Gamificação
- **Mecânicas utilizadas:** 
- **Elementos de jogo:** 
- **Narrativa:** 

## Metodologia
- **Tipo de estudo:** 
- **Participantes:** 
- **Duração:** 
- **Design experimental:** 

## Métricas e Resultados
- **Métricas de avaliação:** 
- **Principais resultados:** 
- **Tamanho do efeito:** 

## Qualidade
- **Avaliação de qualidade:** Alta / Média / Baixa
- **Pontos fortes:** 
- **Limitações:** 

## Notas Adicionais
```

### Formato JSON (para automação)

```json
{
  "id": 1,
  "titulo": "",
  "autores": [],
  "ano": 2022,
  "base_dados": "scopus",
  "pais": "",
  "objetivo": "",
  "estrategia_gamificacao": {
    "mecanicas": [],
    "elementos_jogo": [],
    "narrativa": ""
  },
  "metodologia": {
    "tipo": "",
    "participantes": 0,
    "duracao": "",
    "design_experimental": ""
  },
  "metricas": [],
  "resultados": {
    "principais": [],
    "tamanho_efeito": null
  },
  "qualidade": "alta",
  "pontos_fortes": [],
  "limitacoes": [],
  "notas": ""
}
```

---

## Exemplo de Preenchimento Completo

### Estudo de Referência

| Campo | Valor |
|-------|-------|
| Título | "The impact of gamification on student motivation in programming courses" |
| Autores | Oliveira, S.; Santos, M. |
| Ano | 2023 |
| Base | Scopus |
| País | Brasil |
| Objetivo | Avaliar o impacto da gamificação na motivação de estudantes de programação |
| Mecânicas | Pontos, badges, leaderboard, níveis |
| Participantes | 120 estudantes |
| Duração | 1 semestre |
| Métricas | Questionário de motivação, notas, taxa de conclusão |
| Resultado | Aumento de 18% na motivação, 12% nas notas |
| Qualidade | Alta |