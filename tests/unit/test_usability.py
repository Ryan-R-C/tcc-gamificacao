"""Tests for UsabilityAnalyzer."""

from src.analyzers.usability import UsabilityAnalyzer
from src.utils.scraper import PlatformScraper


def _resultado(tmp_path, html, heuristica_id):
    (tmp_path / "index.html").write_text(html, encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    resultados = UsabilityAnalyzer(scraper).analyze_all(scraper.get_all_html_files())
    return next(r for r in resultados if r.heuristica_id == heuristica_id)


def test_h5_boolean_required_counts_as_validation(tmp_path):
    html = '<html lang="pt-BR"><body><form><input type="text" required></form></body></html>'
    assert _resultado(tmp_path, html, "h5_prevencao_erros").cumprida


def test_h5_form_without_validation_fails(tmp_path):
    html = '<html lang="pt-BR"><body><form><input type="text"></form></body></html>'
    assert not _resultado(tmp_path, html, "h5_prevencao_erros").cumprida
