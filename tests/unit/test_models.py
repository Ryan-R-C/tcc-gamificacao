"""Testes unitários para a ferramenta de avaliação heurística."""

import unittest
from pathlib import Path
import tempfile
import os

from src.models.heuristic import Heuristic
from src.models.result import EvaluationResult, EvaluationReport
from src.utils.validators import (
    validate_css_selector,
    validate_severity,
    validate_category,
    validate_score,
    extract_keywords,
    clean_text,
    has_immediate_feedback_indicators,
)
from src.utils.scraper import PlatformScraper


class TestHeuristicModel(unittest.TestCase):
    """Testes para o modelo Heuristic."""

    def test_criar_heuristica(self):
        h = Heuristic(
            id="h1",
            nome="Visibilidade do estado",
            categoria="usabilidade",
            descricao="Feedback sobre progresso",
            severidade="alta",
            peso=1.0,
        )
        self.assertEqual(h.id, "h1")
        self.assertEqual(h.categoria, "usabilidade")
        self.assertEqual(h.severidade, "alta")

    def test_heuristica_to_dict(self):
        h = Heuristic(
            id="h1",
            nome="Teste",
            categoria="usabilidade",
            descricao="Desc",
            severidade="media",
            peso=0.5,
        )
        d = h.to_dict()
        self.assertEqual(d["id"], "h1")
        self.assertEqual(d["peso"], 0.5)


class TestEvaluationResult(unittest.TestCase):
    """Testes para o modelo EvaluationResult."""

    def test_resultado_cumprida(self):
        r = EvaluationResult(
            heuristica_id="h1",
            heuristica_nome="Teste",
            categoria="usabilidade",
            cumprida=True,
            score=1.0,
            severidade="alta",
        )
        self.assertTrue(r.cumprida)
        self.assertEqual(r.status, "CUMPRIDA")

    def test_resultado_nao_cumprida(self):
        r = EvaluationResult(
            heuristica_id="h1",
            heuristica_nome="Teste",
            categoria="usabilidade",
            cumprida=False,
            score=0.0,
            severidade="alta",
        )
        self.assertFalse(r.cumprida)
        self.assertEqual(r.status, "NAO_CUMPRIDA")

    def test_resultado_to_dict(self):
        r = EvaluationResult(
            heuristica_id="h1",
            heuristica_nome="Teste",
            categoria="usabilidade",
            cumprida=True,
            score=0.8,
            evidencias=["Evidência 1"],
            recomendacoes=["Rec 1"],
            severidade="media",
        )
        d = r.to_dict()
        self.assertEqual(d["score"], 0.8)
        self.assertEqual(d["evidencias"], ["Evidência 1"])


class TestEvaluationReport(unittest.TestCase):
    """Testes para o modelo EvaluationReport."""

    def test_percentual_cumprimento(self):
        r1 = EvaluationResult("h1", "H1", "usabilidade", True, 1.0, severidade="alta")
        r2 = EvaluationResult("h2", "H2", "usabilidade", False, 0.0, severidade="media")
        report = EvaluationReport(
            plataforma="teste",
            data_avaliacao="2026-12-01",
            total_heuristicas=2,
            heuristicas_cumpridas=1,
            score_geral=50.0,
            resultados=[r1, r2],
        )
        self.assertEqual(report.percentual_cumprimento, 50.0)
        self.assertEqual(report.classificacao, "Precisa de melhorias")

    def test_classificacao_excelente(self):
        r = EvaluationResult("h1", "H1", "usabilidade", True, 1.0, severidade="alta")
        report = EvaluationReport(
            plataforma="teste",
            data_avaliacao="2026-12-01",
            total_heuristicas=1,
            heuristicas_cumpridas=1,
            score_geral=95.0,
            resultados=[r],
        )
        self.assertEqual(report.classificacao, "Excelente")


class TestValidators(unittest.TestCase):
    """Testes para os validadores."""

    def test_validate_css_selector_valido(self):
        self.assertTrue(validate_css_selector(".progress-bar"))
        self.assertTrue(validate_css_selector("[data-progress]"))
        self.assertTrue(validate_css_selector("button#submit"))

    def test_validate_css_selector_invalido(self):
        self.assertFalse(validate_css_selector(""))
        self.assertFalse(validate_css_selector("<script>"))
        self.assertFalse(validate_css_selector("div; alert(1)"))

    def test_validate_severity(self):
        self.assertTrue(validate_severity("baixa"))
        self.assertTrue(validate_severity("media"))
        self.assertTrue(validate_severity("alta"))
        self.assertTrue(validate_severity("critico"))
        self.assertFalse(validate_severity("invalida"))

    def test_validate_category(self):
        self.assertTrue(validate_category("usabilidade"))
        self.assertTrue(validate_category("acessibilidade"))
        self.assertTrue(validate_category("gamificacao"))
        self.assertTrue(validate_category("educacional"))
        self.assertFalse(validate_category("invalida"))

    def test_validate_score(self):
        self.assertTrue(validate_score(0.0))
        self.assertTrue(validate_score(0.5))
        self.assertTrue(validate_score(1.0))
        self.assertFalse(validate_score(-0.1))
        self.assertFalse(validate_score(1.1))

    def test_extract_keywords(self):
        texto = "O usuário recebe pontos e badges ao completar missões"
        keywords = ["pontos", "badges", "nível", "missão"]
        found = extract_keywords(texto, keywords)
        self.assertIn("pontos", found)
        self.assertIn("badges", found)
        self.assertNotIn("nível", found)

    def test_clean_text(self):
        texto = "  Texto com   espaços   extras  "
        self.assertEqual(clean_text(texto), "Texto com espaços extras")

    def test_has_immediate_feedback_indicators(self):
        self.assertTrue(
            has_immediate_feedback_indicators("Parabéns! Você ganhou 10 pontos")
        )
        self.assertTrue(has_immediate_feedback_indicators("Erro: senha incorreta"))
        self.assertFalse(has_immediate_feedback_indicators("Bem-vindo à plataforma"))


class TestScraper(unittest.TestCase):
    """Testes para o PlatformScraper."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()
        # Criar arquivo HTML de teste
        html_content = """
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head><title>Teste</title></head>
        <body>
            <nav>Menu</nav>
            <img src="logo.png" alt="Logo">
            <button>Clique aqui</button>
            <div class="progress-bar">50%</div>
            <div class="feedback">Parabéns!</div>
        </body>
        </html>
        """
        with open(os.path.join(self.tempdir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_content)

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tempdir)

    def test_index_files(self):
        scraper = PlatformScraper(self.tempdir)
        resumo = scraper.summary()
        self.assertEqual(resumo["html_files"], 1)
        self.assertGreater(resumo["total"], 0)

    def test_parse_html(self):
        scraper = PlatformScraper(self.tempdir)
        html_files = scraper.get_all_html_files()
        self.assertEqual(len(html_files), 1)
        soup = scraper.parse_html(html_files[0])
        self.assertIsNotNone(soup.find("nav"))
        self.assertIsNotNone(soup.find("img"))


if __name__ == "__main__":
    unittest.main()
