"""Analisadores de heurísticas."""

from .accessibility import AccessibilityAnalyzer
from .usability import UsabilityAnalyzer
from .gamification import GamificationAnalyzer

__all__ = ["AccessibilityAnalyzer", "UsabilityAnalyzer", "GamificationAnalyzer"]