"""Tests for the recomendar subcommand and the report round trip."""

import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from src.cli import avaliar, recomendar
from src.models.result import EvaluationReport, EvaluationResult
from src.reporters.recommendations import RecommendationEngine

EXEMPLO = str(Path(__file__).resolve().parents[2] / "exemplo_plataforma")


def _report(scorecard=None) -> EvaluationReport:
    return EvaluationReport(
        plataforma="demo",
        data_avaliacao="2026-12-24 10:00:00",
        total_heuristicas=2,
        heuristicas_cumpridas=1,
        score_geral=55.0,
        resultados=[
            EvaluationResult(
                heuristica_id="h1_visibilidade_estado",
                heuristica_nome="Visibilidade do estado",
                categoria="usabilidade",
                cumprida=False,
                score=0.1,
                evidencias=["sem barra de progresso"],
                recomendacoes=["Adicionar barra de progresso"],
                severidade="alta",
            ),
            EvaluationResult(
                heuristica_id="a1_texto_alternativo",
                heuristica_nome="Texto alternativo",
                categoria="acessibilidade",
                cumprida=True,
                score=1.0,
                wcag_criterio="1.1.1",
            ),
        ],
        por_categoria={"usabilidade": {"total": 1, "cumpridas": 0}},
        recomendacoes=["Adicionar barra de progresso"],
        scorecard=scorecard,
    )


class TestFromDict(unittest.TestCase):
    """to_dict() -> from_dict() keeps every stored field."""

    def test_report_round_trip(self):
        original = _report(scorecard={"score_final": 61.5, "classificacao": "Bom"})
        rebuilt = EvaluationReport.from_dict(json.loads(json.dumps(original.to_dict())))
        self.assertEqual(rebuilt, original)
        self.assertEqual(rebuilt.scorecard["score_final"], 61.5)

    def test_result_ignores_derived_status(self):
        data = _report().resultados[0].to_dict()
        self.assertIn("status", data)
        rebuilt = EvaluationResult.from_dict(data)
        self.assertEqual(rebuilt, _report().resultados[0])

    def test_report_missing_required_key_raises(self):
        with self.assertRaises((KeyError, TypeError, ValueError)):
            EvaluationReport.from_dict({"recomendacoes": []})


class TestGerarTextoScorecard(unittest.TestCase):
    """gerar_texto() shows the scorecard line when the report has one."""

    def test_scorecard_with_value(self):
        texto = RecommendationEngine(
            _report(scorecard={"score_final": 61.5, "classificacao": "Bom"})
        ).gerar_texto()
        self.assertIn("Scorecard: 61.5% (Bom)", texto)

    def test_scorecard_without_data(self):
        texto = RecommendationEngine(
            _report(scorecard={"score_final": None, "classificacao": "Sem dados"})
        ).gerar_texto()
        self.assertIn("Scorecard: sem dados (Sem dados)", texto)

    def test_no_scorecard_no_line(self):
        self.assertNotIn("Scorecard:", RecommendationEngine(_report()).gerar_texto())


class TestRecomendar(unittest.TestCase):
    """recomendar() builds the Markdown with RecommendationEngine."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()
        self.output = os.path.join(self.tempdir, "recomendacoes.md")

    def tearDown(self):
        shutil.rmtree(self.tempdir)

    def _run(self, func, *args, **kwargs):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(saida):
            try:
                return func(*args, **kwargs), saida.getvalue()
            except SystemExit as exc:
                exc.saida = saida.getvalue()
                raise

    def test_recomendar_from_avaliar_json(self):
        json_path = os.path.join(self.tempdir, "relatorio.json")
        report, _ = self._run(
            avaliar, plataforma=EXEMPLO, formato="json", output=json_path
        )
        texto, _ = self._run(recomendar, json_path, self.output)

        with open(self.output, encoding="utf-8") as f:
            conteudo = f.read()
        self.assertEqual(conteudo, texto)
        self.assertIn("## Detalhamento por Prioridade", conteudo)
        nao_cumpridas = [
            r for r in report.resultados if not r.cumprida and r.recomendacoes
        ]
        self.assertTrue(nao_cumpridas)
        self.assertTrue(
            any(rec in conteudo for r in nao_cumpridas for rec in r.recomendacoes)
        )
        self.assertIn("Scorecard:", conteudo)

    def test_missing_file_exits_non_zero(self):
        faltando = os.path.join(self.tempdir, "nao_existe.json")
        with self.assertRaises(SystemExit) as ctx:
            self._run(recomendar, faltando, self.output)
        self.assertNotEqual(ctx.exception.code, 0)
        self.assertIn("não encontrado", ctx.exception.saida)
        self.assertFalse(os.path.exists(self.output))

    def test_invalid_json_exits_non_zero(self):
        ruim = os.path.join(self.tempdir, "ruim.json")
        with open(ruim, "w", encoding="utf-8") as f:
            f.write("{ isto não é json")
        with self.assertRaises(SystemExit) as ctx:
            self._run(recomendar, ruim, self.output)
        self.assertNotEqual(ctx.exception.code, 0)
        self.assertIn("JSON", ctx.exception.saida)

    def test_json_not_an_avaliar_report_exits_non_zero(self):
        outro = os.path.join(self.tempdir, "outro.json")
        with open(outro, "w", encoding="utf-8") as f:
            json.dump({"recomendacoes": ["x"]}, f)
        with self.assertRaises(SystemExit) as ctx:
            self._run(recomendar, outro, self.output)
        self.assertNotEqual(ctx.exception.code, 0)
        self.assertIn("avaliar", ctx.exception.saida)

    def test_json_list_exits_non_zero(self):
        outro = os.path.join(self.tempdir, "lista.json")
        with open(outro, "w", encoding="utf-8") as f:
            json.dump([1, 2], f)
        with self.assertRaises(SystemExit) as ctx:
            self._run(recomendar, outro, self.output)
        self.assertNotEqual(ctx.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
