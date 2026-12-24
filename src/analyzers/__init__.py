"""Analisadores de heurísticas."""

from .accessibility import AccessibilityAnalyzer
from .usability import UsabilityAnalyzer
from .gamification import GamificationAnalyzer
from .content import ContentAnalyzer
from .literature import LiteratureAnalyzer

__all__ = [
    "AccessibilityAnalyzer",
    "UsabilityAnalyzer",
    "GamificationAnalyzer",
    "ContentAnalyzer",
    "LiteratureAnalyzer",
]
