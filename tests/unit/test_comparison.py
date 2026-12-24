"""Unit tests for the literature x evaluation comparison reporter."""

import os
import tempfile
import unittest

from openpyxl import load_workbook

from src.reporters.comparison import (
    ComparisonReporter,
    STATUS_SUPPORTED_MET,
    STATUS_SUPPORTED_NOT_MET,
    STATUS_MET_NO_SUPPORT,
    STATUS_NOT_MET_NO_SUPPORT,
    PRIORITY_HIGH,
    PRIORITY_MEDIUM,
    PRIORITY_LOW,
)


def make_report(results, plataforma="Plataforma Teste", score=75.0):
    return {
        "plataforma": plataforma,
        "data_avaliacao": "2026-12-16 12:00:00",
        "score_geral": score,
        "classificacao": "Bom",
        "resultados": results,
        "recomendacoes": [],
    }


def make_result(heuristic_id, name, met):
    return {
        "heuristica_id": heuristic_id,
        "heuristica_nome": name,
        "categoria": "gamificacao",
        "cumprida": met,
        "score": 1.0 if met else 0.0,
        "evidencias": [],
        "recomendacoes": [],
        "severidade": "media",
    }


ARTICLE_WITH_POINTS = {
    "metadata": {
        "titulo": "Gamification with points and badges improves engagement",
        "design": "randomized controlled trial",
        "outcomes": ["increase in intrinsic motivation"],
        "conclusao": "Points, badges and leaderboards increased student engagement",
    },
    "prisma_flow": {
        "identification": 100,
        "screening": 50,
        "eligibility": 20,
        "included": 5,
    },
    "participants": {"total_participants": 150},
}

ARTICLE_WITH_NARRATIVE = {
    "metadata": {
        "titulo": "Storytelling and narratives in learning platforms",
        "design": "quasi-experimental study",
        "outcomes": ["improvement in knowledge retention"],
        "conclusao": "Narrative context and storytelling improved learning outcomes",
    },
    "prisma_flow": {
        "identification": 80,
        "screening": 40,
        "eligibility": 15,
        "included": 4,
    },
    "participants": {"total_participants": 90},
}


class TestMatching(unittest.TestCase):
    """Tests for heuristic-to-article matching."""

    def setUp(self):
        self.reporter = ComparisonReporter(
            make_report([]), [ARTICLE_WITH_POINTS, ARTICLE_WITH_NARRATIVE]
        )

    def test_article_text_lowercased(self):
        text = self.reporter._article_text(ARTICLE_WITH_POINTS)
        self.assertEqual(text, text.lower())

    def test_points_article_matches_badge_heuristic(self):
        matches = self.reporter.match_heuristics_to_articles()
        self.assertIn(0, matches["g12_achievement_badge"])

    def test_points_article_matches_leaderboard_heuristic(self):
        matches = self.reporter.match_heuristics_to_articles()
        self.assertIn(0, matches["g13_competitive_leaderboard"])

    def test_narrative_article_matches_narrative_heuristic(self):
        matches = self.reporter.match_heuristics_to_articles()
        self.assertIn(1, matches["g5_narrativa_coerente"])

    def test_unrelated_heuristic_has_no_matches(self):
        matches = self.reporter.match_heuristics_to_articles()
        self.assertEqual(matches["g15_streak_maintenance"], [])


class TestComparisonRows(unittest.TestCase):
    """Tests for comparison row building and alignment status."""

    def setUp(self):
        self.report_data = make_report(
            [
                make_result("g12_achievement_badge", "Achievement Badge System", False),
                make_result(
                    "g13_competitive_leaderboard", "Competitive Leaderboard", True
                ),
                make_result("g5_narrativa_coerente", "Narrativa coerente", False),
                make_result("g15_streak_maintenance", "Streak Maintenance", True),
            ]
        )
        self.articles = [ARTICLE_WITH_POINTS, ARTICLE_WITH_NARRATIVE]
        self.rows = ComparisonReporter(
            self.report_data, self.articles
        ).build_comparison_rows()

    def _row_for(self, heuristic_id):
        return next(r for r in self.rows if r["heuristica_id"] == heuristic_id)

    def test_supported_not_met_is_high_priority(self):
        row = self._row_for("g12_achievement_badge")
        self.assertEqual(row["status_alinhamento"], STATUS_SUPPORTED_NOT_MET)
        self.assertEqual(row["prioridade"], PRIORITY_HIGH)

    def test_supported_and_met_is_aligned(self):
        row = self._row_for("g13_competitive_leaderboard")
        self.assertEqual(row["status_alinhamento"], STATUS_SUPPORTED_MET)
        self.assertEqual(row["prioridade"], PRIORITY_LOW)

    def test_not_met_without_support_is_medium_priority(self):
        row = self._row_for("g15_streak_maintenance")
        # met but no literature support in fixture
        self.assertEqual(row["status_alinhamento"], STATUS_MET_NO_SUPPORT)
        self.assertEqual(row["prioridade"], PRIORITY_LOW)
        # a not-met heuristic without support gets MEDIUM
        empty_report = make_report(
            [make_result("g5_narrativa_coerente", "Narrativa coerente", False)]
        )
        rows = ComparisonReporter(
            empty_report, [ARTICLE_WITH_POINTS]
        ).build_comparison_rows()
        self.assertEqual(rows[0]["status_alinhamento"], STATUS_NOT_MET_NO_SUPPORT)
        self.assertEqual(rows[0]["prioridade"], PRIORITY_MEDIUM)

    def test_supporting_article_titles_filled(self):
        row = self._row_for("g12_achievement_badge")
        self.assertEqual(row["artigos_suporte"], 1)
        self.assertIn("points and badges", row["titulos_artigos"][0])

    def test_rows_cover_all_report_results(self):
        self.assertEqual(len(self.rows), 4)


