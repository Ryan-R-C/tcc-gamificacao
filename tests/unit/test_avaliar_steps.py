"""The steps avaliar() is built from."""

import unittest
from unittest import mock

from src import cli
from src.models.result import EvaluationResult
from src.reporters.html_report import (
    CSVReporter,
    HTMLReporter,
    JSONReporter,
    MarkdownReporter,
)


def _r(hid, cat, cumprida, score, sev="media", recs=()):
    return EvaluationResult(
        heuristica_id=hid,
        heuristica_nome=hid,
        categoria=cat,
        cumprida=cumprida,
        score=score,
        recomendacoes=list(recs),
        severidade=sev,
    )


class TestSteps(unittest.TestCase):
    def setUp(self):
        self.resultados = [
            _r("h1", "usabilidade", True, 1.0, "baixa"),
            _r("h2", "usabilidade", False, 0.0, "alta", ["A", "B"]),
            _r("a1", "acessibilidade", False, 0.5, "critico", ["B", "C"]),
        ]

    def test_agrupar_por_categoria(self):
        grupos = cli._agrupar_por_categoria(self.resultados)
        self.assertEqual(
            grupos["usabilidade"], {"total": 2, "cumpridas": 1, "score_medio": 50.0}
        )
        self.assertEqual(
            grupos["acessibilidade"], {"total": 1, "cumpridas": 0, "score_medio": 50.0}
        )

    def test_recomendacoes_unicas_keep_first_seen_order(self):
        self.assertEqual(cli._recomendacoes_unicas(self.resultados), ["A", "B", "C"])

    def test_filtrar_severidade(self):
        ids = [
            r.heuristica_id for r in cli._filtrar_severidade(self.resultados, "ALTA")
        ]
        self.assertEqual(ids, ["h2", "a1"])

    def test_criar_reporter(self):
        for formato, cls in {
            "html": HTMLReporter,
            "json": JSONReporter,
            "markdown": MarkdownReporter,
            "csv": CSVReporter,
        }.items():
            self.assertIsInstance(cli._criar_reporter(formato), cls)
        with self.assertRaises(ValueError):
            cli._criar_reporter("pdf")

    def test_unknown_format_fails_before_the_analysis(self):
        with mock.patch.object(cli, "_executar_analisadores") as analisar:
            with self.assertRaises(ValueError):
                cli.avaliar("exemplo_plataforma", formato="pdf", output="/dev/null")
        analisar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
