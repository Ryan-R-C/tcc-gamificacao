"""Unit tests for the PRISMA literature analyzer."""

import unittest
from unittest.mock import patch

from src.analyzers.literature import LiteratureAnalyzer

PRISMA_ARTICLE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="citation_journal_title" name="citation_journal_title" content="Journal of Educational Technology">
    <title>The Impact of Gamification on Student Engagement: A Systematic Review</title>
</head>
<body>
    <h1>The Impact of Gamification on Student Engagement: A Systematic Review</h1>
    <p>Records identified: 1245 records identified through database searching.</p>
    <p>980 records screened after duplicates removed.</p>
    <p>450 full-text articles assessed for eligibility.</p>
    <p>120 studies included in qualitative synthesis.</p>
    <section class="abstract">
        <p>This randomized controlled trial with 200 participants examined gamified learning.
        100 participants in the intervention group received points, badges and levels.
        100 in the control group followed traditional instruction.</p>
        <p>Primary outcome: improvement in intrinsic motivation measured by IMI scale.
        Secondary outcome: increase in weekly platform engagement.</p>
        <p>Participants had a mean age of 22.5 years. Age range was 18-30 years.
        The dropout rate was 12% dropout.</p>
    </section>
    <div class="conclusion">Gamification significantly improves engagement and retention.</div>
    <p>Conflict of interest: The authors declare no conflict of interest. Funded by grant 2026-114.</p>
