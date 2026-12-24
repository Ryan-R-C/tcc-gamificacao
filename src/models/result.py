"""Modelo de resultado de avaliação heurística."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class EvaluationResult:
    """Resultado da avaliação de uma única heurística."""

    heuristica_id: str
    heuristica_nome: str
    categoria: str
    cumprida: bool
    score: float  # 0.0 a 1.0
    evidencias: List[str] = field(default_factory=list)
    recomendacoes: List[str] = field(default_factory=list)
    severidade: str = "media"
    wcag_criterio: Optional[str] = None

    @property
    def status(self) -> str:
        """Retorna status legível da heurística."""
        return "CUMPRIDA" if self.cumprida else "NAO_CUMPRIDA"

    def to_dict(self) -> dict:
        """Converte o resultado para dicionário."""
        return {
            "heuristica_id": self.heuristica_id,
            "heuristica_nome": self.heuristica_nome,
            "categoria": self.categoria,
            "cumprida": self.cumprida,
            "score": self.score,
            "evidencias": self.evidencias,
            "recomendacoes": self.recomendacoes,
            "severidade": self.severidade,
            "wcag_criterio": self.wcag_criterio,
            "status": self.status,
        }


@dataclass
class EvaluationReport:
    """Relatório completo de avaliação da plataforma."""

    plataforma: str
    data_avaliacao: str
    total_heuristicas: int
    heuristicas_cumpridas: int
    score_geral: float  # 0.0 a 100.0
    resultados: List[EvaluationResult] = field(default_factory=list)
    por_categoria: dict = field(default_factory=dict)
    recomendacoes: List[str] = field(default_factory=list)
    scorecard: Optional[dict] = None  # Scorecard.to_dict() (metodologia, seção 8)

    @property
    def percentual_cumprimento(self) -> float:
        """Retorna percentual de heurísticas cumpridas."""
        if self.total_heuristicas == 0:
            return 0.0
        return (self.heuristicas_cumpridas / self.total_heuristicas) * 100

    @property
    def classificacao(self) -> str:
        """Retorna classificação textual baseada no score."""
        if self.score_geral >= 90:
            return "Excelente"
        elif self.score_geral >= 75:
            return "Bom"
        elif self.score_geral >= 60:
            return "Regular"
        else:
            return "Precisa de melhorias"

    def to_dict(self) -> dict:
        """Converte o relatório para dicionário."""
        return {
            "plataforma": self.plataforma,
            "data_avaliacao": self.data_avaliacao,
            "total_heuristicas": self.total_heuristicas,
            "heuristicas_cumpridas": self.heuristicas_cumpridas,
            "score_geral": self.score_geral,
            "percentual_cumprimento": self.percentual_cumprimento,
            "classificacao": self.classificacao,
            "resultados": [r.to_dict() for r in self.resultados],
            "por_categoria": self.por_categoria,
            "recomendacoes": self.recomendacoes,
            "scorecard": self.scorecard,
        }
