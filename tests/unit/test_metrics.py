"""Unit tests for engagement and retention metrics."""

import unittest
from datetime import datetime

from src.metrics.engagement import EngagementMetrics, SessionEvent
from src.metrics.retention import RetentionMetrics, UserActivity


def make_event(
    user_id, day, hour, minute, event_type, page="index.html", duration=30.0
):
    return SessionEvent(
        user_id=user_id,
        timestamp=datetime(2026, 12, day, hour, minute),
        event_type=event_type,
        page=page,
        duration_seconds=duration,
    )


class TestEngagementMetrics(unittest.TestCase):
    """Tests for EngagementMetrics."""

    def setUp(self):
        self.events = [
            make_event("u1", 1, 10, 0, "page_view", "index.html", 60),
            make_event("u1", 1, 10, 5, "module_start", "modulos.html", 120),
            make_event("u1", 1, 10, 10, "module_complete", "modulos.html", 300),
            make_event("u2", 1, 11, 0, "page_view", "index.html", 45),
            make_event("u2", 2, 11, 0, "badge_earned", "perfil.html", 15),
        ]
        self.metrics = EngagementMetrics(self.events)

    def test_totals(self):
        result = self.metrics.compute()
        self.assertEqual(result.total_users, 2)
        self.assertTrue(result.total_sessions >= 2)

    def test_completion_rate_full(self):
        result = self.metrics.compute()
        self.assertEqual(result.completion_rate, 1.0)

    def test_feature_adoption(self):
        result = self.metrics.compute()
        # u1 performed module actions, u2 earned a badge
        self.assertEqual(result.feature_adoption_rate, 1.0)

    def test_return_visit_rate(self):
        result = self.metrics.compute()
        # u2 had sessions on two different days
        self.assertEqual(result.return_visit_rate, 0.5)

    def test_composite_score_in_range(self):
        result = self.metrics.compute()
        self.assertGreaterEqual(result.score, 0.0)
        self.assertLessEqual(result.score, 1.0)

    def test_empty_events(self):
        result = EngagementMetrics([]).compute()
        self.assertEqual(result.total_users, 0)
        self.assertEqual(result.score, 0.0)

    def test_to_dict_keys(self):
        d = self.metrics.to_dict()
        for key in ("total_users", "completion_rate", "engagement_score"):
            self.assertIn(key, d)


class TestRetentionMetrics(unittest.TestCase):
    """Tests for RetentionMetrics."""

    def setUp(self):
        self.activities = [
            UserActivity("u1", "2026-12-01"),
            UserActivity("u1", "2026-12-02"),
            UserActivity("u1", "2026-12-08"),
            UserActivity("u1", "2026-12-31"),
            UserActivity("u2", "2026-12-01"),
            UserActivity("u2", "2026-12-02"),
            UserActivity("u3", "2026-12-01"),
            UserActivity("u4", "2026-12-15"),
        ]
        self.metrics = RetentionMetrics(self.activities)

    def test_day1_retention(self):
        result = self.metrics.compute(cohort_date="2026-12-01")
        # u1 and u2 returned on 2026-12-02; u3 did not
        self.assertAlmostEqual(result.day1_retention_rate, 2 / 3, places=3)

    def test_day7_retention(self):
        result = self.metrics.compute(cohort_date="2026-12-01")
        # only u1 returned on 2026-12-08
        self.assertAlmostEqual(result.day7_retention_rate, 1 / 3, places=3)

    def test_cohort_size(self):
        result = self.metrics.compute(cohort_date="2026-12-01")
        self.assertEqual(result.cohort_size, 3)

    def test_churn_rate(self):
        result = self.metrics.compute(cohort_date="2026-12-01")
        # churn cutoff = max_date - 30 = 2026-12-01; users active after it:
        # u1 (12-02), u2 (12-02), u4 (12-15). Only u3 churned.
        self.assertAlmostEqual(result.churn_rate, 1 / 4, places=3)

    def test_streak_retention(self):
        result = self.metrics.compute(cohort_date="2026-12-01")
        # u1 and u2 have consecutive-day pairs
        self.assertAlmostEqual(result.streak_retention_rate, 0.5, places=3)

    def test_composite_score_in_range(self):
        result = self.metrics.compute(cohort_date="2026-12-01")
        self.assertGreaterEqual(result.score, 0.0)
        self.assertLessEqual(result.score, 1.0)

    def test_empty_activities(self):
        result = RetentionMetrics([]).compute()
        self.assertEqual(result.cohort_size, 0)
        self.assertEqual(result.score, 0.0)

    def test_cohort_analysis_groups_by_first_date(self):
        cohorts = self.metrics.cohort_analysis()
        dates = [c["cohort_date"] for c in cohorts]
        self.assertEqual(dates, sorted(dates))
        self.assertIn("2026-12-01", dates)
        self.assertIn("2026-12-15", dates)

    def test_to_dict_keys(self):
        d = self.metrics.to_dict(cohort_date="2026-12-01")
        for key in ("day1_retention_rate", "churn_rate", "retention_score"):
            self.assertIn(key, d)


if __name__ == "__main__":
    unittest.main()
