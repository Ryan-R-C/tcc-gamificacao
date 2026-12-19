"""Testes de integração para a ferramenta de avaliação heurística."""

import unittest
import tempfile
import os
from pathlib import Path

from src.utils.scraper import PlatformScraper
from src.analyzers.usability import UsabilityAnalyzer
from src.analyzers.accessibility import AccessibilityAnalyzer
from src.analyzers.gamification import GamificationAnalyzer


class TestIntegracaoAvaliacao(unittest.TestCase):
    """Testes de integração do fluxo completo de avaliação."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()
        # Criar plataforma de teste completa
        html_content = """
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head><meta charset="UTF-8"><title>Plataforma Teste</title></head>
        <body>
            <nav>
                <a href="/">Início</a>
                <a href="/modulos">Módulos</a>
            </nav>
            <main>
                <h1>Bem-vindo</h1>
                <div class="progress-bar" data-progress="70">70% completo</div>
                <div class="level">Nível 3</div>
                <div class="badge">Badge: Iniciante</div>
                <div class="feedback toast">Parabéns! Você completou o módulo!</div>
                <button>Próximo módulo</button>
                <img src="logo.png" alt="Logo da plataforma">
                <form>
                    <input type="text" required placeholder="Nome">
                    <input type="submit" value="Enviar">
                </form>
            </main>
            <footer>© 2026 Plataforma Teste</footer>
        </body>
        </html>
        """
        with open(os.path.join(self.tempdir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_content)

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tempdir)

    def test_fluxo_completo_usabilidade(self):
        """Testa fluxo completo de usabilidade."""
        scraper = PlatformScraper(self.tempdir)
        html_files = scraper.get_all_html_files()
        self.assertEqual(len(html_files), 1)

        analyzer = UsabilityAnalyzer(scraper)
        resultados = analyzer.analyze_all(html_files)

        self.assertGreater(len(resultados), 0)
        # Verifica que pelo menos algumas heurísticas foram cumpridas
        cumpridas = [r for r in resultados if r.cumprida]
        self.assertGreater(len(cumpridas), 0)

    def test_fluxo_completo_acessibilidade(self):
        """Testa fluxo completo de acessibilidade."""
        scraper = PlatformScraper(self.tempdir)
        html_files = scraper.get_all_html_files()

        analyzer = AccessibilityAnalyzer(scraper)
        resultados = analyzer.analyze_all(html_files)

        self.assertGreater(len(resultados), 0)
        # A página tem lang="pt-BR", nav, main, footer, img com alt
        # Deve ter bom score em acessibilidade
        scores = [r.score for r in resultados]
        self.assertTrue(any(s > 0 for s in scores))

    def test_fluxo_completo_gamificacao(self):
        """Testa fluxo completo de gamificação."""
        scraper = PlatformScraper(self.tempdir)
        html_files = scraper.get_all_html_files()

        analyzer = GamificationAnalyzer(scraper)
        resultados = analyzer.analyze_all(html_files)

        self.assertGreater(len(resultados), 0)
        # A plataforma tem progress-bar, level, badge, feedback - deve cumprir várias
        cumpridas = [r for r in resultados if r.cumprida]
        self.assertGreater(len(cumpridas), 0)

    def test_todas_categorias(self):
        """Testa execução de todas as categorias juntas."""
        scraper = PlatformScraper(self.tempdir)
        html_files = scraper.get_all_html_files()

        todos_resultados = []
        for analyzer_class in [
            UsabilityAnalyzer,
            AccessibilityAnalyzer,
            GamificationAnalyzer,
        ]:
            analyzer = analyzer_class(scraper)
            todos_resultados.extend(analyzer.analyze_all(html_files))

        self.assertGreater(
            len(todos_resultados), 10
        )  # Deve ter pelo menos 10 heurísticas
        total = len(todos_resultados)
        cumpridas = sum(1 for r in todos_resultados if r.cumprida)
        score_geral = (
            (sum(r.score for r in todos_resultados) / total * 100) if total > 0 else 0
        )
        self.assertGreaterEqual(score_geral, 0)
        self.assertLessEqual(score_geral, 100)


if __name__ == "__main__":
    unittest.main()
