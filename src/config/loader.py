"""Carregamento das heurísticas a partir do arquivo heuristics.yaml."""

from dataclasses import fields
from pathlib import Path
from typing import Dict, Union

import yaml

from src.models.heuristic import Heuristic

_CAMPOS_HEURISTICA = {f.name for f in fields(Heuristic)}


def carregar_heuristicas(path: Union[str, Path]) -> Dict[str, Heuristic]:
    """Carrega as heurísticas de um arquivo YAML.

    O arquivo deve ter o formato
    ``heuristicas: {<categoria>: {<chave>: {id, nome, ...}}}``.
    Campos que não existem no modelo ``Heuristic`` (ex.: ``palavras_chave``)
    são ignorados.

    Args:
        path: Caminho para o arquivo heuristics.yaml.

    Returns:
        Dicionário ``{id: Heuristic}``.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        ValueError: Se a chave ``heuristicas`` estiver ausente ou não for um
            dicionário.
    """
    caminho = Path(path)
    if not caminho.is_file():
        raise FileNotFoundError(
            f"Arquivo de configuração de heurísticas não encontrado: {caminho}"
        )

    with open(caminho, "r", encoding="utf-8") as f:
        dados = yaml.safe_load(f)

    secao = dados.get("heuristicas") if isinstance(dados, dict) else None
    if not isinstance(secao, dict):
        raise ValueError(
            f"Configuração inválida em {caminho}: a chave 'heuristicas' "
            "deve existir e ser um dicionário de categorias."
        )

    heuristicas: Dict[str, Heuristic] = {}
    for categoria, itens in secao.items():
        if not isinstance(itens, dict):
            raise ValueError(
                f"Configuração inválida em {caminho}: a categoria "
                f"'{categoria}' deve ser um dicionário de heurísticas."
            )
        for chave, valores in itens.items():
            dados_h = {
                k: v for k, v in (valores or {}).items() if k in _CAMPOS_HEURISTICA
            }
            dados_h.setdefault("id", chave)
            dados_h.setdefault("categoria", categoria)
            heuristica = Heuristic(**dados_h)
            heuristicas[heuristica.id] = heuristica
    return heuristicas
