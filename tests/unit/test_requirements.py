"""requirements.txt lists exactly the third-party packages src/ imports."""

import ast
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

# Import name -> distribution name on PyPI, where they differ.
DISTRIBUICAO = {"bs4": "beautifulsoup4", "yaml": "pyyaml"}


def _imports_de_terceiros():
    nomes = set()
    for arquivo in (RAIZ / "src").rglob("*.py"):
        for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
            if isinstance(no, ast.Import):
                nomes.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom) and no.level == 0 and no.module:
                nomes.add(no.module.split(".")[0])
    stdlib = set(sys.stdlib_module_names)
    return {DISTRIBUICAO.get(n, n) for n in nomes if n not in stdlib and n != "src"}


def _pacotes(arquivo):
    linhas = (RAIZ / arquivo).read_text(encoding="utf-8").splitlines()
    return {
        re.split(r"[<>=!~\[ ]", linha.strip(), maxsplit=1)[0].lower()
        for linha in linhas
        if linha.strip() and not linha.strip().startswith(("#", "-r"))
    }


class TestRequirements(unittest.TestCase):
    def test_requirements_match_the_imports_of_src(self):
        self.assertEqual(_pacotes("requirements.txt"), _imports_de_terceiros())

    def test_dev_requirements_add_the_test_and_lint_tools(self):
        dev = (RAIZ / "requirements-dev.txt").read_text(encoding="utf-8")
        self.assertIn("-r requirements.txt", dev)
        self.assertTrue(
            {"pytest", "pytest-cov", "pylint", "black", "mypy"}
            <= _pacotes("requirements-dev.txt")
        )


if __name__ == "__main__":
    unittest.main()
