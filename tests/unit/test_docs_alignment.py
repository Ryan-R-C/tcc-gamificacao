"""The thesis documents agree with the tool, and the tool stays within them."""

import ast
import re
import unittest
from pathlib import Path

from src.metrics.scorecard import PESOS_CRITERIOS

RAIZ = Path(__file__).resolve().parents[2]


def _pesos_da_secao(arquivo, titulo):
    texto = (RAIZ / "docs" / arquivo).read_text(encoding="utf-8")
    secao = texto.split(titulo, 1)[1].split("\n## ", 1)[0]
    return sorted(int(p) for p in re.findall(r"\|\s*(\d+)%\s*\|", secao))


class TestWeights(unittest.TestCase):
    def test_heuristicas_section_5_uses_the_scorecard_weights(self):
        esperado = sorted(round(p * 100) for p in PESOS_CRITERIOS.values())
        self.assertEqual(
            _pesos_da_secao("metodologia.md", "## 8. Critérios de Avaliação"), esperado
        )
        self.assertEqual(
            _pesos_da_secao("heuristicas.md", "## 5. Matriz de Heurísticas"), esperado
        )


class TestUsageMetricsStayOutsideTheTool(unittest.TestCase):
    """engagement.py and retention.py are future work: no part of the tool uses them."""

    def test_no_module_of_the_tool_imports_them(self):
        fora = {
            "src/metrics/engagement.py",
            "src/metrics/retention.py",
            "src/metrics/__init__.py",
        }
        for arquivo in (RAIZ / "src").rglob("*.py"):
            relativo = arquivo.relative_to(RAIZ).as_posix()
            if relativo in fora:
                continue
            for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
                if isinstance(no, ast.ImportFrom):
                    nomes = [no.module or ""] + [a.name for a in no.names]
                elif isinstance(no, ast.Import):
                    nomes = [a.name for a in no.names]
                else:
                    continue
                for nome in nomes:
                    self.assertNotRegex(
                        nome,
                        r"(engagement|retention|EngagementMetrics|RetentionMetrics)",
                        relativo,
                    )

    def test_they_are_marked_as_future_work(self):
        for nome in ("engagement.py", "retention.py"):
            docstring = ast.get_docstring(
                ast.parse((RAIZ / "src" / "metrics" / nome).read_text(encoding="utf-8"))
            )
            self.assertIn("Future work", docstring, nome)


if __name__ == "__main__":
    unittest.main()