</body>
</html>
"""


class TestLiteratureAnalyzer(unittest.TestCase):
    """Tests for LiteratureAnalyzer extraction methods."""

    def setUp(self):
        self.analyzer = LiteratureAnalyzer()

    def test_extract_study_info_title(self):
        info = self.analyzer.extract_study_info(PRISMA_ARTICLE_HTML)
        self.assertIn("Gamification", info["titulo"])

    def test_extract_study_info_year(self):
        info = self.analyzer.extract_study_info(PRISMA_ARTICLE_HTML)
        self.assertEqual(info["ano"], 2026)

    def test_year_prefers_citation_meta_over_body_numbers(self):
        html = """
        <html><head><meta name="citation_publication_date" content="2021/03/15"></head>
        <body><p>1999 records identified.</p></body></html>
        """
        info = self.analyzer.extract_study_info(html)
        self.assertEqual(info["ano"], 2021)

    def test_year_from_citation_date_meta(self):
        html = (
            '<meta name="citation_date" content="2019"><p>2005 records identified.</p>'
        )
        info = self.analyzer.extract_study_info(html)
        self.assertEqual(info["ano"], 2019)

    def test_extract_study_info_journal(self):
        info = self.analyzer.extract_study_info(PRISMA_ARTICLE_HTML)
        self.assertIn("Educational Technology", info["journal"])

    def test_extract_study_info_outcomes(self):
        info = self.analyzer.extract_study_info(PRISMA_ARTICLE_HTML)
        self.assertTrue(len(info["outcomes"]) >= 1)
        self.assertIn("motivation", info["outcomes"][0])

    def test_extract_study_info_conclusion(self):
        info = self.analyzer.extract_study_info(PRISMA_ARTICLE_HTML)
        self.assertIn("engagement", info["conclusao"])

    def test_parse_prisma_flow_numbers(self):
        flow = self.analyzer.parse_prisma_flow(PRISMA_ARTICLE_HTML)
        self.assertEqual(flow["identification"], 1245)
        self.assertEqual(flow["screening"], 980)
        self.assertEqual(flow["eligibility"], 450)
        self.assertEqual(flow["included"], 120)

    def test_parse_prisma_flow_thousands_separator(self):
        html = """
        <p>1,234 records identified through database searching.</p>
        <p>1.020 records screened.</p>
        """
        flow = self.analyzer.parse_prisma_flow(html)
        self.assertEqual(flow["identification"], 1234)
        self.assertEqual(flow["screening"], 1020)

    def test_parse_prisma_flow_fallback_thousands_separator(self):
        flow = self.analyzer.parse_prisma_flow("<p>Search returned 3,210 records.</p>")
        self.assertEqual(flow["identification"], 3210)

    def test_parse_prisma_flow_empty_content(self):
        flow = self.analyzer.parse_prisma_flow("<html><body></body></html>")
        self.assertEqual(flow["identification"], 0)
        self.assertEqual(flow["included"], 0)

    def test_extract_participant_data_totals(self):
        data = self.analyzer.extract_participant_data(PRISMA_ARTICLE_HTML)
        self.assertEqual(data["total_participants"], 200)
        self.assertEqual(data["intervention_group"], 100)

    def test_extract_participant_data_age(self):
        data = self.analyzer.extract_participant_data(PRISMA_ARTICLE_HTML)
        self.assertEqual(data["mean_age"], 22.5)
        self.assertEqual(data["age_range"], "18-30")

    def test_extract_participant_data_control_group(self):
        data = self.analyzer.extract_participant_data(PRISMA_ARTICLE_HTML)
        self.assertEqual(data["control_group"], 100)

    def test_control_group_with_both_groups_in_one_sentence(self):
        html = "<p>60 in the intervention group and 58 in the control group.</p>"
        data = self.analyzer.extract_participant_data(html)
        self.assertEqual(data["intervention_group"], 60)
        self.assertEqual(data["control_group"], 58)

    def test_participant_counts_with_thousands_separator(self):
        html = (
            "<p>1,200 participants were randomized: 610 in the intervention group "
            "and 590 in the control group.</p>"
        )
        data = self.analyzer.extract_participant_data(html)
        self.assertEqual(data["total_participants"], 1200)
        self.assertEqual(data["intervention_group"], 610)
        self.assertEqual(data["control_group"], 590)

    def test_mean_age_without_number_does_not_crash(self):
        html = "<p>The mean age. Participants were recruited online.</p>"
        data = self.analyzer.extract_participant_data(html)
        self.assertIsNone(data["mean_age"])

    def test_mean_age_ignores_words_containing_mean_and_age(self):
        html = "<p>We discuss the meaning of engagement for page 3.</p>"
        data = self.analyzer.extract_participant_data(html)
        self.assertIsNone(data["mean_age"])

    def test_extract_participant_data_dropout(self):
        data = self.analyzer.extract_participant_data(PRISMA_ARTICLE_HTML)
        self.assertEqual(data["dropout_rate"], 12.0)

    def test_analyze_article_local_file(self):
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".html", delete=False, encoding="utf-8"
        ) as f:
            f.write(PRISMA_ARTICLE_HTML)
            path = f.name
        try:
            result = self.analyzer.analyze_article(path)
            self.assertIn("metadata", result)
            self.assertIn("prisma_flow", result)
            self.assertIn("participants", result)
            self.assertEqual(result["source"], path)
            self.assertIn("analysis_timestamp", result)
        finally:
            os.unlink(path)

    def test_analyze_article_missing_file_raises(self):
        with patch.object(self.analyzer, "_fetch_web_content") as fetch:
            with self.assertRaises(FileNotFoundError):
                self.analyzer.analyze_article("artigos/nao_existe.html")
            fetch.assert_not_called()

    def test_analyze_article_fetches_only_http_urls(self):
        with patch.object(
            self.analyzer, "_fetch_web_content", return_value=PRISMA_ARTICLE_HTML
        ) as fetch:
            result = self.analyzer.analyze_article("https://example.org/artigo")
        fetch.assert_called_once_with("https://example.org/artigo")
        self.assertEqual(result["prisma_flow"]["included"], 120)

    def test_fetch_web_content_unreachable(self):
        content = self.analyzer._fetch_web_content("http://localhost:1/unreachable")
        self.assertEqual(content, "")


if __name__ == "__main__":
    unittest.main()
