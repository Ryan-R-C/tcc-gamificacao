"""Carregamento das heurísticas a partir do arquivo heuristics.yaml."""

import unicodedata
from dataclasses import fields
from pathlib import Path
from typing import Dict, Union

import yaml

from src.models.heuristic import Heuristic

_CAMPOS_HEURISTICA = {f.name for f in fields(Heuristic)}
SEVERIDADES_VALIDAS = ("baixa", "media", "alta", "critico")


def _normalizar_severidade(valor) -> str:
    """Remove espaços, acentos e caixa: " Crítico " vira "critico"."""
    decomposto = unicodedata.normalize("NFKD", str(valor).strip())
    return "".join(c for c in decomposto if not unicodedata.combining(c)).lower()


def carregar_heuristicas(path: Union[str, Path]) -> Dict[str, Heuristic]:
    """Carrega as heurísticas de um arquivo YAML.

    O arquivo deve ter o formato
    ``heuristicas: {<categoria>: {<chave>: {id, nome, ...}}}``.
    Campos que não existem no modelo ``Heuristic`` (ex.: ``palavras_chave``)
    são ignorados. A ``severidade`` é normalizada (sem espaços, acentos e
    caixa), então "Crítico" vira "critico".

    Args:
        path: Caminho para o arquivo heuristics.yaml.

    Returns:
        Dicionário ``{id: Heuristic}``.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        ValueError: Se a chave ``heuristicas`` estiver ausente ou não for um
            dicionário, se uma heurística não for um dicionário, faltar campo
            obrigatório, tiver severidade inválida ou id duplicado.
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
            if not isinstance(valores, dict):
                raise ValueError(
                    f"Configuração inválida em {caminho}: a heurística "
                    f"'{chave}' deve ser um dicionário de campos."
                )
            dados_h = {k: v for k, v in valores.items() if k in _CAMPOS_HEURISTICA}
            dados_h.setdefault("id", chave)
            dados_h.setdefault("categoria", categoria)
            if "severidade" in dados_h:
                dados_h["severidade"] = _normalizar_severidade(dados_h["severidade"])
                if dados_h["severidade"] not in SEVERIDADES_VALIDAS:
                    raise ValueError(
                        f"Configuração inválida em {caminho}: a heurística "
                        f"'{chave}' tem severidade '{valores['severidade']}'; "
                        f"use uma de {', '.join(SEVERIDADES_VALIDAS)}."
                    )
            try:
                heuristica = Heuristic(**dados_h)
            except TypeError as exc:
                raise ValueError(
                    f"Configuração inválida em {caminho}: a heurística "
                    f"'{chave}' não tem todos os campos obrigatórios ({exc})."
                ) from exc
            if heuristica.id in heuristicas:
                raise ValueError(
                    f"Configuração inválida em {caminho}: id '{heuristica.id}' "
                    f"duplicado (heurística '{chave}' da categoria '{categoria}')."
                )
            heuristicas[heuristica.id] = heuristica
    return heuristicas
