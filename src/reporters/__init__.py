"""Geradores de relatório."""

from .html_report import CSVReporter, HTMLReporter, JSONReporter, MarkdownReporter
from .recommendations import RecommendationEngine, gerar_recomendacoes_para_relatorio

__all__ = [
    "CSVReporter",
    "HTMLReporter",
    "JSONReporter",
    "MarkdownReporter",
    "RecommendationEngine",
    "gerar_recomendacoes_para_relatorio",
]
