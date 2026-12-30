"""Weighted scorecard of the heuristic evaluation (docs/metodologia.md, section 8).

| Criterion            | Weight | Formula                                                  |
|----------------------|--------|----------------------------------------------------------|
| Overall conformance  | 40%    | (heuristics met / total) x 100                           |
| Severity             | 30%    | 100 x (1 - severity of unmet / severity of all)          |
| Gamification         | 20%    | (gamification heuristics met / total) x 100              |
| Accessibility        | 10%    | (accessibility heuristics met / total) x 100             |

The severity criterion is the severity-weighted average expressed so that
higher is better: each heuristic weighs by its severity (baixa=1, media=2,
alta=3, critico=4) and only unmet ones subtract. A platform that fails only
low-severity heuristics scores high here; one that fails critical ones, low.

When a category was not evaluated (for example, the CLI ran without
accessibility), its criterion is ``None`` and its weight is redistributed
proportionally among the remaining criteria. This also covers a category
removed entirely by ``--severidade-minima``. With no results at all,
``score_final`` is ``None`` and the classification is "Sem dados".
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
    """Final classification of the methodology for a 0-100 score (or None)."""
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
    """Scorecard result: the score of each criterion and the final score (0-100)."""

    conformidade: Optional[float]
    gravidade: Optional[float]
    gamificacao: Optional[float]
    acessibilidade: Optional[float]
    score_final: Optional[float]  # None when there are no results

    @property
    def classificacao(self) -> str:
        """Rating label of score_final."""
        return classificar(self.score_final)

    def criterios(self) -> Dict[str, Optional[float]]:
        """Score of each criterion, None when it has no data."""
        return {nome: getattr(self, nome) for nome in PESOS_CRITERIOS}

    def to_dict(self) -> dict:
        """Plain dict for the JSON report."""
        return {
            "criterios": {
                nome: {
                    "peso": PESOS_CRITERIOS[nome],
                    "score": None if valor is None else round(valor, 2),
                }
                for nome, valor in self.criterios().items()
            },
            "score_final": (
                None if self.score_final is None else round(self.score_final, 2)
            ),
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
    """Compute the weighted scorecard from the evaluation results."""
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
    if not peso_disponivel:
        score_final = None
    else:
        score_final = (
            sum(PESOS_CRITERIOS[n] * v for n, v in notas.items() if v is not None)
            / peso_disponivel
        )

    return Scorecard(score_final=score_final, **notas)
