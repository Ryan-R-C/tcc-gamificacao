"""PRISMA systematic review article analyzer for extracting study data."""

from typing import Dict, Any
from bs4 import BeautifulSoup
from datetime import datetime


class LiteratureAnalyzer:
    """Parser for extracting data from PRISMA flow diagram articles."""

    def extract_study_info(self, html_content: str) -> Dict[str, Any]:
        """Extract study metadata from PRISMA article HTML."""
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text(separator=" ", strip=True)

        info = {
            "titulo": "",
            "autores": [],
            "ano": None,
            "journal": "",
            "design": "",
            "population": "",
            "intervention": "",
            "outcomes": [],
            "results": [],
            "conclusao": "",
            "conflitos": [],
        }

        # Extract title
        title_selectors = ["h1", "h2", ".title", ".article-title", "title"]
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element and element.get_text(strip=True):
                info["titulo"] = element.get_text(strip=True)[:200]
                break

        # Extract year
        import re

        year_match = re.search(r"(19|20)\d{2}", text)
        if year_match:
            info["ano"] = int(year_match.group())

        # Extract journal
        journal_selectors = [
            ".journal",
            ".publication",
            'meta[name="citation_journal_title"]',
        ]
        for selector in journal_selectors:
            element = soup.select_one(selector)
            if element:
                # Meta tags carry the value in the content attribute, not text
                journal = element.get("content") or element.get_text(strip=True)
                if journal:
                    info["journal"] = journal[:150]
                    break

        # Extract design/methodology
        design_keywords = [
            "randomized",
            "RCT",
            "controle",
            "ensayo",
            "estudo",
            "metodologia",
        ]
        lower_text = text.lower()
        for kw in design_keywords:
            if kw in lower_text:
                # Get surrounding text
                idx = lower_text.index(kw)
                snippet = text[max(0, idx - 50) : idx + 100].strip()
                info["design"] = snippet
                break

        # Extract outcomes (common in PRISMA)
        outcome_keywords = [
            "primary outcome",
            "secondary outcome",
            "desfecho principal",
            "desfecho secundario",
            "primary endpoint",
            "secondary endpoint",
        ]
        for kw in outcome_keywords:
            if kw.lower() in lower_text:
                idx = lower_text.index(kw.lower())
                # Get text after the keyword, up to next period or 100 chars
                snippet = text[idx + len(kw) : idx + len(kw) + 100].strip()
                snippet = snippet.split(".")[0].strip().lstrip(":").strip()
                if snippet and snippet not in [o for o in info["outcomes"]]:
                    info["outcomes"].append(snippet)

        # Extract conclusions
        concl_selectors = [".conclusion", ".conclusao", ".conclusions", ".conclusões"]
        for selector in concl_selectors:
            element = soup.select_one(selector)
            if element:
                info["conclusao"] = element.get_text(separator=" ", strip=True)[:300]
                break

        # Extract conflict of interest statements
        conflict_keywords = [
            "conflict of interest",
            "conflito de interesse",
            "funding",
            "fundo",
            "grant",
            " bolsa",
        ]
        for kw in conflict_keywords:
            if kw.lower() in lower_text:
                idx = lower_text.index(kw.lower())
                snippet = text[max(0, idx - 20) : idx + 200].strip()
                if snippet not in info["conflitos"]:
                    info["conflitos"].append(snippet)

        return info

    def parse_prisma_flow(self, html_content: str) -> Dict[str, int]:
        """Parse PRISMA flow diagram numbers: screening, eligibility, inclusion."""
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text(separator=" ", strip=True)

        flow = {
            "identification": 0,
            "screening": 0,
            "eligibility": 0,
            "included": 0,
            "excluded": 0,
        }

        # Look for PRISMA flow numbers
        import re

        # Pattern: "Identification n records", "Screening n records", etc.
        patterns = {
            "identification": r"(\d+)\s+records?\s+identified",
            "screening": r"(\d+)\s+records?\s+screened",
            "eligibility": r"(\d+)\s+(?:full-text\s+)?(?:records?|articles?)\s+assessed for eligibility",
            "included": r"(\d+)\s+studies?\s+included",
        }

        for key, pattern in patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                flow[key] = int(match.group(1))

        # Also try to find numbers in common PRISMA flow format
        if flow["identification"] == 0:
            numbers = re.findall(r"(\d+)\s+records?", text)
            if numbers:
                flow["identification"] = int(numbers[0])

        return flow

    def extract_participant_data(self, html_content: str) -> Dict[str, Any]:
        """Extract participant demographics and characteristics."""
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text(separator=" ", strip=True)

        data = {
            "total_participants": 0,
            "intervention_group": 0,
            "control_group": 0,
            "mean_age": None,
            "age_range": "",
            "sex_distribution": "",
            "dropout_rate": None,
        }

        import re

        # Extract total participants
        total_match = re.search(r"(\d+)\s+participants?", text)
        if total_match:
            data["total_participants"] = int(total_match.group(1))

        # Extract group sizes
        group_match = re.search(
            r"(\d+)\s+(?:participants?\s+)?in\s+(?:the\s+)?(intervention|treatment)\s+group",
            text,
            re.IGNORECASE,
        )
        if group_match:
            data["intervention_group"] = int(group_match.group(1))

        control_match = re.search(
            r"(\d+)\s+in.*(control|comparison).*group", text, re.IGNORECASE
        )
        if control_match:
            data["control_group"] = int(control_match.group(1))

        # Extract mean age (proper decimal number, not sentence-ending period)
        age_match = re.search(r"mean.*?age.*?(\d+(?:\.\d+)?)", text, re.IGNORECASE)
        if age_match:
            data["mean_age"] = float(age_match.group(1))

        # Extract age range
        range_match = re.search(r"age.*?range.*?(\d+[\-\d]+)", text, re.IGNORECASE)
        if range_match:
            data["age_range"] = range_match.group(1)

        # Extract dropout
        dropout_match = re.search(r"(\d+\.?\d*)\s*%\s+dropout?", text, re.IGNORECASE)
        if dropout_match:
            data["dropout_rate"] = float(dropout_match.group(1))

        return data

    def analyze_article(self, url_or_path: str) -> Dict[str, Any]:
        """Full analysis of a PRISMA article."""
        # Try to read as file or fetch from URL
        try:
            with open(url_or_path, "r", encoding="utf-8") as f:
                html_content = f.read()
        except (FileNotFoundError, IOError):
            # Attempt web extraction using available tools
            html_content = self._fetch_web_content(url_or_path)

        return {
            "metadata": self.extract_study_info(html_content),
            "prisma_flow": self.parse_prisma_flow(html_content),
            "participants": self.extract_participant_data(html_content),
            # Plain-text body for keyword search (heuristic matching);
            # truncated to keep analyses lightweight
            "full_text": self._extract_plain_text(html_content),
            "analysis_timestamp": datetime.now().isoformat(),
            "source": url_or_path,
        }

    @staticmethod
    def _extract_plain_text(html_content: str, max_chars: int = 5000) -> str:
        """Extract searchable plain text from HTML, truncated to max_chars."""
        if not html_content:
            return ""
        soup = BeautifulSoup(html_content, "html.parser")
        return soup.get_text(separator=" ", strip=True)[:max_chars]

    def _fetch_web_content(self, url: str) -> str:
        """Fetch content from web URL. Returns empty string if unavailable."""
        try:
            import requests
        except ImportError:
            return ""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException:
            return ""
