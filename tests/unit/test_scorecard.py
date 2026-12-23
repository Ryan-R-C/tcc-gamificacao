"""Testes do scorecard ponderado e dos relatórios que o exibem."""

import csv
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest import mock

from src import cli

from src.cli import avaliar
from src.metrics.scorecard import calcular_scorecard, classificar
from src.models.result import EvaluationReport, EvaluationResult
from src.reporters.html_report import CSVReporter, HTMLReporter, MarkdownReporter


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
        self.assertIsNone(sc.score_final)
        self.assertEqual(sc.classificacao, "Sem dados")
        self.assertIsNone(sc.to_dict()["score_final"])
        self.assertEqual(sc.to_dict()["classificacao"], "Sem dados")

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

    def test_markdown_e_html_sem_dados(self):
        vazio = EvaluationReport(
            plataforma="vazia",
            data_avaliacao="2026-12-23 10:00:00",
            total_heuristicas=0,
            heuristicas_cumpridas=0,
            score_geral=0.0,
            scorecard=calcular_scorecard([]).to_dict(),
        )
        md = MarkdownReporter().generate(vazio, None)
        self.assertIn("**Score final:** sem dados (Sem dados)", md)
        caminho = os.path.join(self.tempdir, "r.html")
        HTMLReporter().generate(vazio, caminho)
        with open(caminho, encoding="utf-8") as f:
            self.assertIn("sem dados (Sem dados)", f.read())

    def test_html_escapa_campos_dinamicos(self):
        r = resultado("<b>id</b>", "usa<b>", False, "<i>alta</i>")
        r.heuristica_nome = "<script>alert(1)</script>"
        r.evidencias = ["<img src=x onerror=alert(2)>"]
        r.recomendacoes = ["use <em> & cia"]
        report = EvaluationReport(
            plataforma="<plataforma>",
            data_avaliacao="2026-12-23 10:00:00",
            total_heuristicas=1,
            heuristicas_cumpridas=0,
            score_geral=0.0,
            resultados=[r],
            recomendacoes=["<li>injetada</li>"],
            scorecard={
                "criterios": {"<x>": {"peso": 0.4, "score": None}},
                "score_final": 10.0,
                "classificacao": "<c>",
            },
        )
        caminho = os.path.join(self.tempdir, "r.html")
        HTMLReporter().generate(report, caminho)
        with open(caminho, encoding="utf-8") as f:
            html = f.read()
        for bruto in ["<script>alert(1)", "<img src=x", "<b>id</b>", "usa<b>",
                      "<I>ALTA</I>", "<em>", "<plataforma>", "<li>injetada", "<x>", "<c>"]:
            self.assertNotIn(bruto, html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertIn("&lt;img src=x onerror=alert(2)&gt;", html)
        self.assertIn("use &lt;em&gt; &amp; cia", html)
        self.assertIn("&lt;li&gt;injetada&lt;/li&gt;", html)

    def test_csv_neutraliza_formulas(self):
        r = resultado("=1+1", "usabilidade", False)
        r.heuristica_nome = "+SOMA(A1)"
        r.severidade = "-2"
        r.evidencias = ["@cmd"]
        r.recomendacoes = ["\tx"]
        r.wcag_criterio = "\rx"
        report = EvaluationReport(
            plataforma="t", data_avaliacao="d", total_heuristicas=1,
            heuristicas_cumpridas=0, score_geral=0.0, resultados=[r],
        )
        caminho = os.path.join(self.tempdir, "r.csv")
        CSVReporter().generate(report, caminho)
        with open(caminho, encoding="utf-8-sig", newline="") as f:
            linha = next(csv.DictReader(f))
        self.assertEqual(linha["heuristica_id"], "'=1+1")
        self.assertEqual(linha["heuristica_nome"], "'+SOMA(A1)")
        self.assertEqual(linha["severidade"], "'-2")
        self.assertEqual(linha["evidencias"], "'@cmd")
        self.assertEqual(linha["recomendacoes"], "'\tx")
        self.assertEqual(linha["wcag_criterio"], "'\rx")
        self.assertEqual(linha["categoria"], "usabilidade")

    def test_json_inclui_scorecard(self):
        dados = self.report.to_dict()
        self.assertIn("score_final", dados["scorecard"])
        json.dumps(dados)  # serializável


class TestCLIComScorecard(unittest.TestCase):
    PLATAFORMA = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "exemplo_plataforma"
    )

    def test_avaliar_sem_resultados_nao_quebra(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = os.path.join(tmp, "relatorio.html")
            buf = StringIO()
            with redirect_stdout(buf):
                report = avaliar(
                    plataforma=self.PLATAFORMA, output=saida, formato="html", categorias=[]
                )
            self.assertIsNone(report.scorecard["score_final"])
            self.assertIn("Scorecard: sem dados (Sem dados)", buf.getvalue())

    def test_console_rotula_classificacao_media_simples(self):
        with tempfile.TemporaryDirectory() as tmp:
            buf = StringIO()
            with redirect_stdout(buf):
                avaliar(plataforma=self.PLATAFORMA, output=os.path.join(tmp, "r.json"),
                        formato="json")
            self.assertIn("Classificação (média simples):", buf.getvalue())
            self.assertIn("Scorecard:", buf.getvalue())

    def test_default_categorias_inclui_educacional(self):
        argv = ["tcc", "avaliar", "--plataforma", "x"]
        with mock.patch("sys.argv", argv), mock.patch.object(cli, "avaliar") as fake:
            cli.main()
        self.assertEqual(
            fake.call_args.kwargs["categorias"],
            ["usabilidade", "acessibilidade", "gamificacao", "educacional"],
        )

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
