"""Analisador de heurísticas de usabilidade (Nielsen)."""

from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper


class UsabilityAnalyzer:
    """Analisador das 10 heurísticas de usabilidade de Nielsen."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Executa todas as verificações de usabilidade."""
        results = []

        # H1: Visibilidade do estado do sistema
        results.append(self._check_visibility_of_system_status(html_files))

        # H4: Consistência e padrões
        results.append(self._check_consistency(html_files))

        # H5: Prevenção de erros
        results.append(self._check_error_prevention(html_files))

        # H6: Reconhecimento em vez de recordação
        results.append(self._check_recognition_over_recall(html_files))

        # H8: Estética e design minimalista
        results.append(self._check_minimalist_design(html_files))

        return [r for r in results if r is not None]

    def _check_visibility_of_system_status(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """H1: Verifica se há indicadores de progresso/estado do sistema."""
        tem_progresso = False
        evidencias = []

        seletores_progresso = [
            "[data-progress]",
            ".progress-bar",
            ".level-indicator",
            ".xp-bar",
            ".status",
            ".notification",
            ".feedback",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores_progresso:
                elementos = soup.select(seletor)
                if elementos:
                    tem_progresso = True
                    evidencias.append(f"Encontrado '{seletor}' em {file_path.name}")

        return EvaluationResult(
            heuristica_id="h1_visibilidade_estado",
            heuristica_nome="Visibilidade do estado do sistema",
            categoria="usabilidade",
            cumprida=tem_progresso,
            score=1.0 if tem_progresso else 0.0,
            evidencias=(
                evidencias
                if evidencias
                else ["Nenhum indicador de progresso encontrado"]
            ),
            recomendacoes=(
                ["Adicionar barras de progresso, notificações ou indicadores de status"]
                if not tem_progresso
                else []
            ),
            severidade="alta",
        )

    def _check_consistency(self, html_files: List) -> Optional[EvaluationResult]:
        """H4: Verifica consistência de terminologia e estrutura."""
        # Verifica se há elementos de navegação consistentes
        tem_navegacao = False
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            if soup.find("nav") or soup.find("menu"):
                tem_navegacao = True
                break

        return EvaluationResult(
            heuristica_id="h4_consistencia_padroes",
            heuristica_nome="Consistência e padrões",
            categoria="usabilidade",
            cumprida=tem_navegacao,
            score=1.0 if tem_navegacao else 0.0,
            evidencias=(
                ["Elementos de navegação encontrados"]
                if tem_navegacao
                else ["Nenhum elemento de navegação consistente encontrado"]
            ),
            recomendacoes=(
                ["Adicionar menu de navegação consistente entre páginas"]
                if not tem_navegacao
                else []
            ),
            severidade="media",
        )

    def _check_error_prevention(self, html_files: List) -> Optional[EvaluationResult]:
        """H5: Verifica se há prevenção de erros (validação de formulários)."""
        tem_validacao = False
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            forms = soup.find_all("form")
            for form in forms:
                inputs = form.find_all(["input", "select", "textarea"])
                for inp in inputs:
                    # Boolean attributes such as `required` parse as "", so
                    # check presence, not truthiness.
                    if any(
                        inp.has_attr(a) for a in ("required", "pattern", "min", "max")
                    ):
                        tem_validacao = True
                        break

        return EvaluationResult(
            heuristica_id="h5_prevencao_erros",
            heuristica_nome="Prevenção de erros",
            categoria="usabilidade",
            cumprida=tem_validacao,
            score=1.0 if tem_validacao else 0.0,
            evidencias=(
                ["Campos com validação encontrados"]
                if tem_validacao
                else ["Nenhuma validação de entrada encontrada"]
            ),
            recomendacoes=(
                [
                    "Adicionar atributos required, pattern, min/max aos campos de formulário"
                ]
                if not tem_validacao
                else []
            ),
            severidade="media",
        )

    def _check_recognition_over_recall(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """H6: Verifica se opções estão visíveis (não exigem memorização)."""
        tem_labels_visiveis = False
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            buttons = soup.find_all("button")
            links = soup.find_all("a")
            for el in buttons + links:
                if el.get_text(strip=True) or el.get("aria-label") or el.get("title"):
                    tem_labels_visiveis = True
                    break
            if tem_labels_visiveis:
                break

        return EvaluationResult(
            heuristica_id="h6_reconhecimento_vs_recordacao",
            heuristica_nome="Reconhecimento em vez de recordação",
            categoria="usabilidade",
            cumprida=tem_labels_visiveis,
            score=1.0 if tem_labels_visiveis else 0.0,
            evidencias=(
                ["Elementos com rótulos visíveis encontrados"]
                if tem_labels_visiveis
                else ["Elementos interativos sem rótulos visíveis"]
            ),
            recomendacoes=(
                ["Adicionar texto visível ou aria-label a botões e links"]
                if not tem_labels_visiveis
                else []
            ),
            severidade="media",
        )

    def _check_minimalist_design(self, html_files: List) -> Optional[EvaluationResult]:
        """H8: Verifica se o design é minimalista (sem elementos excessivos)."""
        # Heurística simples: verifica se há muitos elementos inline style ou scripts excessivos
        total_inline_styles = 0
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            elements_with_style = soup.find_all(style=True)
            total_inline_styles += len(elements_with_style)

        # Se houver muitos inline styles, considera design não minimalista
        cumprida = total_inline_styles <= 10
        score = max(0.0, 1.0 - (total_inline_styles / 50))

        return EvaluationResult(
            heuristica_id="h8_design_minimalista",
            heuristica_nome="Estética e design minimalista",
            categoria="usabilidade",
            cumprida=cumprida,
            score=score,
            evidencias=[
                f"{total_inline_styles} elementos com estilo inline encontrados"
            ],
            recomendacoes=(
                ["Mover estilos inline para arquivos CSS externos"]
                if not cumprida
                else []
            ),
            severidade="baixa",
        )
