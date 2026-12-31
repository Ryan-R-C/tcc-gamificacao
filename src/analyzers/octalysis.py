"""Octalysis core drives CD1-CD8 (Chou, 2015), docs/heuristicas.md section 3.2.

Mixed into GamificationAnalyzer, which runs them after G1-G10.
"""

from typing import List, Optional

from src.analyzers.common import class_selector as _class_selector
from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper
from src.utils.validators import extract_keywords, clean_text


class OctalysisChecks:
    """Checks for the eight Octalysis core drives."""

    scraper: PlatformScraper

    def _check_epic_meaning_calling(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD1: Epic Meaning & Calling - User feels part of something bigger."""
        has_meaning = False
        selectors = [
            _class_selector("mission"),
            _class_selector("missao"),
            _class_selector("purpose"),
            _class_selector("proposito"),
            _class_selector("impact"),
            _class_selector("community"),
            _class_selector("comunidade"),
            _class_selector("hero"),
        ]
        keywords = [
            "missão",
            "propósito",
            "impacto",
            "contribuir",
            "comunidade",
            "mission",
            "purpose",
            "impact",
            "contribute",
            "community",
            "herói",
            "salvar",
            "mudar",
            "hero",
            "save",
            "change",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_meaning = True
                    break
            if not has_meaning:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 2:
                    has_meaning = True
            if has_meaning:
                break

        return EvaluationResult(
            heuristica_id="cd1_epic_meaning",
            heuristica_nome="Significado épico e chamado (Octalysis CD1)",
            categoria="gamificacao",
            cumprida=has_meaning,
            score=1.0 if has_meaning else 0.0,
            evidencias=(
                ["Elementos de narrativa que sugerem um propósito maior encontrados"]
                if has_meaning
                else ["Nenhuma narrativa de significado épico detectada"]
            ),
            recomendacoes=(
                [
                    "Adicionar enquadramento narrativo: missões, propósito, impacto na comunidade"
                ]
                if not has_meaning
                else []
            ),
            severidade="media",
        )

    def _check_development_accomplishment(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD2: Development & Accomplishment - Progress, mastery, achievements."""
        has_accomplishment = False
        selectors = [
            _class_selector("progress"),
            _class_selector("level"),
            _class_selector("badge"),
            _class_selector("achievement"),
            _class_selector("conquista"),
            _class_selector("xp"),
            _class_selector("rank"),
            _class_selector("trophy"),
            _class_selector("trofeu"),
            _class_selector("medal"),
            _class_selector("medalha"),
            _class_selector("skill"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_accomplishment = True
                    break
            if has_accomplishment:
                break

        return EvaluationResult(
            heuristica_id="cd2_development_accomplishment",
            heuristica_nome="Desenvolvimento e realização (Octalysis CD2)",
            categoria="gamificacao",
            cumprida=has_accomplishment,
            score=1.0 if has_accomplishment else 0.0,
            evidencias=(
                ["Elementos de progresso ou conquista encontrados"]
                if has_accomplishment
                else ["Nenhum indicador de progresso ou conquista"]
            ),
            recomendacoes=(
                ["Adicionar barras de progresso, níveis, badges, XP e rankings"]
                if not has_accomplishment
                else []
            ),
            severidade="alta",
        )

    def _check_empowerment_creativity(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD3: Empowerment of Creativity & Feedback - User can create and see results."""
        has_creativity = False
        selectors = [
            "textarea",
            "[contenteditable]",
            ".editor",
            ".builder",
            ".creator",
            ".customize",
            ".design",
            ".code-editor",
            "input[type=file]",
            _class_selector("editor"),
            _class_selector("criar"),
            _class_selector("create"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_creativity = True
                    break
            if has_creativity:
                break

        return EvaluationResult(
            heuristica_id="cd3_empowerment_creativity",
            heuristica_nome="Criatividade e feedback (Octalysis CD3)",
            categoria="gamificacao",
            cumprida=has_creativity,
            score=1.0 if has_creativity else 0.0,
            evidencias=(
                ["Ferramentas de criação encontradas"]
                if has_creativity
                else ["Nenhuma ferramenta de criação ou personalização pelo usuário"]
            ),
            recomendacoes=(
                [
                    "Adicionar editor de código, construtor de conteúdo ou ferramentas de "
                    "personalização"
                ]
                if not has_creativity
                else []
            ),
            severidade="media",
        )

    def _check_ownership_possession(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD4: Ownership & Possession - User feels ownership of virtual goods/profile."""
        has_ownership = False
        selectors = [
            _class_selector("profile"),
            _class_selector("perfil"),
            _class_selector("avatar"),
            _class_selector("inventory"),
            _class_selector("collection"),
            _class_selector("colecao"),
            _class_selector("portfolio"),
            _class_selector("showcase"),
            _class_selector("my-"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_ownership = True
                    break
            if has_ownership:
                break

        return EvaluationResult(
            heuristica_id="cd4_ownership_possession",
            heuristica_nome="Propriedade e posse (Octalysis CD4)",
            categoria="gamificacao",
            cumprida=has_ownership,
            score=1.0 if has_ownership else 0.0,
            evidencias=(
                ["Elementos de perfil ou posse encontrados"]
                if has_ownership
                else ["Nenhum elemento de perfil, avatar ou coleção"]
            ),
            recomendacoes=(
                [
                    "Adicionar perfil do usuário, avatar, inventário ou vitrine de coleção"
                ]
                if not has_ownership
                else []
            ),
            severidade="media",
        )

    def _check_social_influence_relatedness(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD5: Social Influence & Relatedness - Social features, competition, cooperation."""
        has_social = False
        selectors = [
            _class_selector("leaderboard"),
            _class_selector("ranking"),
            _class_selector("social"),
            _class_selector("share"),
            _class_selector("friend"),
            _class_selector("team"),
            _class_selector("equipe"),
            _class_selector("chat"),
            _class_selector("comment"),
            _class_selector("mentor"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_social = True
                    break
            if has_social:
                break

        return EvaluationResult(
            heuristica_id="cd5_social_influence",
            heuristica_nome="Influência social e pertencimento (Octalysis CD5)",
            categoria="gamificacao",
            cumprida=has_social,
            score=1.0 if has_social else 0.0,
            evidencias=(
                ["Recursos sociais encontrados"]
                if has_social
                else ["Nenhum elemento social ou competitivo"]
            ),
            recomendacoes=(
                ["Adicionar rankings, equipes, compartilhamento, mentoria ou chat"]
                if not has_social
                else []
            ),
            severidade="alta",
        )

    def _check_scarcity_impatience(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD6: Scarcity & Impatience - Limited time/quantity, exclusive content."""
        has_scarcity = False
        selectors = [
            _class_selector("limited"),
            _class_selector("limitado"),
            _class_selector("exclusive"),
            _class_selector("exclusivo"),
            _class_selector("countdown"),
            _class_selector("timer"),
            _class_selector("seasonal"),
            _class_selector("evento"),
        ]
        keywords = [
            "limitado",
            "exclusivo",
            "tempo",
            "disponível até",
            "últimas",
            "limited",
            "exclusive",
            "available until",
            "last",
            "countdown",
            "deadline",
            "seasonal",
            "evento",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_scarcity = True
                    break
            if not has_scarcity:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 1:
                    has_scarcity = True
            if has_scarcity:
                break

        return EvaluationResult(
            heuristica_id="cd6_scarcity_impatience",
            heuristica_nome="Escassez e impaciência (Octalysis CD6)",
            categoria="gamificacao",
            cumprida=has_scarcity,
            score=1.0 if has_scarcity else 0.0,
            evidencias=(
                ["Elementos de escassez ou tempo limitado encontrados"]
                if has_scarcity
                else ["Nenhum elemento de escassez ou tempo limitado"]
            ),
            recomendacoes=(
                [
                    "Adicionar eventos por tempo limitado, conteúdo exclusivo ou contagens "
                    "regressivas"
                ]
                if not has_scarcity
                else []
            ),
            severidade="baixa",
        )

    def _check_unpredictability_curiosity(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """CD7: Unpredictability & Curiosity - Random rewards, Easter eggs, mystery."""
        has_curiosity = False
        selectors = [
            _class_selector("loot"),
            _class_selector("chest"),
            _class_selector("mystery"),
            _class_selector("random"),
            _class_selector("surprise"),
            _class_selector("easter-egg"),
            _class_selector("gacha"),
            _class_selector("drop"),
            _class_selector("sorteio"),
            _class_selector("surpresa"),
        ]
        keywords = [
            "surpresa",
            "aleatório",
            "mistério",
            "sorte",
            "caixa",
            "baú",
            "surprise",
            "random",
            "mystery",
            "luck",
            "chest",
            "loot",
            "drop",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_curiosity = True
                    break
            if not has_curiosity:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 1:
                    has_curiosity = True
            if has_curiosity:
                break

        return EvaluationResult(
            heuristica_id="cd7_unpredictability",
            heuristica_nome="Imprevisibilidade e curiosidade (Octalysis CD7)",
            categoria="gamificacao",
            cumprida=has_curiosity,
            score=1.0 if has_curiosity else 0.0,
            evidencias=(
                ["Elementos aleatórios ou de mistério encontrados"]
                if has_curiosity
                else ["Nenhum elemento imprevisível ou que desperte curiosidade"]
            ),
            recomendacoes=(
                [
                    "Adicionar caixas-surpresa, recompensas aleatórias, easter eggs ou mecânicas "
                    "de surpresa"
                ]
                if not has_curiosity
                else []
            ),
            severidade="baixa",
        )

    def _check_loss_avoidance(self, html_files: List) -> Optional[EvaluationResult]:
        """CD8: Loss & Avoidance - Fear of losing progress, streaks, status."""
        has_loss_avoidance = False
        selectors = [
            _class_selector("streak"),
            _class_selector("sequencia"),
            _class_selector("daily"),
            _class_selector("diario"),
            _class_selector("consecutive"),
            _class_selector("expire"),
        ]
        keywords = [
            "sequência",
            "streak",
            "diário",
            "daily",
            "consecutivo",
            "consecutive",
            "perder",
            "lose",
            "manter",
            "maintain",
            "expirar",
            "expire",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                if soup.select(selector):
                    has_loss_avoidance = True
                    break
            if not has_loss_avoidance:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 1:
                    has_loss_avoidance = True
            if has_loss_avoidance:
                break

        return EvaluationResult(
            heuristica_id="cd8_loss_avoidance",
            heuristica_nome="Perda e evitação (Octalysis CD8)",
            categoria="gamificacao",
            cumprida=has_loss_avoidance,
            score=1.0 if has_loss_avoidance else 0.0,
            evidencias=(
                ["Elementos de sequência ou de evitação de perda encontrados"]
                if has_loss_avoidance
                else ["Nenhuma mecânica de sequência ou de evitação de perda"]
            ),
            recomendacoes=(
                [
                    "Adicionar sequências diárias, recompensas por dias consecutivos ou perda de "
                    "status por inatividade"
                ]
                if not has_loss_avoidance
                else []
            ),
            severidade="media",
        )
