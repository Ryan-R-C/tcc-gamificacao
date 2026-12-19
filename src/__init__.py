"""Package principal da ferramenta de avaliação heurística de gamificação."""

__version__ = "1.0.0"
__author__ = "TCC - UNINTER"

from .models.heuristic import Heuristic
from .models.result import EvaluationResult

__all__ = ["Heuristic", "EvaluationResult"]
