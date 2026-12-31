"""PRISMA systematic review article analyzer for extracting study data."""

import re
from datetime import datetime
from typing import Any, Dict, Optional

from bs4 import BeautifulSoup

# A count, with or without thousands separators ("1,234", "1.234", "1234").
COUNT = r"(\d{1,3}(?:[.,]\d{3})+|\d+)"


def _to_int(count: str) -> int:
    """Turn a COUNT match into an int, dropping thousands separators."""
    return int(count.replace(",", "").replace(".", ""))


class LiteratureAnalyzer:
    """Parser for extracting data from PRISMA flow diagram articles."""

    def extract_study_info(self, html_content: str) -> Dict[str, Any]:
        """Extract study metadata from PRISMA article HTML."""
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text(separator=" ", strip=True)

        info: Dict[str, Any] = {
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

        info["titulo"] = self._extract_title(soup)
        info["ano"] = self._extract_year(soup, text)
        info["journal"] = self._extract_journal(soup)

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
                if snippet and snippet not in info["outcomes"]:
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

    @staticmethod
    def _extract_title(soup: BeautifulSoup) -> str:
        """First non-empty heading or title, up to 200 characters."""
        for selector in ["h1", "h2", ".title", ".article-title", "title"]:
            element = soup.select_one(selector)
            if element and element.get_text(strip=True):
                return element.get_text(strip=True)[:200]
        return ""

    @staticmethod
    def _extract_year(soup: BeautifulSoup, text: str) -> Optional[int]:
        """Publication year.

        Citation meta tags come first, since the first 19xx/20xx of the body
        text can be a count ("1999 records") or a grant number.
        """
        for name in ("citation_publication_date", "citation_date"):
            meta = soup.find("meta", attrs={"name": name})
            content = meta.get("content") if meta else None
            meta_year = re.search(
                r"\b(?:19|20)\d{2}\b", content if isinstance(content, str) else ""
            )
            if meta_year:
                return int(meta_year.group())
        year_match = re.search(r"\b(?:19|20)\d{2}\b", text)
        return int(year_match.group()) if year_match else None

    @staticmethod
    def _extract_journal(soup: BeautifulSoup) -> str:
        """Journal name, up to 150 characters."""
        for selector in [
            ".journal",
            ".publication",
            'meta[name="citation_journal_title"]',
        ]:
            element = soup.select_one(selector)
            if element:
                # Meta tags carry the value in the content attribute, not text
                journal = element.get("content") or element.get_text(strip=True)
                if journal:
                    return str(journal)[:150]
        return ""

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
        # Pattern: "Identification n records", "Screening n records", etc.
        patterns = {
            "identification": COUNT + r"\s+records?\s+identified",
            "screening": COUNT + r"\s+records?\s+screened",
            "eligibility": COUNT
            + r"\s+(?:full-text\s+)?(?:records?|articles?)\s+assessed for eligibility",
            "included": COUNT + r"\s+studies?\s+included",
        }

        for key, pattern in patterns.items():
            match = re.search(r"(?<![\d.,])" + pattern, text, re.IGNORECASE)
            if match:
                flow[key] = _to_int(match.group(1))

        # Also try to find numbers in common PRISMA flow format
        if not flow["identification"]:
            numbers = re.findall(r"(?<![\d.,])" + COUNT + r"\s+records?", text)
            if numbers:
                flow["identification"] = _to_int(numbers[0])

        return flow

    def extract_participant_data(self, html_content: str) -> Dict[str, Any]:
        """Extract participant demographics and characteristics."""
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text(separator=" ", strip=True)

        data: Dict[str, Any] = {
            "total_participants": 0,
            "intervention_group": 0,
            "control_group": 0,
            "mean_age": None,
            "age_range": "",
            "sex_distribution": "",
            "dropout_rate": None,
        }

        # Extract total participants
        total_match = re.search(r"(?<![\d.,])" + COUNT + r"\s+participants?", text)
        if total_match:
            data["total_participants"] = _to_int(total_match.group(1))

        # Extract group sizes
        group_match = re.search(
            r"(?<![\d.,])"
            + COUNT
            + r"\s+(?:participants?\s+)?in\s+(?:the\s+)?(intervention|treatment)\s+group",
            text,
            re.IGNORECASE,
        )
        if group_match:
            data["intervention_group"] = _to_int(group_match.group(1))

        # Local pattern, like the intervention group: a greedy ".*" here took
        # the first "N in" of the text, e.g. the intervention group size.
        control_match = re.search(
            r"(?<![\d.,])"
            + COUNT
            + r"\s+(?:participants?\s+)?in\s+(?:the\s+)?(?:control|comparison)\s+group",
            text,
            re.IGNORECASE,
        )
        if control_match:
            data["control_group"] = _to_int(control_match.group(1))

        # Extract mean age: whole words "mean age" and a number close by.
        # "mean.*?age" matched "meaning ... page 3", and "[\d.]+" took a lone "."
        age_match = re.search(
            r"\bmean\s+age\b\D{0,20}(\d+(?:\.\d+)?)", text, re.IGNORECASE
        )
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
        # Only http(s) addresses are fetched; anything else is a local file.
        # A missing file used to fall through to requests.get and yield an
        # article with every field empty, without any warning.
        if re.match(r"https?://", url_or_path, re.IGNORECASE):
            html_content = self._fetch_web_content(url_or_path)
        else:
            try:
                with open(url_or_path, "r", encoding="utf-8") as f:
                    html_content = f.read()
            except FileNotFoundError as exc:
                raise FileNotFoundError(
                    f"Arquivo do artigo não encontrado: {url_or_path}"
                ) from exc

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
            # Optional: without requests, web articles are skipped.
            import requests  # pylint: disable=import-outside-toplevel
        except ImportError:
            return ""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException:
            return ""
