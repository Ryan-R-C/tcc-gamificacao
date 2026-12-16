"""Analisador de heurísticas específicas de gamificação."""

from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper


class GamificationAnalyzer:
    """Analisador de heurísticas específicas de gamificação."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Executa todas as verificações de gamificação."""
        results = []

        # G1: Clareza de objetivos
        results.append(self._check_clareza_objetivos(html_files))

        # G2: Feedback imediato
        results.append(self._check_feedback_imediato(html_files))

        # G3: Progressão visível
        results.append(self._check_progressao_visivel(html_files))

        # G7: Equilíbrio de desafio
        results.append(self._check_equilibrio_desafio(html_files))

        # G10: Personalização
        results.append(self._check_personalizacao(html_files))

        return [r for r in results if r is not None]

    def _check_clareza_objetivos(self, html_files: List) -> Optional[EvaluationResult]:
        """G1: Verifica se objetivos de jogo/aprendizagem estão claros."""
        tem_objetivos = False
        seletores = ["[data-objetivo]", ".objective", ".goal", ".missao", ".objetivo"]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores:
                if soup.select(seletor):
                    tem_objetivos = True
                    break
            if tem_objetivos:
                break

        return EvaluationResult(
            heuristica_id="g1_clareza_objetivos",
            heuristica_nome="Clareza de objetivos",
            categoria="gamificacao",
            cumprida=tem_objetivos,
            score=1.0 if tem_objetivos else 0.0,
            evidencias=["Elementos de objetivo encontrados"] if tem_objetivos else ["Nenhum elemento de objetivo declarado encontrado"],
            recomendacoes=["Adicionar seção de objetivos de aprendizado e de jogo"] if not tem_objetivos else [],
            severidade="alta",
        )

    def _check_feedback_imediato(self, html_files: List) -> Optional[EvaluationResult]:
        """G2: Verifica se há feedback imediato após ações do usuário."""
        tem_feedback = False
        seletores = [".feedback", ".toast", ".notification", "[data-feedback]", ".alert", ".message"]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores:
                if soup.select(seletor):
                    tem_feedback = True
                    break
            if tem_feedback:
                break

        return EvaluationResult(
            heuristica_id="g2_feedback_imediato",
            heuristica_nome="Feedback imediato",
            categoria="gamificacao",
            cumprida=tem_feedback,
            score=1.0 if tem_feedback else 0.0,
            evidencias=["Elementos de feedback encontrados"] if tem_feedback else ["Nenhum elemento de feedback imediato encontrado"],
            recomendacoes=["Adicionar notificações, toasts ou mensagens de feedback após ações do usuário"] if not tem_feedback else [],
            severidade="alta",
        )

    def _check_progressao_visivel(self, html_files: List) -> Optional[EvaluationResult]:
        """G3: Verifica se há elementos visíveis de progressão."""
        tem_progressao = False
        seletores = [".progress-bar", ".level", ".badge", ".xp", "[data-nivel]", "[data-pontos]"]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores:
                if soup.select(seletor):
                    tem_progressao = True
                    break
            if tem_progressao:
                break

        return EvaluationResult(
            heuristica_id="g3_progressao_visivel",
            heuristica_nome="Progressão visível",
            categoria="gamificacao",
            cumprida=tem_progressao,
            score=1.0 if tem_progressao else 0.0,
            evidencias=["Elementos de progressão encontrados"] if tem_progressao else ["Nenhum elemento de progressão visível encontrado"],
            recomendacoes=["Adicionar barras de progresso, níveis, badges ou indicadores de XP"] if not tem_progressao else [],
            severidade="alta",
        )

    def _check_equilibrio_desafio(self, html_files: List) -> Optional[EvaluationResult]:
        """G7: Verifica indicadores de equilíbrio de desafio (níveis de dificuldade)."""
        tem_niveis_dificuldade = False
        palavras_chave = ["fácil", "médio", "difícil", "easy", "medium", "hard", "iniciante", "avancado"]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            texto = soup.get_text(separator=" ", strip=True).lower()
            if any(palavra in texto for palavra in palavras_chave):
                tem_niveis_dificuldade = True
                break

        return EvaluationResult(
            heuristica_id="g7_equilibrio_desafio",
            heuristica_nome="Equilíbrio de desafio",
            categoria="gamificacao",
            cumprida=tem_niveis_dificuldade,
            score=1.0 if tem_niveis_dificuldade else 0.0,
            evidencias=["Indicadores de nível de dificuldade encontrados"] if tem_niveis_dificuldade else ["Nenhum indicador de nível de dificuldade encontrado"],
            recomendacoes=["Adicionar níveis de dificuldade ou adaptação dinâmica de desafio"] if not tem_niveis_dificuldade else [],
            severidade="media",
        )

    def _check_personalizacao(self, html_files: List) -> Optional[EvaluationResult]:
        """G10: Verifica se há opções de personalização."""
        tem_personalizacao = False
        seletores = ["[data-avatar]", ".avatar", ".tema", ".configuracao", ".preferencia", ".personalizar"]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores:
                if soup.select(seletor):
                    tem_personalizacao = True
                    break
            if tem_personalizacao:
                break

        return EvaluationResult(
            heuristica_id="g10_personalizacao",
            heuristica_nome="Personalização",
            categoria="gamificacao",
            cumprida=tem_personalizacao,
            score=1.0 if tem_personalizacao else 0.0,
            evidencias=["Elementos de personalização encontrados"] if tem_personalizacao else ["Nenhum elemento de personalização encontrado"],
            recomendacoes=["Adicionar opções de personalização de avatar, tema ou preferências"] if not tem_personalizacao else [],
            severidade="baixa",
        )