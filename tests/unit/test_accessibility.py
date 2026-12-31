"""Accessibility checks A2-D2 (WCAG 2.1), from docs/heuristicas.md section 2."""

from pathlib import Path

import pytest

from src.analyzers.accessibility import AccessibilityAnalyzer
from src.utils.scraper import PlatformScraper

EXEMPLO = Path(__file__).resolve().parents[2] / "exemplo_plataforma"


def pagina(corpo, head=""):
    return (
        f'<!DOCTYPE html><html lang="pt-BR"><head><title>t</title>{head}</head>'
        f"<body>{corpo}</body></html>"
    )


def analisar(tmp_path, *paginas):
    for i, html in enumerate(paginas):
        (tmp_path / f"p{i}.html").write_text(html, encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    resultados = AccessibilityAnalyzer(scraper).analyze_all(
        scraper.get_all_html_files()
    )
    return {r.heuristica_id: r for r in resultados}


def exemplo():
    scraper = PlatformScraper(str(EXEMPLO))
    resultados = AccessibilityAnalyzer(scraper).analyze_all(
        scraper.get_all_html_files()
    )
    return {r.heuristica_id: r for r in resultados}


# A2 - adaptable content (WCAG 1.3.1)

A2 = "a2_conteudo_adaptavel"


def test_a2_metadados():
    r = exemplo()[A2]
    assert r.heuristica_nome == "Conteúdo adaptável sem perda de informação"
    assert r.severidade == "alta"
    assert r.wcag_criterio == "1.3.1"
    assert r.categoria == "acessibilidade"


def test_a2_cumprida_com_titulos_rotulos_e_cabecalhos(tmp_path):
    r = analisar(
        tmp_path,
        pagina(
            '<h1>Módulos</h1><label for="n">Nome</label><input id="n">'
            "<label>Tema <input type='radio' name='t'></label>"
            '<input type="search" aria-label="Buscar"><input type="hidden" name="x">'
            "<table><tr><th>Aluno</th></tr><tr><td>Ana</td></tr></table>"
        ),
    )[A2]
    assert r.cumprida is True
    assert r.score == 1.0
    assert r.recomendacoes == []


@pytest.mark.parametrize(
    "corpo,trecho",
    [
        ("<p>Sem títulos</p>", "sem títulos"),
        ('<h1>T</h1><input id="n" placeholder="Nome">', "campos sem rótulo"),
        ("<h1>T</h1><select><option>a</option></select>", "campos sem rótulo"),
        ("<h1>T</h1><table><tr><td>Ana</td></tr></table>", "tabelas sem cabeçalho"),
    ],
)
def test_a2_nao_cumprida(tmp_path, corpo, trecho):
    r = analisar(tmp_path, pagina(corpo))[A2]
    assert r.cumprida is False
    assert 0.0 <= r.score < 1.0
    assert any(trecho in e for e in r.evidencias), r.evidencias
    assert r.recomendacoes


def test_a2_tabela_de_layout_nao_precisa_de_cabecalho(tmp_path):
    corpo = '<h1>T</h1><table role="presentation"><tr><td>x</td></tr></table>'
    assert analisar(tmp_path, pagina(corpo))[A2].cumprida is True


def test_a2_plataforma_de_exemplo_cumpre():
    assert exemplo()[A2].cumprida is True
