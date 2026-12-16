# Heurísticas para Avaliação de Plataformas Gamificadas

**TCC:** Avaliação Heurística e Revisão Sistemática de Estratégias de Gamificação em Plataformas de Ensino de Computação  
**Versão:** 1.0  
**Data:** Dezembro 2026

---

## 1. Heurísticas de Usabilidade (Nielsen, 1994)

| # | Heurística | Descrição | Aplicação à Gamificação |
|---|------------|-----------|------------------------|
| H1 | Visibilidade do estado do sistema | O sistema deve informar ao usuário o que está acontecendo, através de feedback apropriado dentro de um tempo razoável | Barras de progresso, notificações de conquista, contadores de pontos |
| H2 | Correspondência entre sistema e mundo real | O sistema deve falar a língua do usuário, usando palavras, frases e conceitos familiares ao usuário | Terminologia de jogos alinhada ao contexto educacional |
| H3 | Controle e liberdade do usuário | Usuários escolhem ações por engano e precisam de uma "saída de emergência" claramente marcada | Botão de cancelar, desfazer ações de jogo, sair de níveis |
| H4 | Consistência e padrões | Usuários não devem se perguntar se diferentes palavras, situações ou ações significam a mesma coisa | UI consistente entre diferentes módulos de jogo |
| H5 | Prevenção de erros | Melhores boas práticas previnem problemas antes que aconteçam | Validação de entrada, guias de tutorial, dicas contextuais |
| H6 | Reconhecimento em vez de recordação | Minimizar a carga de memória do usuário tornando objetos, ações e opções visíveis | Badges visíveis, mapas de progresso, indicadores claros |
| H7 | Flexibilidade e eficiência de uso | Aceleradores invisíveis para usuários experientes podem aumentar a interação | Atalhos de teclado, modo avançado, pular tutorial |
| H8 | Estética e design minimalista | Diálogos não devem conter informações irrelevantes ou raramente necessárias | Interface limpa focada no aprendizado |
| H9 | Ajuda para reconhecer, diagnosticar e recuperar erros | Mensagens de erro devem ser expressas em linguagem clara | Mensagens de erro educativas, sugestões de correção |
| H10 | Ajuda e documentação | É melhor que o sistema possa ser usado sem documentação, mas pode ser necessário fornecer ajuda | Tutoriais interativos, ajuda contextual |

---

## 2. Heurísticas de Acessibilidade (WCAG 2.1)

### Princípio 1: Perceptível

| Heurística | Descrição | Critério WCAG |
|------------|-----------|---------------|
| A1 | Alternativas de texto para conteúdo não textual | 1.1.1 |
| A2 | Conteúdo adaptável sem perda de informação | 1.3.1 |
| A3 | Conteúdo distinguível (contraste, cores) | 1.4.1 - 1.4.11 |
| A4 | Alternativas de mídia baseadas em tempo | 1.2.1 - 1.2.9 |

### Princípio 2: Operável

| Heurística | Descrição | Critério WCAG |
|------------|-----------|---------------|
| B1 | Funcionalidade acessível via teclado | 2.1.1 |
| B2 | Tempo suficiente para ler e usar conteúdo | 2.2.1 |
| B3 | Não causar convulsões ou reações físicas | 2.3.1 |
| B4 | Navegável (caminhos, títulos, foco) | 2.4.1 - 2.4.11 |

### Princípio 3: Compreensível

| Heurística | Descrição | Critério WCAG |
|------------|-----------|---------------|
| C1 | Texto legível e compreensível | 3.1.1 - 3.1.5 |
| C2 | Previsibilidade (aparição e operação previsíveis) | 3.2.1 - 3.2.5 |
| C3 | Ajuda do usuário a evitar e corrigir erros | 3.3.1 - 3.3.6 |
| C4 | Ajuda contextual disponível | 3.3.5 |

### Princípio 4: Robusto

| Heurística | Descrição | Critério WCAG |
|------------|-----------|---------------|
| D1 | Compatibilidade com user agents atuais e futuros | 4.1.1 - 4.1.3 |
| D2 | Compatibilidade com tecnologias assistivas | 4.1.2 |

---

## 3. Heurísticas Específicas de Gamificação

Adaptado de Deterding et al. (2011), Hamari & Koivisto (2015), Octalysis (Chou)

| # | Heurística | Descrição | Nível de Severidade |
|---|------------|-----------|---------------------|
| G1 | Clareza de Objetivos | Objetivos de jogo e de aprendizagem estão claramente definidos e comunicados | Alta |
| G2 | Feedback Imediato | O usuário recebe feedback imediato sobre suas ações no jogo | Alta |
| G3 | Progressão Visível | Elementos visíveis de progressão (níveis, badges, barras de progresso) | Alta |
| G4 | Reforço Positivo | Recompensas são entregues por comportamentos desejados de aprendizagem | Média |
| G5 | Narrativa Coerente | História ou contexto narrativo une as mecânicas de jogo de forma significativa | Média |
| G6 | Clareza de Mecânicas | Regras do jogo são transparentes e compreensíveis | Média |
| G7 | Equilíbrio de Desafio | Nível de desafio está alinhado com habilidades do usuário (Flow) | Alta |
| G8 | Autonomia do Usuário | Usuário tem controle sobre escolhas e caminho de aprendizagem | Média |
| G9 | Elementos Sociais | Possibilidade de comparação, cooperação ou competição com pares | Baixa |
| G10 | Personalização | Usuário pode personalizar avatar, tema ou preferências de jogo | Baixa |

---

## 4. Heurísticas Educacionais (UDL - Universal Design for Learning)

| # | Heurística | Descrição |
|---|------------|-----------|
| E1 | Múltiplos meios de engajamento | Oferecer várias formas de motivar e engajar estudantes |
| E2 | Múltiplos meios de representação | Apresentar informações de formas variadas (texto, áudio, visual) |
| E3 | Múltiplos meios de ação e expressão | Permitir que estudantes demonstrem aprendizagem de formas diferentes |

---

## 5. Matriz de Heurísticas por Critério de Avaliação

| Critério | Heurísticas Aplicadas | Peso |
|----------|----------------------|------|
| Usabilidade | H1-H10 | 30% |
| Acessibilidade | A1-D2 | 30% |
| Gamificação | G1-G10 | 25% |
| Pedagogia | E1-E3 | 15% |

---

## 6. Escala de Severidade

| Nível | Descrição | Impacto na UX |
|-------|-----------|---------------|
| Crítico | Impede uso da plataforma | Bloqueador |
| Alto | Dificulta significativamente o uso | Alta frustração |
| Médio | Causa inconvenientes moderados | Inconveniência |
| Baixo | Problema menor, facilmente contornável | Minimal |
| Informativo | Sugestão de melhoria sem impacto crítico | Melhoria |

---

## 7. Referências

- Nielsen, J. (1994). 10 usability heuristics for user interface design.
- W3C (2018). Web Content Accessibility Guidelines (WCAG) 2.1.
- Deterding, S., et al. (2011). From game design elements to gamefulness.
- Hamari, J., Koivisto, J. (2015). Why do people use gamification services?
- Chou, Y-K. (2015). Actionable Gamification: Beyond Points, Badges, and Leaderboards.
- CAST (2011). Universal Design for Learning Guidelines.