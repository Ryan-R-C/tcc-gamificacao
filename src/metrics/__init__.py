"""Metrics package: the scorecard of docs/metodologia.md section 8.

EngagementMetrics and RetentionMetrics (usage-log metrics) are kept as future
work, outside the tool: nothing in the CLI or the reports uses them.
"""

from .engagement import EngagementMetrics
from .retention import RetentionMetrics
from .scorecard import Scorecard, calcular_scorecard, classificar

__all__ = [
    "EngagementMetrics",
    "RetentionMetrics",
    "Scorecard",
    "calcular_scorecard",
    "classificar",
]
