"""Analisador de conteúdo educacional (heurísticas educacionais UDL)."""

from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper
from src.utils.validators import extract_keywords, clean_text


class ContentAnalyzer:
    """Analisador de heurísticas educacionais baseado em UDL (Universal Design for Learning)."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Executa todas as verificações de conteúdo educacional."""
        results = []

        # E1: Múltiplos meios de engajamento
        results.append(self._check_multiplos_engajamento(html_files))

        # E2: Múltiplos meios de representação
        results.append(self._check_multiplos_representacao(html_files))

        # E3: Múltiplos meios de ação e expressão
        results.append(self._check_multiplos_acao_expressao(html_files))

        return [r for r in results if r is not None]

    def _check_multiplos_engajamento(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """E1: Verifica múltiplos meios de engajamento (escolhas, desafios variados)."""
        tem_engajamento_variado = False
        palavras_chave = [
            "desafio",
            "escolha",
            "opção",
            "nível",
            "dificuldade",
            "challenge",
            "choice",
            "option",
            "level",
            "difficulty",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            texto = clean_text(soup.get_text(separator=" ", strip=True)).lower()
            found = extract_keywords(texto, palavras_chave)
            if len(found) >= 3:
                tem_engajamento_variado = True
                break

        return EvaluationResult(
            heuristica_id="e1_multiplos_engajamento",
            heuristica_nome="Múltiplos meios de engajamento",
            categoria="educacional",
            cumprida=tem_engajamento_variado,
            score=1.0 if tem_engajamento_variado else 0.0,
            evidencias=(
                [f"Palavras de engajamento encontradas"]
                if tem_engajamento_variado
                else ["Poucas opções de engajamento identificadas"]
            ),
            recomendacoes=(
                ["Adicionar múltiplos caminhos de aprendizagem e desafios variados"]
                if not tem_engajamento_variado
                else []
            ),
            severidade="media",
        )

    def _check_multiplos_representacao(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """E2: Verifica múltiplos meios de representação (texto, áudio, visual)."""
        tem_representacao_variada = False
        # Verifica se há imagens (visual), áudio/vídeo (multimídia), e texto
        tem_imagem = False
        tem_multimidia = False
        tem_texto = False

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            if soup.find("img"):
                tem_imagem = True
            if soup.find(["audio", "video"]):
                tem_multimidia = True
            if soup.get_text(strip=True):
                tem_texto = True

        tem_representacao_variada = tem_imagem and tem_texto  # Mínimo: texto + imagem

        return EvaluationResult(
            heuristica_id="e2_multiplos_representacao",
            heuristica_nome="Múltiplos meios de representação",
            categoria="educacional",
            cumprida=tem_representacao_variada,
            score=1.0 if tem_representacao_variada else 0.0,
            evidencias=[
                f"Imagens: {'sim' if tem_imagem else 'não'}",
                f"Multimídia (áudio/vídeo): {'sim' if tem_multimidia else 'não'}",
                f"Texto: {'sim' if tem_texto else 'não'}",
            ],
            recomendacoes=(
                [
                    "Adicionar conteúdo em múltiplos formatos (texto, imagem, áudio, vídeo)"
                ]
                if not tem_representacao_variada
                else []
            ),
            severidade="media",
        )

    def _check_multiplos_acao_expressao(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """E3: Verifica múltiplos meios de ação e expressão (interatividade)."""
        tem_interatividade = False
        seletores_interativos = [
            "button",
            "input",
            "select",
            "textarea",
            "a[href]",
            "[onclick]",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores_interativos:
                if soup.select(seletor):
                    tem_interatividade = True
                    break
            if tem_interatividade:
                break

        return EvaluationResult(
            heuristica_id="e3_multiplos_acao_expressao",
            heuristica_nome="Múltiplos meios de ação e expressão",
            categoria="educacional",
            cumprida=tem_interatividade,
            score=1.0 if tem_interatividade else 0.0,
            evidencias=(
                ["Elementos interativos encontrados"]
                if tem_interatividade
                else ["Nenhum elemento interativo encontrado"]
            ),
            recomendacoes=(
                [
                    "Adicionar formulários, botões e outras formas de interação do usuário"
                ]
                if not tem_interatividade
                else []
            ),
            severidade="media",
        )
