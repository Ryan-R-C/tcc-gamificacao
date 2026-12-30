"""The report lists recommendations in a stable order, whatever the hash seed."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def _recomendacoes(seed: str, saida: Path) -> dict:
    env = dict(os.environ, PYTHONHASHSEED=seed)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "src.cli",
            "avaliar",
            "--plataforma",
            str(RAIZ / "exemplo_plataforma"),
            "--formato",
            "json",
            "--output",
            str(saida),
        ],
        cwd=RAIZ,
        env=env,
        check=True,
        capture_output=True,
    )
    return json.loads(saida.read_text(encoding="utf-8"))


class TestRecommendationsOrder(unittest.TestCase):
    def test_first_occurrence_order_without_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            for seed in ("1", "2", "3"):
                dados = _recomendacoes(seed, Path(tmp) / f"r{seed}.json")
                esperado = list(
                    dict.fromkeys(
                        rec
                        for r in dados["resultados"]
                        if not r["cumprida"]
                        for rec in r["recomendacoes"]
                    )
                )
                self.assertEqual(dados["recomendacoes"], esperado, f"seed {seed}")


if __name__ == "__main__":
    unittest.main()
