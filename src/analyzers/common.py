"""Helpers shared by the analyzers: selector evidence and binary results."""

from dataclasses import dataclass, field
from typing import List

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper


@dataclass(frozen=True)
class Heuristica:
    """What a binary selector check reports: id, name, severity and advice."""

    id: str
    nome: str
    categoria: str
    severidade: str
    seletores: List[str]
    recomendacoes: List[str] = field(default_factory=list)


def class_selector(word: str) -> str:
    """CSS selector for elements whose class or id contains the word."""
    return f'[class*="{word}"], [id*="{word}"]'


def find_selectors(
    scraper: PlatformScraper, html_files: List, seletores: List[str]
) -> List[str]:
    """Return evidence for the CSS selectors found in the HTML files."""
    evidencias = []
    for file_path in html_files:
        soup = scraper.parse_html(file_path)
        for seletor in seletores:
            if soup.select(seletor):
                evidencias.append(f"Encontrado '{seletor}' em {file_path.name}")
    return evidencias


def binary_result(heuristica: Heuristica, evidencias: List[str]) -> EvaluationResult:
    """Met when there is any evidence; otherwise list the selectors looked for."""
    cumprida = bool(evidencias)
    return EvaluationResult(
        heuristica_id=heuristica.id,
        heuristica_nome=heuristica.nome,
        categoria=heuristica.categoria,
        cumprida=cumprida,
        score=1.0 if cumprida else 0.0,
        evidencias=(
            list(evidencias)
            if cumprida
            else [f"Nenhum elemento ({', '.join(heuristica.seletores)}) encontrado"]
        ),
        recomendacoes=[] if cumprida else list(heuristica.recomendacoes),
        severidade=heuristica.severidade,
    )
