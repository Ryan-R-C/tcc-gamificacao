"""Retention metrics: Day 1/7/30 retention, churn, cohort analysis.

Future work, outside the tool (owner decision of 2026-12-31): these metrics need
usage logs, which the static HTML evaluation of docs/metodologia.md does not
collect. No CLI subcommand, analyzer, report or scorecard uses this module, and
it is not part of the thesis methodology.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class UserActivity:
    """A user's activity on a specific date."""

    user_id: str
    date: str  # YYYY-MM-DD


@dataclass
class RetentionResult:
    """Computed retention metrics."""

    cohort_size: int
    day1_retention_rate: float
    day7_retention_rate: float
    day30_retention_rate: float
    churn_rate: float
    avg_lifespan_days: float
    streak_retention_rate: float
    score: float  # 0-1 composite retention score


class RetentionMetrics:
    """Calculates retention metrics from user activity data."""

    def __init__(self, activities: List[UserActivity]):
        self.activities = activities

    def _user_dates(self) -> Dict[str, set]:
        """Group activity dates by user."""
        user_dates: Dict[str, set] = {}
        for activity in self.activities:
            user_dates.setdefault(activity.user_id, set()).add(activity.date)
        return user_dates

    def _first_activity_date(self, user_dates: Dict[str, set]) -> Dict[str, str]:
        """Get the first activity date for each user."""
        first_dates: Dict[str, str] = {}
        for user_id, dates in user_dates.items():
            first_dates[user_id] = min(dates)
        return first_dates

    def compute(self, cohort_date: Optional[str] = None) -> RetentionResult:
        """Compute all retention metrics.

        Args:
            cohort_date: The cohort start date (YYYY-MM-DD). If None, uses
                         the earliest activity date across all users.
        """
        user_dates = self._user_dates()

        if not user_dates:
            return RetentionResult(0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)

        first_dates = self._first_activity_date(user_dates)

        # Determine cohort date
        if cohort_date is None:
            cohort_date = min(first_dates.values())

        cohort_users = [uid for uid, fd in first_dates.items() if fd == cohort_date]
        cohort_size = len(cohort_users)

        if not cohort_size:
            return RetentionResult(0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)

        cohort_date_obj = datetime.strptime(cohort_date, "%Y-%m-%d")

        # Day 1, 7, 30 retention
        day1_date = (cohort_date_obj + timedelta(days=1)).strftime("%Y-%m-%d")
        day7_date = (cohort_date_obj + timedelta(days=7)).strftime("%Y-%m-%d")
        day30_date = (cohort_date_obj + timedelta(days=30)).strftime("%Y-%m-%d")

        day1_retained = sum(1 for uid in cohort_users if day1_date in user_dates[uid])
        day7_retained = sum(1 for uid in cohort_users if day7_date in user_dates[uid])
        day30_retained = sum(1 for uid in cohort_users if day30_date in user_dates[uid])

        day1_rate = day1_retained / cohort_size
        day7_rate = day7_retained / cohort_size
        day30_rate = day30_retained / cohort_size

        # Churn rate = users with no activity in last 30 days
        all_dates = set()
        for dates in user_dates.values():
            all_dates.update(dates)
        max_date_str = max(all_dates)
        max_date = datetime.strptime(max_date_str, "%Y-%m-%d")
        churn_cutoff = (max_date - timedelta(days=30)).strftime("%Y-%m-%d")

        churned_users = sum(
            1
            for dates in user_dates.values()
            if not any(d > churn_cutoff for d in dates)
        )
        churn_rate = churned_users / len(user_dates)

        # Average lifespan (days between first and last activity)
        lifespans = []
        for uid, dates in user_dates.items():
            if len(dates) >= 2:
                first = min(dates)
                last = max(dates)
                first_obj = datetime.strptime(first, "%Y-%m-%d")
                last_obj = datetime.strptime(last, "%Y-%m-%d")
                lifespans.append((last_obj - first_obj).days)
        avg_lifespan = sum(lifespans) / len(lifespans) if lifespans else 0.0

        # Streak retention: users with consecutive day activity
        streak_users = 0
        for uid, dates in user_dates.items():
            sorted_dates = sorted(dates)
            has_streak = False
            for i in range(len(sorted_dates) - 1):
                d1 = datetime.strptime(sorted_dates[i], "%Y-%m-%d")
                d2 = datetime.strptime(sorted_dates[i + 1], "%Y-%m-%d")
                if (d2 - d1).days == 1:
                    has_streak = True
                    break
            if has_streak:
                streak_users += 1
        streak_rate = streak_users / len(user_dates)

        # Composite retention score (0-1)
        score = self._composite_score(
            day1_rate, day7_rate, day30_rate, churn_rate, streak_rate
        )

        return RetentionResult(
            cohort_size=cohort_size,
            day1_retention_rate=day1_rate,
            day7_retention_rate=day7_rate,
            day30_retention_rate=day30_rate,
            churn_rate=churn_rate,
            avg_lifespan_days=avg_lifespan,
            streak_retention_rate=streak_rate,
            score=score,
        )

    def _composite_score(
        self, day1: float, day7: float, day30: float, churn: float, streak: float
    ) -> float:
        """Compute weighted composite retention score (0-1)."""
        # Invert churn (lower churn = higher score)
        churn_score = 1.0 - churn

        weights = {
            "day1": 0.20,
            "day7": 0.25,
            "day30": 0.25,
            "churn": 0.15,
            "streak": 0.15,
        }

        score = (
            day1 * weights["day1"]
            + day7 * weights["day7"]
            + day30 * weights["day30"]
            + churn_score * weights["churn"]
            + streak * weights["streak"]
        )

        return round(score, 4)

    def cohort_analysis(self) -> List[Dict]:
        """Perform cohort analysis grouped by first activity date."""
        user_dates = self._user_dates()
        first_dates = self._first_activity_date(user_dates)

        # Group users by cohort date
        cohorts: Dict[str, List[str]] = {}
        for uid, fd in first_dates.items():
            cohorts.setdefault(fd, []).append(uid)

        results = []
        for cohort_date, cohort_users in sorted(cohorts.items()):
            cohort_date_obj = datetime.strptime(cohort_date, "%Y-%m-%d")

            day1_date = (cohort_date_obj + timedelta(days=1)).strftime("%Y-%m-%d")
            day7_date = (cohort_date_obj + timedelta(days=7)).strftime("%Y-%m-%d")
            day30_date = (cohort_date_obj + timedelta(days=30)).strftime("%Y-%m-%d")

            day1 = sum(1 for uid in cohort_users if day1_date in user_dates[uid]) / len(
                cohort_users
            )
            day7 = sum(1 for uid in cohort_users if day7_date in user_dates[uid]) / len(
                cohort_users
            )
            day30 = sum(
                1 for uid in cohort_users if day30_date in user_dates[uid]
            ) / len(cohort_users)

            results.append(
                {
                    "cohort_date": cohort_date,
                    "cohort_size": len(cohort_users),
                    "day1_retention": round(day1, 4),
                    "day7_retention": round(day7, 4),
                    "day30_retention": round(day30, 4),
                }
            )

        return results

    def to_dict(self, cohort_date: Optional[str] = None) -> Dict:
        """Return metrics as a dictionary."""
        result = self.compute(cohort_date)
        return {
            "cohort_size": result.cohort_size,
            "day1_retention_rate": round(result.day1_retention_rate, 4),
            "day7_retention_rate": round(result.day7_retention_rate, 4),
            "day30_retention_rate": round(result.day30_retention_rate, 4),
            "churn_rate": round(result.churn_rate, 4),
            "avg_lifespan_days": round(result.avg_lifespan_days, 2),
            "streak_retention_rate": round(result.streak_retention_rate, 4),
            "retention_score": result.score,
        }
