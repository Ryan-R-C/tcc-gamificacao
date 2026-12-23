"""Scorecard ponderado da avaliação heurística (metodologia, seção 8).

| Critério                  | Peso | Fórmula                                              |
|---------------------------|------|------------------------------------------------------|
| Conformidade geral        | 40%  | (heurísticas cumpridas / total) × 100                |
| Gravidade                 | 30%  | 100 × (1 − severidade das não cumpridas / severidade total) |
| Cobertura de gamificação  | 20%  | (regras de gamificação cumpridas / total) × 100      |
| Acessibilidade            | 10%  | (regras WCAG cumpridas / total WCAG) × 100           |

O critério de gravidade é a média ponderada de severidade expressa de forma
que "maior é melhor": cada heurística pesa conforme a sua severidade
(baixa=1, media=2, alta=3, critico=4), e só as não cumpridas descontam.
Uma plataforma que falha apenas em heurísticas de baixa severidade fica
com nota alta nesse critério; uma que falha nas críticas, com nota baixa.

Quando uma categoria não foi avaliada (por exemplo, a CLI rodou sem
acessibilidade), o seu critério fica como ``None`` e o peso dele é
redistribuído proporcionalmente entre os critérios restantes.
"Não avaliado" também cobre uma categoria removida por inteiro pelo filtro
``--severidade-minima`` (nenhuma heurística dela atingiu a severidade mínima).
Sem nenhum resultado, ``score_final`` é ``None`` e a classificação, "Sem dados".
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from src.models.result import EvaluationResult

PESOS_CRITERIOS: Dict[str, float] = {
    "conformidade": 0.40,
    "gravidade": 0.30,
    "gamificacao": 0.20,
    "acessibilidade": 0.10,
}

PESO_SEVERIDADE: Dict[str, int] = {"baixa": 1, "media": 2, "alta": 3, "critico": 4}


def classificar(score: Optional[float]) -> str:
    """Classificação final da metodologia para um score de 0 a 100 (ou None)."""
    if score is None:
        return "Sem dados"
    if score >= 90:
        return "Excelente"
    if score >= 75:
        return "Bom"
    if score >= 60:
        return "Regular"
    return "Precisa de melhorias"


@dataclass
class Scorecard:
    """Resultado do scorecard: nota de cada critério e nota final (0-100)."""

    conformidade: Optional[float]
    gravidade: Optional[float]
    gamificacao: Optional[float]
    acessibilidade: Optional[float]
    score_final: Optional[float]  # None quando não há nenhum resultado

    @property
    def classificacao(self) -> str:
        return classificar(self.score_final)

    def criterios(self) -> Dict[str, Optional[float]]:
        return {nome: getattr(self, nome) for nome in PESOS_CRITERIOS}

    def to_dict(self) -> dict:
        return {
            "criterios": {
                nome: {
                    "peso": PESOS_CRITERIOS[nome],
                    "score": None if valor is None else round(valor, 2),
                }
                for nome, valor in self.criterios().items()
            },
            "score_final": None if self.score_final is None else round(self.score_final, 2),
            "classificacao": self.classificacao,
        }


def _percentual_cumpridas(resultados: List[EvaluationResult]) -> Optional[float]:
    if not resultados:
        return None
    return sum(1 for r in resultados if r.cumprida) / len(resultados) * 100


def _gravidade(resultados: List[EvaluationResult]) -> Optional[float]:
    if not resultados:
        return None
    pesos = [PESO_SEVERIDADE.get(r.severidade.lower(), 2) for r in resultados]
    perdido = sum(p for p, r in zip(pesos, resultados) if not r.cumprida)
    return (1 - perdido / sum(pesos)) * 100


def calcular_scorecard(resultados: List[EvaluationResult]) -> Scorecard:
    """Calcula o scorecard ponderado a partir dos resultados da avaliação."""
    notas: Dict[str, Optional[float]] = {
        "conformidade": _percentual_cumpridas(resultados),
        "gravidade": _gravidade(resultados),
        "gamificacao": _percentual_cumpridas(
            [r for r in resultados if r.categoria == "gamificacao"]
        ),
        "acessibilidade": _percentual_cumpridas(
            [r for r in resultados if r.categoria == "acessibilidade"]
        ),
    }

    peso_disponivel = sum(PESOS_CRITERIOS[n] for n, v in notas.items() if v is not None)
    if peso_disponivel == 0:
        score_final = None
    else:
        score_final = (
            sum(PESOS_CRITERIOS[n] * v for n, v in notas.items() if v is not None)
            / peso_disponivel
        )

    return Scorecard(score_final=score_final, **notas)
