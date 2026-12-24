"""Analisadores de heurísticas de acessibilidade (WCAG 2.1)."""

from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper
from src.utils.validators import validate_css_selector


class AccessibilityAnalyzer:
    """Analisador de heurísticas de acessibilidade conforme WCAG 2.1."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Executa todas as verificações de acessibilidade."""
        results = []

        # A1: Alternativas de texto para imagens
        results.append(self._check_image_alt(html_files))

        # B1: Navegação por teclado
        results.append(self._check_keyboard_navigation(html_files))

        # C1: Idioma da página
        results.append(self._check_page_language(html_files))

        # D1: Compatibilidade com tecnologias assistivas (landmarks)
        results.append(self._check_landmarks(html_files))

        return [r for r in results if r is not None]

    def _check_image_alt(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica se imagens têm atributo alt (WCAG 1.1.1)."""
        imagens_sem_alt = []
        total_imagens = 0

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            imagens = soup.find_all("img")
            total_imagens += len(imagens)
            for img in imagens:
                if not img.get("alt") and not img.get("aria-label"):
                    imagens_sem_alt.append(str(file_path))

        cumprida = len(imagens_sem_alt) == 0
        score = (
            1.0
            if cumprida
            else max(0.0, 1.0 - (len(imagens_sem_alt) / max(total_imagens, 1)))
        )

        return EvaluationResult(
            heuristica_id="a1_alternativas_texto",
            heuristica_nome="Alternativas de texto para imagens",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=score,
            evidencias=(
                [f"{len(imagens_sem_alt)} imagens sem alt de {total_imagens} total"]
                if imagens_sem_alt
                else ["Todas as imagens possuem atributo alt"]
            ),
            recomendacoes=(
                ["Adicionar atributo alt descritivo a todas as imagens"]
                if not cumprida
                else []
            ),
            severidade="alta",
            wcag_criterio="1.1.1",
        )

    def _check_keyboard_navigation(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """Verifica se elementos interativos são focáveis por teclado (WCAG 2.1.1)."""
        elementos_sem_foco = []
        total_interativos = 0

        seletores_interativos = ["button", "a", "input", "select", "textarea"]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores_interativos:
                elementos = soup.find_all(seletor)
                total_interativos += len(elementos)
                for el in elementos:
                    tabindex = el.get("tabindex")
                    if tabindex == "-1":
                        elementos_sem_foco.append(str(file_path))

        cumprida = len(elementos_sem_foco) == 0
        score = (
            1.0
            if cumprida
            else max(0.0, 1.0 - (len(elementos_sem_foco) / max(total_interativos, 1)))
        )

        return EvaluationResult(
            heuristica_id="b1_navegacao_teclado",
            heuristica_nome="Navegação por teclado",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=score,
            evidencias=(
                [
                    f"{len(elementos_sem_foco)} elementos com tabindex=-1 de {total_interativos}"
                ]
                if elementos_sem_foco
                else ["Todos os elementos interativos são focáveis por teclado"]
            ),
            recomendacoes=(
                ["Remover tabindex=-1 de elementos interativos"] if not cumprida else []
            ),
            severidade="alta",
            wcag_criterio="2.1.1",
        )

    def _check_page_language(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica se a página declara o idioma (WCAG 3.1.1)."""
        paginas_sem_idioma = []

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            html_tag = soup.find("html")
            if not html_tag or not html_tag.get("lang"):
                paginas_sem_idioma.append(str(file_path))

        cumprida = len(paginas_sem_idioma) == 0
        score = 1.0 if cumprida else 0.0

        return EvaluationResult(
            heuristica_id="c1_idioma_pagina",
            heuristica_nome="Declaração de idioma da página",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=score,
            evidencias=(
                [f"{len(paginas_sem_idioma)} páginas sem atributo lang"]
                if paginas_sem_idioma
                else ["Todas as páginas declaram o idioma"]
            ),
            recomendacoes=(
                ["Adicionar atributo lang ao elemento html"] if not cumprida else []
            ),
            severidade="media",
            wcag_criterio="3.1.1",
        )

    def _check_landmarks(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica se existem landmarks ARIA (WCAG 4.1.2)."""
        paginas_sem_landmark = []

        landmarks = [
            "header",
            "nav",
            "main",
            "aside",
            "footer",
            "role=banner",
            "role=navigation",
            "role=main",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            tem_landmark = False
            for landmark in landmarks:
                if "=" in landmark:
                    tag, role = landmark.split("=")
                    if soup.find(tag, attrs={"role": role}):
                        tem_landmark = True
                        break
                else:
                    if soup.find(landmark):
                        tem_landmark = True
                        break
            if not tem_landmark:
                paginas_sem_landmark.append(str(file_path))

        cumprida = len(paginas_sem_landmark) == 0
        score = 1.0 if cumprida else 0.0

        return EvaluationResult(
            heuristica_id="d1_landmarks_aria",
            heuristica_nome="Landmarks ARIA para tecnologias assistivas",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=score,
            evidencias=(
                [f"{len(paginas_sem_landmark)} páginas sem landmarks ARIA"]
                if paginas_sem_landmark
                else ["Todas as páginas possuem landmarks ARIA"]
            ),
            recomendacoes=(
                [
                    "Adicionar elementos semanticos (header, nav, main, footer) ou roles ARIA"
                ]
                if not cumprida
                else []
            ),
            severidade="media",
            wcag_criterio="4.1.2",
        )
