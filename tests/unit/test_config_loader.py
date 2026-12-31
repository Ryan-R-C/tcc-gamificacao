"""Tests for loading heuristics.yaml and applying it in avaliar()."""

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
    """Tests for carregar_heuristicas()."""

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def test_carrega_yaml_padrao(self):
        heuristicas = carregar_heuristicas(CONFIG_PADRAO)
        self.assertEqual(len(heuristicas), 44)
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

    def _escrever(self, conteudo):
        caminho = Path(self.tempdir) / "h.yaml"
        caminho.write_text(conteudo, encoding="utf-8")
        return caminho

    def _entrada(self, chave="h1", severidade="alta", extra=""):
        return (
            f"    {chave}:\n"
            f"      id: {chave}\n"
            f"      nome: N\n"
            f"      descricao: D\n"
            f'      severidade: "{severidade}"\n{extra}'
        )

    def test_severidade_normalizada(self):
        caminho = self._escrever(
            "heuristicas:\n  usabilidade:\n"
            + self._entrada(severidade=" Crítico ")
            + self._entrada(chave="h2", severidade="Média")
        )
        heuristicas = carregar_heuristicas(caminho)
        self.assertEqual(heuristicas["h1"].severidade, "critico")
        self.assertEqual(heuristicas["h2"].severidade, "media")

    def test_severidade_invalida(self):
        caminho = self._escrever(
            "heuristicas:\n  usabilidade:\n" + self._entrada(severidade="grave")
        )
        with self.assertRaises(ValueError) as ctx:
            carregar_heuristicas(caminho)
        self.assertIn(str(caminho), str(ctx.exception))
        self.assertIn("h1", str(ctx.exception))

    def test_campo_obrigatorio_ausente(self):
        caminho = self._escrever(
            "heuristicas:\n  usabilidade:\n    h1:\n      nome: N\n      severidade: alta\n"
        )
        with self.assertRaises(ValueError) as ctx:
            carregar_heuristicas(caminho)
        self.assertIn(str(caminho), str(ctx.exception))
        self.assertIn("h1", str(ctx.exception))

    def test_entrada_nao_dicionario(self):
        caminho = self._escrever("heuristicas:\n  usabilidade:\n    h1: texto\n")
        with self.assertRaises(ValueError) as ctx:
            carregar_heuristicas(caminho)
        self.assertIn(str(caminho), str(ctx.exception))
        self.assertIn("h1", str(ctx.exception))

    def test_id_duplicado_entre_categorias(self):
        caminho = self._escrever(
            "heuristicas:\n  usabilidade:\n"
            + self._entrada()
            + "  gamificacao:\n"
            + self._entrada()
        )
        with self.assertRaises(ValueError) as ctx:
            carregar_heuristicas(caminho)
        self.assertIn("duplicado", str(ctx.exception))
        self.assertIn("h1", str(ctx.exception))


class TestAvaliarComConfig(unittest.TestCase):
    """Tests for avaliar(config=...) applying the YAML to the results."""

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


class TestCatalogueCoversAnalyzers(unittest.TestCase):
    """Every id the analyzers produce has an entry in heuristics.yaml."""

    def test_every_result_id_is_in_the_yaml(self):
        from pathlib import Path

        from src.cli import CATEGORY_ANALYZERS
        from src.utils.scraper import PlatformScraper

        raiz = Path(__file__).resolve().parents[2]
        catalogo = carregar_heuristicas(raiz / "src" / "config" / "heuristics.yaml")
        scraper = PlatformScraper(str(raiz / "exemplo_plataforma"))
        html = scraper.get_all_html_files()
        ids = [
            r.heuristica_id
            for cls, _ in CATEGORY_ANALYZERS.values()
            for r in cls(scraper).analyze_all(html)
        ]
        self.assertEqual([i for i in ids if i not in catalogo], [])

    def test_wcag_a2_to_d2_are_in_the_yaml(self):
        from pathlib import Path

        raiz = Path(__file__).resolve().parents[2]
        catalogo = carregar_heuristicas(raiz / "src" / "config" / "heuristics.yaml")
        prefixos = {i.split("_", 1)[0] for i in catalogo}
        self.assertTrue({"a2", "b2", "c2", "d2"} <= prefixos)
