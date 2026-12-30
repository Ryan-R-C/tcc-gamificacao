"""Modelos de dados para heurísticas e resultados de avaliação."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Heuristic:
    """Modelo de uma heurística de avaliação."""

    id: str
    nome: str
    categoria: str  # usabilidade, acessibilidade, gamificacao, educacional
    descricao: str
    severidade: str  # baixa, media, alta, critico
    seletor_css: Optional[str] = None
    obrigatorio: bool = True
    peso: float = 1.0
    wcag_criterio: Optional[str] = None

    def to_dict(self) -> dict:
        """Converte a heurística para dicionário."""
        return {
            "id": self.id,
            "nome": self.nome,
            "categoria": self.categoria,
            "descricao": self.descricao,
            "severidade": self.severidade,
            "seletor_css": self.seletor_css,
            "obrigatorio": self.obrigatorio,
            "peso": self.peso,
            "wcag_criterio": self.wcag_criterio,
        }


@dataclass
class HeuristicRule:
    """Regra de validação de uma heurística."""

    id: str
    tipo: str  # css_selector, keyword, structural, content
    valor: str
    descricao: str
    obrigatorio: bool = True

    def to_dict(self) -> dict:
        """Plain dict of the heuristic."""
        return {
            "id": self.id,
            "tipo": self.tipo,
            "valor": self.valor,
            "descricao": self.descricao,
            "obrigatorio": self.obrigatorio,
        }
