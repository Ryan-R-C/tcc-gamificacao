"""Testes do scorecard ponderado e dos relatórios que o exibem."""

import csv
import json
import os
import shutil
import tempfile
import unittest

from src.cli import avaliar
from src.metrics.scorecard import calcular_scorecard, classificar
from src.models.result import EvaluationReport, EvaluationResult
from src.reporters.html_report import CSVReporter, MarkdownReporter


def resultado(hid, categoria, cumprida, severidade="media"):
    return EvaluationResult(
        heuristica_id=hid,
        heuristica_nome=f"Heurística {hid}",
        categoria=categoria,
        cumprida=cumprida,
        score=1.0 if cumprida else 0.0,
        severidade=severidade,
        evidencias=[f"evidência de {hid}"],
        recomendacoes=[] if cumprida else [f"corrigir {hid}"],
    )


class TestCalcularScorecard(unittest.TestCase):
    def test_tudo_cumprido_da_100(self):
        resultados = [
            resultado("h1", "usabilidade", True),
            resultado("a1", "acessibilidade", True),
            resultado("g1", "gamificacao", True),
        ]
        sc = calcular_scorecard(resultados)
        self.assertAlmostEqual(sc.score_final, 100.0)
        self.assertEqual(sc.classificacao, "Excelente")

    def test_pesos_da_metodologia(self):
        resultados = [
            resultado("h1", "usabilidade", True, "baixa"),  # peso sev 1
            resultado("a1", "acessibilidade", False, "alta"),  # peso sev 3
            resultado("g1", "gamificacao", True, "media"),  # peso sev 2
            resultado("g2", "gamificacao", False, "media"),  # peso sev 2
        ]
        sc = calcular_scorecard(resultados)
        self.assertAlmostEqual(sc.conformidade, 50.0)
        self.assertAlmostEqual(sc.gravidade, (1 - 5 / 8) * 100)  # 37.5
        self.assertAlmostEqual(sc.gamificacao, 50.0)
        self.assertAlmostEqual(sc.acessibilidade, 0.0)
        esperado = 0.4 * 50 + 0.3 * 37.5 + 0.2 * 50 + 0.1 * 0
        self.assertAlmostEqual(sc.score_final, esperado)

    def test_falha_grave_pesa_mais_que_falha_leve(self):
        leve = calcular_scorecard(
            [
                resultado("g1", "gamificacao", False, "baixa"),
                resultado("g2", "gamificacao", True, "alta"),
            ]
        )
        grave = calcular_scorecard(
            [
                resultado("g1", "gamificacao", True, "baixa"),
                resultado("g2", "gamificacao", False, "alta"),
            ]
        )
        self.assertGreater(leve.gravidade, grave.gravidade)
        self.assertGreater(leve.score_final, grave.score_final)

    def test_categoria_ausente_redistribui_peso(self):
        resultados = [
            resultado("h1", "usabilidade", True),
            resultado("g1", "gamificacao", False),
        ]
        sc = calcular_scorecard(resultados)
        self.assertIsNone(sc.acessibilidade)
        # 0.4*50 + 0.3*50 + 0.2*0, dividido pelos 90% de peso disponíveis
        self.assertAlmostEqual(sc.score_final, (20 + 15 + 0) / 0.9)
        self.assertIsNone(sc.to_dict()["criterios"]["acessibilidade"]["score"])

    def test_sem_resultados(self):
        sc = calcular_scorecard([])
        self.assertEqual(sc.score_final, 0.0)
        self.assertEqual(sc.classificacao, "Precisa de melhorias")

    def test_faixas_de_classificacao(self):
        self.assertEqual(classificar(90), "Excelente")
        self.assertEqual(classificar(89.9), "Bom")
        self.assertEqual(classificar(75), "Bom")
        self.assertEqual(classificar(60), "Regular")
        self.assertEqual(classificar(59.9), "Precisa de melhorias")


class TestRelatorios(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.mkdtemp()
        resultados = [
            resultado("h1", "usabilidade", True),
            resultado("g1", "gamificacao", False, "alta"),
        ]
        self.report = EvaluationReport(
            plataforma="teste",
            data_avaliacao="2026-12-23 10:00:00",
            total_heuristicas=2,
            heuristicas_cumpridas=1,
            score_geral=50.0,
            resultados=resultados,
            scorecard=calcular_scorecard(resultados).to_dict(),
        )

    def tearDown(self):
        shutil.rmtree(self.tempdir)

    def test_csv_uma_linha_por_heuristica(self):
        caminho = os.path.join(self.tempdir, "r.csv")
        CSVReporter().generate(self.report, caminho)
        with open(caminho, encoding="utf-8-sig", newline="") as f:
            linhas = list(csv.DictReader(f))
        self.assertEqual([l["heuristica_id"] for l in linhas], ["h1", "g1"])
        self.assertEqual(linhas[1]["cumprida"], "nao")
        self.assertEqual(linhas[1]["recomendacoes"], "corrigir g1")
        self.assertEqual(linhas[0]["heuristica_nome"], "Heurística h1")

    def test_markdown_mostra_scorecard(self):
        conteudo = MarkdownReporter().generate(self.report, None)
        self.assertIn("## Scorecard", conteudo)
        self.assertIn("Cobertura de gamificação", conteudo)
        self.assertIn("não avaliado", conteudo)  # acessibilidade

    def test_json_inclui_scorecard(self):
        dados = self.report.to_dict()
        self.assertIn("score_final", dados["scorecard"])
        json.dumps(dados)  # serializável


class TestCLIComScorecard(unittest.TestCase):
    def test_avaliar_exemplo_em_csv(self):
        raiz = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        plataforma = os.path.join(raiz, "exemplo_plataforma")
        with tempfile.TemporaryDirectory() as tmp:
            saida = os.path.join(tmp, "relatorio.csv")
            report = avaliar(plataforma=plataforma, output=saida, formato="csv")
            self.assertTrue(os.path.exists(saida))
            self.assertIsNotNone(report.scorecard)
            self.assertGreaterEqual(report.scorecard["score_final"], 0)
            self.assertLessEqual(report.scorecard["score_final"], 100)


if __name__ == "__main__":
    unittest.main()