class TestSummaryAndRecommendations(unittest.TestCase):
    """Tests for summary statistics and prioritized recommendations."""

    def setUp(self):
        report_data = make_report(
            [
                make_result("g12_achievement_badge", "Achievement Badge System", False),
                make_result(
                    "g13_competitive_leaderboard", "Competitive Leaderboard", True
                ),
                make_result("g5_narrativa_coerente", "Narrativa coerente", False),
            ]
        )
        self.reporter = ComparisonReporter(
            report_data, [ARTICLE_WITH_POINTS, ARTICLE_WITH_NARRATIVE]
        )
        self.rows = self.reporter.build_comparison_rows()

    def test_summary_counts(self):
        summary = self.reporter.build_summary(self.rows)
        self.assertEqual(summary["total_heuristicas"], 3)
        self.assertEqual(summary["heuristicas_cumpridas"], 1)
        self.assertEqual(summary["heuristicas_com_suporte_literatura"], 3)
        self.assertEqual(summary["alinhadas_suporte_e_cumpridas"], 1)
        self.assertEqual(summary["lacunas_prioritarias"], 2)
        self.assertEqual(summary["total_artigos"], 2)

    def test_recommendations_ordered_high_priority_first(self):
        recs = self.reporter.build_prioritized_recommendations(self.rows)
        self.assertEqual(len(recs), 2)
        self.assertEqual(recs[0]["prioridade"], PRIORITY_HIGH)
        self.assertEqual(recs[1]["prioridade"], PRIORITY_HIGH)

    def test_recommendation_action_for_high_priority(self):
        recs = self.reporter.build_prioritized_recommendations(self.rows)
        self.assertIn("Implementar", recs[0]["acao"])


class TestXlsxGeneration(unittest.TestCase):
    """Tests for workbook generation."""

    def setUp(self):
        report_data = make_report(
            [
                make_result("g12_achievement_badge", "Achievement Badge System", False),
                make_result(
                    "g13_competitive_leaderboard", "Competitive Leaderboard", True
                ),
            ]
        )
        self.reporter = ComparisonReporter(report_data, [ARTICLE_WITH_POINTS])
        self.tmpdir = tempfile.mkdtemp()
        self.output = os.path.join(self.tmpdir, "comparativo.xlsx")

    def test_generate_creates_file_with_sheets(self):
        path = self.reporter.generate(self.output)
        self.assertTrue(os.path.exists(path))
        wb = load_workbook(path)
        self.assertEqual(
            wb.sheetnames,
            ["Resumo", "Comparativo Heuristicas", "Artigos", "Recomendacoes"],
        )

    def test_summary_sheet_contains_platform_and_score(self):
        self.reporter.generate(self.output)
        wb = load_workbook(self.output)
        ws = wb["Resumo"]
        values = {
            ws.cell(row=r, column=1).value: ws.cell(row=r, column=2).value
            for r in range(3, 14)
        }
        self.assertEqual(values["Plataforma"], "Plataforma Teste")
        self.assertEqual(values["Score geral (%)"], 75.0)
        self.assertEqual(values["Total de artigos analisados"], 1)

    def test_comparison_sheet_rows(self):
        self.reporter.generate(self.output)
        wb = load_workbook(self.output)
        ws = wb["Comparativo Heuristicas"]
        self.assertEqual(ws.cell(row=1, column=1).value, "ID")
        ids = [ws.cell(row=r, column=1).value for r in range(2, 4)]
        self.assertIn("g12_achievement_badge", ids)
        self.assertIn("g13_competitive_leaderboard", ids)

    def test_articles_sheet_contains_prisma_flow(self):
        self.reporter.generate(self.output)
        wb = load_workbook(self.output)
        ws = wb["Artigos"]
        self.assertEqual(ws.cell(row=2, column=8).value, 100)
        self.assertEqual(ws.cell(row=2, column=11).value, 5)

    def test_empty_report_and_articles(self):
        empty = ComparisonReporter(make_report([]), [])
        path = empty.generate(self.output)
        wb = load_workbook(path)
        ws = wb["Resumo"]
        self.assertEqual(ws.cell(row=9, column=2).value, 0)


if __name__ == "__main__":
    unittest.main()
