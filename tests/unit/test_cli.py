"""Testes da função avaliar() da CLI."""

import contextlib
import io
import os
import shutil
import tempfile
import unittest

from src.cli import avaliar

HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><title>Teste</title></head>
<body><main><h1>Bem-vindo</h1>
<div class="progress-bar" data-progress="70">70% completo</div>
<div class="badge">Badge: Iniciante</div><button>Próximo</button></main></body></html>
"""


class TestAvaliarCategorias(unittest.TestCase):
    """A ordem e a repetição em --categorias não mudam a execução."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()
        with open(os.path.join(self.tempdir, "index.html"), "w", encoding="utf-8") as f:
            f.write(HTML)
        self.output = os.path.join(self.tempdir, "relatorio.json")

    def tearDown(self):
        shutil.rmtree(self.tempdir)

    def _avaliar(self, categorias):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            report = avaliar(
                self.tempdir, output=self.output, formato="json", categorias=categorias
            )
        return report, saida.getvalue()

    def test_categoria_repetida_roda_uma_vez(self):
        unica, _ = self._avaliar(["gamificacao"])
        repetida, saida = self._avaliar(["gamificacao", "gamificacao"])
        self.assertEqual(repetida.total_heuristicas, unica.total_heuristicas)
        self.assertEqual(saida.count("Analisando heurísticas de gamificação"), 1)

    def test_ordem_fixa_independente_da_ordem_digitada(self):
        _, saida = self._avaliar(["gamificacao", "usabilidade"])
        self.assertLess(
            saida.index("usabilidade (Nielsen)"),
            saida.index("heurísticas de gamificação"),
        )
        ids_invertidos = [
            r.heuristica_id
            for r in self._avaliar(["gamificacao", "usabilidade"])[0].resultados
        ]
        ids_em_ordem = [
            r.heuristica_id
            for r in self._avaliar(["usabilidade", "gamificacao"])[0].resultados
        ]
        self.assertEqual(ids_invertidos, ids_em_ordem)

    def test_mensagens_de_status_em_portugues(self):
        _, saida = self._avaliar(
            ["usabilidade", "acessibilidade", "gamificacao", "educacional"]
        )
        self.assertNotIn("Analyzing", saida)
        self.assertEqual(saida.count("Analisando heurísticas"), 4)


if __name__ == "__main__":
    unittest.main()
