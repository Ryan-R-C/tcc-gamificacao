"""Modelo de resultado de avaliação heurística."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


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

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EvaluationResult":
        """Rebuild a result from the dict written by to_dict().

        Derived keys such as ``status`` are ignored.

        Raises:
            KeyError: A required key is missing.
            TypeError: ``data`` is not a dict.
        """
        if not isinstance(data, dict):
            raise TypeError("result entry must be a dict")
        return cls(
            heuristica_id=data["heuristica_id"],
            heuristica_nome=data["heuristica_nome"],
            categoria=data["categoria"],
            cumprida=bool(data["cumprida"]),
            score=float(data["score"]),
            evidencias=list(data.get("evidencias") or []),
            recomendacoes=list(data.get("recomendacoes") or []),
            severidade=data.get("severidade", "media"),
            wcag_criterio=data.get("wcag_criterio"),
        )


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

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EvaluationReport":
        """Rebuild a report from the dict written by to_dict().

        Derived keys (``percentual_cumprimento``, ``classificacao``) are
        ignored; ``scorecard`` is kept as stored.

        Raises:
            KeyError: A required key is missing.
            TypeError: ``data`` or one of its entries has the wrong type.
        """
        if not isinstance(data, dict):
            raise TypeError("report must be a dict")
        resultados = data.get("resultados") or []
        if not isinstance(resultados, list):
            raise TypeError("'resultados' must be a list")
        return cls(
            plataforma=data["plataforma"],
            data_avaliacao=data["data_avaliacao"],
            total_heuristicas=int(data["total_heuristicas"]),
            heuristicas_cumpridas=int(data["heuristicas_cumpridas"]),
            score_geral=float(data["score_geral"]),
            resultados=[EvaluationResult.from_dict(r) for r in resultados],
            por_categoria=dict(data.get("por_categoria") or {}),
            recomendacoes=list(data.get("recomendacoes") or []),
            scorecard=data.get("scorecard"),
        )
