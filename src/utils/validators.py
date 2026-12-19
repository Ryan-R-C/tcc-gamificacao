"""Validadores de dados para a ferramenta de avaliação heurística."""

import re
from typing import List, Optional


def validate_css_selector(selector: str) -> bool:
    """Valida se um seletor CSS é sintaticamente válido."""
    if not selector or not selector.strip():
        return False
    # Validação simples - não permite caracteres perigosos
    dangerous = ["<", ">", ";", "{", "}", "|", "&"]
    return not any(c in selector for c in dangerous)


def validate_severity(severity: str) -> bool:
    """Valida se o nível de severidade é válido."""
    valid = {"baixa", "media", "alta", "critico"}
    return severity.lower() in valid


def validate_category(category: str) -> bool:
    """Valida se a categoria da heurística é válida."""
    valid = {"usabilidade", "acessibilidade", "gamificacao", "educacional"}
    return category.lower() in valid


def validate_score(score: float) -> bool:
    """Valida se o score está entre 0 e 1."""
    return 0.0 <= score <= 1.0


def extract_keywords(text: str, keywords: List[str]) -> List[str]:
    """Extrai palavras-chave encontradas em um texto."""
    text_lower = text.lower()
    found = [kw for kw in keywords if kw.lower() in text_lower]
    return found


def clean_text(text: str) -> str:
    """Limpa texto removendo espaços extras e caracteres especiais."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def has_immediate_feedback_indicators(text: str) -> bool:
    """Verifica se o texto contém indicadores de feedback imediato."""
    indicators = [
        "sucesso",
        "erro",
        "aviso",
        "parabéns",
        "correto",
        "incorreto",
        "pontos",
        "badge",
        "nível",
        "conquistado",
        "feedback",
        "success",
        "error",
        "warning",
        "congratulations",
        "correct",
        "incorrect",
        "points",
        "badge",
        "level",
        "achieved",
    ]
    return any(ind in text.lower() for ind in indicators)
