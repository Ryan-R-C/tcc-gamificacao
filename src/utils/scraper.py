"""Utilitários de scraping de arquivos de plataforma gamificada."""

import os
import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Any
from bs4 import BeautifulSoup


class PlatformScraper:
    """Extrai elementos relevantes de uma plataforma gamificada."""

    def __init__(self, platform_path: str):
        self.platform_path = Path(platform_path)
        self.html_files: List[Path] = []
        self.js_files: List[Path] = []
        self.css_files: List[Path] = []
        self.json_files: List[Path] = []
        self._index_files()

    def _index_files(self) -> None:
        """Indexa todos os arquivos relevantes da plataforma."""
        if not self.platform_path.exists():
            raise FileNotFoundError(
                f"Caminho da plataforma não encontrado: {self.platform_path}"
            )

        for ext in ("*.html", "*.htm"):
            self.html_files.extend(self.platform_path.rglob(ext))
        for ext in ("*.js",):
            self.js_files.extend(self.platform_path.rglob(ext))
        for ext in ("*.css",):
            self.css_files.extend(self.platform_path.rglob(ext))
        for ext in ("*.json",):
            self.json_files.extend(self.platform_path.rglob(ext))

    def get_html_content(self, file_path: Path) -> str:
        """Lê o conteúdo de um arquivo HTML."""
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def parse_html(self, file_path: Path) -> BeautifulSoup:
        """Faz parse de um arquivo HTML usando BeautifulSoup."""
        content = self.get_html_content(file_path)
        return BeautifulSoup(content, "html.parser")

    def find_elements_by_selector(
        self, soup: BeautifulSoup, selector: str
    ) -> List[Any]:
        """Encontra elementos HTML por seletor CSS."""
        return soup.select(selector)

    def find_elements_by_attribute(
        self, soup: BeautifulSoup, attr: str, value: Optional[str] = None
    ) -> List[Any]:
        """Encontra elementos por atributo específico."""
        if value:
            filtro: Dict[str, Any] = {attr: value}
            return soup.find_all(True, attrs=filtro)
        return soup.find_all(lambda tag: tag.has_attr(attr))

    def extract_text_content(self, soup: BeautifulSoup) -> str:
        """Extrai todo o texto visível do HTML."""
        # Remove script e style tags
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text(separator=" ", strip=True)

    def get_all_html_files(self) -> List[Path]:
        """Retorna todos os arquivos HTML indexados."""
        return self.html_files

    def get_all_js_files(self) -> List[Path]:
        """Retorna todos os arquivos JavaScript indexados."""
        return self.js_files

    def get_all_css_files(self) -> List[Path]:
        """Retorna todos os arquivos CSS indexados."""
        return self.css_files

    def get_all_json_files(self) -> List[Path]:
        """Retorna todos os arquivos JSON indexados."""
        return self.json_files

    def read_json(self, file_path: Path) -> dict:
        """Lê um arquivo JSON."""
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def summary(self) -> dict:
        """Retorna resumo dos arquivos encontrados."""
        return {
            "html_files": len(self.html_files),
            "js_files": len(self.js_files),
            "css_files": len(self.css_files),
            "json_files": len(self.json_files),
            "total": len(self.html_files)
            + len(self.js_files)
            + len(self.css_files)
            + len(self.json_files),
        }
