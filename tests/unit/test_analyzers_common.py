"""Shared analyzer helpers: selector evidence and binary results."""

from src.analyzers.common import Heuristica, binary_result, find_selectors
from src.utils.scraper import PlatformScraper

H = Heuristica(
    "h7_flexibilidade_eficiencia",
    "Flexibilidade e eficiência de uso",
    "usabilidade",
    "baixa",
    ["[accesskey]", "[data-shortcut]"],
    ["Oferecer atalhos de teclado"],
)


def test_find_selectors_lists_each_selector_and_file(tmp_path):
    (tmp_path / "a.html").write_text(
        '<button accesskey="s">S</button>', encoding="utf-8"
    )
    (tmp_path / "b.html").write_text("<p>nada</p>", encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    evidencias = find_selectors(
        scraper, sorted(scraper.get_all_html_files()), H.seletores
    )
    assert evidencias == ["Encontrado '[accesskey]' em a.html"]


def test_binary_result_met():
    r = binary_result(H, ["Encontrado '[accesskey]' em a.html"])
    assert (r.heuristica_id, r.categoria, r.severidade) == (
        H.id,
        "usabilidade",
        "baixa",
    )
    assert r.cumprida is True and r.score == 1.0
    assert r.recomendacoes == []


def test_binary_result_not_met_names_the_selectors():
    r = binary_result(H, [])
    assert r.cumprida is False and r.score == 0.0
    assert r.evidencias == ["Nenhum elemento ([accesskey], [data-shortcut]) encontrado"]
    assert r.recomendacoes == ["Oferecer atalhos de teclado"]
    r.recomendacoes.append("x")
    assert H.recomendacoes == ["Oferecer atalhos de teclado"]


def test_octalysis_checks_run_after_g1_to_g10_in_order(tmp_path):
    from src.analyzers.gamification import GamificationAnalyzer
    from src.analyzers.octalysis import OctalysisChecks

    (tmp_path / "a.html").write_text("<p>x</p>", encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    ids = [
        r.heuristica_id
        for r in GamificationAnalyzer(scraper).analyze_all(scraper.get_all_html_files())
    ]
    assert issubclass(GamificationAnalyzer, OctalysisChecks)
    assert [i.split("_")[0] for i in ids[10:18]] == [f"cd{n}" for n in range(1, 9)]
    assert len(ids) == 23
