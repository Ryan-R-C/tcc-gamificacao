"""Testes para o carregamento de heuristics.yaml e seu uso em avaliar()."""

import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import yaml

from src.cli import avaliar
from src.config.loader import carregar_heuristicas

RAIZ = Path(__file__).resolve().parents[2]
CONFIG_PADRAO = RAIZ / "src" / "config" / "heuristics.yaml"
PLATAFORMA_EXEMPLO = RAIZ / "exemplo_plataforma"


class TestCarregarHeuristicas(unittest.TestCase):
    """Testes para carregar_heuristicas()."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def test_carrega_yaml_padrao(self):
        heuristicas = carregar_heuristicas(CONFIG_PADRAO)
        self.assertEqual(len(heuristicas), 27)
        h1 = heuristicas["h1_visibilidade_estado"]
        self.assertEqual(h1.severidade, "alta")
        self.assertEqual(h1.peso, 1.0)
        self.assertEqual(h1.categoria, "usabilidade")

    def test_arquivo_inexistente(self):
        with self.assertRaises(FileNotFoundError) as ctx:
            carregar_heuristicas(Path(self.tempdir) / "nao_existe.yaml")
        self.assertIn("não encontrado", str(ctx.exception))

    def test_chave_heuristicas_ausente(self):
        caminho = Path(self.tempdir) / "sem_chave.yaml"
        caminho.write_text("outra_chave: {}\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            carregar_heuristicas(caminho)

    def test_chave_heuristicas_nao_dicionario(self):
        caminho = Path(self.tempdir) / "lista.yaml"
        caminho.write_text("heuristicas:\n  - a\n  - b\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            carregar_heuristicas(caminho)


class TestAvaliarComConfig(unittest.TestCase):
    """Testes de avaliar(config=...) aplicando o YAML aos resultados."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def test_config_sobrescreve_severidade(self):
        with open(CONFIG_PADRAO, "r", encoding="utf-8") as f:
            dados = yaml.safe_load(f)
        dados["heuristicas"]["usabilidade"]["h1_visibilidade_estado"][
            "severidade"
        ] = "critico"
        config = Path(self.tempdir) / "heuristics.yaml"
        config.write_text(yaml.safe_dump(dados, allow_unicode=True), encoding="utf-8")
        saida = Path(self.tempdir) / "relatorio.json"

        with redirect_stdout(StringIO()):
            avaliar(
                plataforma=str(PLATAFORMA_EXEMPLO),
                config=str(config),
                formato="json",
                output=str(saida),
            )

        with open(saida, "r", encoding="utf-8") as f:
            relatorio = json.load(f)
        h1 = [
            r
            for r in relatorio["resultados"]
            if r["heuristica_id"] == "h1_visibilidade_estado"
        ]
        self.assertEqual(len(h1), 1)
        self.assertEqual(h1[0]["severidade"], "critico")


if __name__ == "__main__":
    unittest.main()
