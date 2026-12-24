"""Gamification heuristics analyzer based on Octalysis Framework and literature."""

from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper
from src.utils.validators import extract_keywords, clean_text


def _class_selector(word: str) -> str:
    """Creates a CSS selector that matches elements whose class contains the word."""
    return f'[class*="{word}"], [id*="{word}"]'


class GamificationAnalyzer:
    """Analyzes gamification heuristics based on Octalysis Framework and HCI literature."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Runs all gamification checks."""
        results = []

        # Octalysis Core Drives
        results.append(self._check_epic_meaning_calling(html_files))  # CD1
        results.append(self._check_development_accomplishment(html_files))  # CD2
        results.append(self._check_empowerment_creativity(html_files))  # CD3
        results.append(self._check_ownership_possession(html_files))  # CD4
        results.append(self._check_social_influence_relatedness(html_files))  # CD5
        results.append(self._check_scarcity_impatience(html_files))  # CD6
        results.append(self._check_unpredictability_curiosity(html_files))  # CD7
        results.append(self._check_loss_avoidance(html_files))  # CD8

        # Additional gamification heuristics from literature (G1-G9)
        results.append(self._check_clear_goals(html_files))
        results.append(self._check_immediate_feedback(html_files))
        results.append(self._check_visible_progress(html_files))
        results.append(self._check_challenge_balance(html_files))
        results.append(self._check_personalization(html_files))
        results.append(self._check_narrative_context(html_files))
        results.append(self._check_social_features(html_files))
        results.append(self._check_reward_variety(html_files))
        results.append(self._check_autonomy_choice(html_files))

        # Additional gamification heuristics from literature (G10-G15)
        results.append(self._check_immediate_reward(html_files))
        results.append(self._check_level_progression(html_files))
        results.append(self._check_achievement_badge(html_files))
        results.append(self._check_competitive_leaderboard(html_files))
        results.append(self._check_mastery_path(html_files))
        results.append(self._check_streak_maintenance(html_files))

        return [r for r in results if r is not None]

    # ===== OCTALYSIS CORE DRIVES =====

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
            heuristica_nome="Epic Meaning & Calling",
            categoria="gamificacao",
            cumprida=has_meaning,
            score=1.0 if has_meaning else 0.0,
            evidencias=(
                ["Narrative elements suggesting higher purpose found"]
                if has_meaning
                else ["No epic meaning narrative detected"]
            ),
            recomendacoes=(
                ["Add narrative framing: missions, purpose, community impact"]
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
                try:
                    if soup.select(selector):
                        has_accomplishment = True
                        break
                except Exception:
                    continue
            if has_accomplishment:
                break

        return EvaluationResult(
            heuristica_id="cd2_development_accomplishment",
            heuristica_nome="Development & Accomplishment",
            categoria="gamificacao",
            cumprida=has_accomplishment,
            score=1.0 if has_accomplishment else 0.0,
            evidencias=(
                ["Progress/achievement elements found"]
                if has_accomplishment
                else ["No progress or achievement indicators"]
            ),
            recomendacoes=(
                ["Add progress bars, levels, badges, XP, leaderboards"]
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
                try:
                    if soup.select(selector):
                        has_creativity = True
                        break
                except Exception:
                    continue
            if has_creativity:
                break

        return EvaluationResult(
            heuristica_id="cd3_empowerment_creativity",
            heuristica_nome="Empowerment of Creativity & Feedback",
            categoria="gamificacao",
            cumprida=has_creativity,
            score=1.0 if has_creativity else 0.0,
            evidencias=(
                ["Creative/creation tools found"]
                if has_creativity
                else ["No user creation or customization tools"]
            ),
            recomendacoes=(
                ["Add code editor, content builder, or customization tools"]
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
                try:
                    if soup.select(selector):
                        has_ownership = True
                        break
                except Exception:
                    continue
            if has_ownership:
                break

        return EvaluationResult(
            heuristica_id="cd4_ownership_possession",
            heuristica_nome="Ownership & Possession",
            categoria="gamificacao",
            cumprida=has_ownership,
            score=1.0 if has_ownership else 0.0,
            evidencias=(
                ["Profile/ownership elements found"]
                if has_ownership
                else ["No profile, avatar, or collection elements"]
            ),
            recomendacoes=(
                ["Add user profile, avatar, inventory, or collection showcase"]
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
                try:
                    if soup.select(selector):
                        has_social = True
                        break
                except Exception:
                    continue
            if has_social:
                break

        return EvaluationResult(
            heuristica_id="cd5_social_influence",
            heuristica_nome="Social Influence & Relatedness",
            categoria="gamificacao",
            cumprida=has_social,
            score=1.0 if has_social else 0.0,
            evidencias=(
                ["Social features found"]
                if has_social
                else ["No social or competitive elements"]
            ),
            recomendacoes=(
                ["Add leaderboards, teams, sharing, mentorship, or chat"]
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
                try:
                    if soup.select(selector):
                        has_scarcity = True
                        break
                except Exception:
                    continue
            if not has_scarcity:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 1:
                    has_scarcity = True
            if has_scarcity:
                break

        return EvaluationResult(
            heuristica_id="cd6_scarcity_impatience",
            heuristica_nome="Scarcity & Impatience",
            categoria="gamificacao",
            cumprida=has_scarcity,
            score=1.0 if has_scarcity else 0.0,
            evidencias=(
                ["Scarcity/time-limited elements found"]
                if has_scarcity
                else ["No scarcity or time-limited elements"]
            ),
            recomendacoes=(
                ["Add limited-time events, exclusive content, or countdown timers"]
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
                try:
                    if soup.select(selector):
                        has_curiosity = True
                        break
                except Exception:
                    continue
            if not has_curiosity:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 1:
                    has_curiosity = True
            if has_curiosity:
                break

        return EvaluationResult(
            heuristica_id="cd7_unpredictability",
            heuristica_nome="Unpredictability & Curiosity",
            categoria="gamificacao",
            cumprida=has_curiosity,
            score=1.0 if has_curiosity else 0.0,
            evidencias=(
                ["Random/mystery elements found"]
                if has_curiosity
                else ["No unpredictable or curiosity-driven elements"]
            ),
            recomendacoes=(
                [
                    "Add mystery boxes, random rewards, Easter eggs, or surprise mechanics"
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
                try:
                    if soup.select(selector):
                        has_loss_avoidance = True
                        break
                except Exception:
                    continue
            if not has_loss_avoidance:
                text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
                if len(extract_keywords(text, keywords)) >= 1:
                    has_loss_avoidance = True
            if has_loss_avoidance:
                break

        return EvaluationResult(
            heuristica_id="cd8_loss_avoidance",
            heuristica_nome="Loss & Avoidance",
            categoria="gamificacao",
            cumprida=has_loss_avoidance,
            score=1.0 if has_loss_avoidance else 0.0,
            evidencias=(
                ["Streak/loss avoidance elements found"]
                if has_loss_avoidance
                else ["No streak or loss avoidance mechanics"]
            ),
            recomendacoes=(
                [
                    "Add daily streaks, consecutive day rewards, or status decay mechanics"
                ]
                if not has_loss_avoidance
                else []
            ),
            severidade="media",
        )

    # ===== ADDITIONAL LITERATURE-BASED HEURISTICS =====

    def _check_clear_goals(self, html_files: List) -> Optional[EvaluationResult]:
        """Clear learning/game goals visible to user."""
        has_goals = False
        selectors = [
            _class_selector("goal"),
            _class_selector("objetivo"),
            _class_selector("objective"),
            _class_selector("mission"),
            _class_selector("missao"),
            _class_selector("target"),
            _class_selector("meta"),
            _class_selector("learning-objective"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_goals = True
                        break
                except Exception:
                    continue
            if has_goals:
                break

        return EvaluationResult(
            heuristica_id="g1_clear_goals",
            heuristica_nome="Clear Goals",
            categoria="gamificacao",
            cumprida=has_goals,
            score=1.0 if has_goals else 0.0,
            evidencias=(
                ["Goal/objective elements found"]
                if has_goals
                else ["No explicit goals or objectives"]
            ),
            recomendacoes=(
                ["Add visible learning objectives and game goals"]
                if not has_goals
                else []
            ),
            severidade="alta",
        )

    def _check_immediate_feedback(self, html_files: List) -> Optional[EvaluationResult]:
        """Immediate feedback after user actions."""
        has_feedback = False
        selectors = [
            _class_selector("feedback"),
            _class_selector("toast"),
            _class_selector("notification"),
            _class_selector("alert"),
            _class_selector("message"),
            _class_selector("snackbar"),
            _class_selector("popup"),
            _class_selector("alerta"),
            _class_selector("retorno"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_feedback = True
                        break
                except Exception:
                    continue
            if has_feedback:
                break

        return EvaluationResult(
            heuristica_id="g2_immediate_feedback",
            heuristica_nome="Immediate Feedback",
            categoria="gamificacao",
            cumprida=has_feedback,
            score=1.0 if has_feedback else 0.0,
            evidencias=(
                ["Feedback elements found"]
                if has_feedback
                else ["No immediate feedback mechanisms"]
            ),
            recomendacoes=(
                ["Add toasts, notifications, or inline feedback after actions"]
                if not has_feedback
                else []
            ),
            severidade="alta",
        )

    def _check_visible_progress(self, html_files: List) -> Optional[EvaluationResult]:
        """Visible progress indicators."""
        has_progress = False
        selectors = [
            _class_selector("progress"),
            _class_selector("progresso"),
            _class_selector("completion"),
            _class_selector("conclusao"),
            _class_selector("percentage"),
            _class_selector("percentual"),
            _class_selector("xp-bar"),
            _class_selector("skill-tree"),
            "[data-progress]",
            "[data-progresso]",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_progress = True
                        break
                except Exception:
                    continue
            if has_progress:
                break

        return EvaluationResult(
            heuristica_id="g3_visible_progress",
            heuristica_nome="Visible Progress",
            categoria="gamificacao",
            cumprida=has_progress,
            score=1.0 if has_progress else 0.0,
            evidencias=(
                ["Progress indicators found"]
                if has_progress
                else ["No visible progress indicators"]
            ),
            recomendacoes=(
                ["Add progress bars, completion percentages, or skill trees"]
                if not has_progress
                else []
            ),
            severidade="alta",
        )

    def _check_challenge_balance(self, html_files: List) -> Optional[EvaluationResult]:
        """Challenge-skill balance (flow theory) - difficulty options."""
        has_balance = False
        keywords = [
            "fácil",
            "médio",
            "difícil",
            "easy",
            "medium",
            "hard",
            "iniciante",
            "intermediário",
            "avançado",
            "beginner",
            "intermediate",
            "advanced",
            "adaptativo",
            "adaptive",
            "dinâmico",
            "dynamic",
            "nivel",
            "dificuldade",
            "difficulty",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
            if len(extract_keywords(text, keywords)) >= 2:
                has_balance = True
                break

        return EvaluationResult(
            heuristica_id="g4_challenge_balance",
            heuristica_nome="Challenge-Skill Balance",
            categoria="gamificacao",
            cumprida=has_balance,
            score=1.0 if has_balance else 0.0,
            evidencias=(
                ["Difficulty options found"]
                if has_balance
                else ["No difficulty levels or adaptive challenge"]
            ),
            recomendacoes=(
                ["Add difficulty selection or adaptive difficulty"]
                if not has_balance
                else []
            ),
            severidade="media",
        )

    def _check_personalization(self, html_files: List) -> Optional[EvaluationResult]:
        """Personalization options for user experience."""
        has_personalization = False
        selectors = [
            _class_selector("avatar"),
            _class_selector("theme"),
            _class_selector("tema"),
            _class_selector("settings"),
            _class_selector("configuracoes"),
            _class_selector("preferences"),
            _class_selector("customize"),
            _class_selector("personalizar"),
            _class_selector("skin"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_personalization = True
                        break
                except Exception:
                    continue
            if has_personalization:
                break

        return EvaluationResult(
            heuristica_id="g5_personalization",
            heuristica_nome="Personalization",
            categoria="gamificacao",
            cumprida=has_personalization,
            score=1.0 if has_personalization else 0.0,
            evidencias=(
                ["Personalization options found"]
                if has_personalization
                else ["No personalization options"]
            ),
            recomendacoes=(
                ["Add avatar, theme, or preference customization"]
                if not has_personalization
                else []
            ),
            severidade="baixa",
        )

    def _check_narrative_context(self, html_files: List) -> Optional[EvaluationResult]:
        """Narrative/contextual framing for activities."""
        has_narrative = False
        keywords = [
            "história",
            "narrativa",
            "cenário",
            "personagem",
            "mundo",
            "enredo",
            "story",
            "narrative",
            "scenario",
            "character",
            "world",
            "plot",
            "capítulo",
            "chapter",
            "aventura",
            "adventure",
            "jornada",
            "journey",
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            text = clean_text(soup.get_text(separator=" ", strip=True)).lower()
            if len(extract_keywords(text, keywords)) >= 2:
                has_narrative = True
                break

        return EvaluationResult(
            heuristica_id="g6_narrative_context",
            heuristica_nome="Narrative Context",
            categoria="gamificacao",
            cumprida=has_narrative,
            score=1.0 if has_narrative else 0.0,
            evidencias=(
                ["Narrative elements found"]
                if has_narrative
                else ["No narrative or contextual framing"]
            ),
            recomendacoes=(
                ["Add story, characters, or contextual narrative for activities"]
                if not has_narrative
                else []
            ),
            severidade="media",
        )

    def _check_social_features(self, html_files: List) -> Optional[EvaluationResult]:
        """Social features: collaboration, competition, sharing."""
        has_social = False
        selectors = [
            _class_selector("leaderboard"),
            _class_selector("ranking"),
            _class_selector("team"),
            _class_selector("equipe"),
            _class_selector("group"),
            _class_selector("grupo"),
            _class_selector("collaborate"),
            _class_selector("share"),
            _class_selector("compartilhar"),
            _class_selector("mentor"),
            _class_selector("peer"),
            _class_selector("discussion"),
            _class_selector("forum"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_social = True
                        break
                except Exception:
                    continue
            if has_social:
                break

        return EvaluationResult(
            heuristica_id="g7_social_features",
            heuristica_nome="Social Features",
            categoria="gamificacao",
            cumprida=has_social,
            score=1.0 if has_social else 0.0,
            evidencias=(
                ["Social features found"]
                if has_social
                else ["No collaboration or competition features"]
            ),
            recomendacoes=(
                ["Add leaderboards, teams, sharing, or peer discussion"]
                if not has_social
                else []
            ),
            severidade="alta",
        )

    def _check_reward_variety(self, html_files: List) -> Optional[EvaluationResult]:
        """Variety of reward types (intrinsic/extrinsic, immediate/delayed)."""
        has_variety = False
        reward_types = 0
        selectors_map = {
            "points": [
                _class_selector("points"),
                _class_selector("pontos"),
                _class_selector("xp"),
                _class_selector("score"),
            ],
            "badges": [
                _class_selector("badge"),
                _class_selector("achievement"),
                _class_selector("conquista"),
                _class_selector("medal"),
            ],
            "levels": [
                _class_selector("level"),
                _class_selector("nivel"),
                _class_selector("rank"),
            ],
            "virtual_goods": [
                _class_selector("item"),
                _class_selector("virtual"),
                _class_selector("coin"),
                _class_selector("moeda"),
            ],
            "unlocks": [
                _class_selector("unlock"),
                _class_selector("desbloquear"),
                _class_selector("permission"),
            ],
        }

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for reward_type, selectors in selectors_map.items():
                for selector in selectors:
                    try:
                        if soup.select(selector):
                            reward_types += 1
                            break
                    except Exception:
                        continue
            if reward_types >= 3:
                has_variety = True
                break

        return EvaluationResult(
            heuristica_id="g8_reward_variety",
            heuristica_nome="Reward Variety",
            categoria="gamificacao",
            cumprida=has_variety,
            score=min(reward_types / 3.0, 1.0) if reward_types > 0 else 0.0,
            evidencias=(
                [f"{reward_types} types of rewards found"]
                if reward_types > 0
                else ["No reward systems detected"]
            ),
            recomendacoes=(
                [
                    "Add multiple reward types: points, badges, levels, virtual goods, unlocks"
                ]
                if not has_variety
                else []
            ),
            severidade="media",
        )

    def _check_autonomy_choice(self, html_files: List) -> Optional[EvaluationResult]:
        """User autonomy: meaningful choices in learning path."""
        has_autonomy = False
        selectors = [
            _class_selector("path"),
            _class_selector("trilha"),
            _class_selector("track"),
            _class_selector("choose"),
            _class_selector("escolha"),
            _class_selector("option"),
            _class_selector("opcao"),
            _class_selector("elective"),
            _class_selector("branch"),
            _class_selector("learning-path"),
            _class_selector("curriculum"),
            _class_selector("module"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_autonomy = True
                        break
                except Exception:
                    continue
            if has_autonomy:
                break

        return EvaluationResult(
            heuristica_id="g9_autonomy_choice",
            heuristica_nome="Autonomy & Choice",
            categoria="gamificacao",
            cumprida=has_autonomy,
            score=1.0 if has_autonomy else 0.0,
            evidencias=(
                ["Learning path choices found"]
                if has_autonomy
                else ["No learning path choices or autonomy"]
            ),
            recomendacoes=(
                ["Add multiple learning tracks, elective modules, or branching paths"]
                if not has_autonomy
                else []
            ),
            severidade="media",
        )

    def _check_immediate_reward(self, html_files: List) -> Optional[EvaluationResult]:
        """G10: Immediate Reward Delivery - Instant gratification after user action."""
        has_reward = False
        selectors = [
            _class_selector("reward"),
            _class_selector("recompensa"),
            _class_selector("instant"),
            _class_selector("immediate"),
            _class_selector("pontuacao"),
            _class_selector("pontos"),
            _class_selector("toast"),
            _class_selector("feedback"),
            _class_selector("xp-gain"),
            _class_selector("xp-ganho"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_reward = True
                        break
                except Exception:
                    continue
            if has_reward:
                break

        return EvaluationResult(
            heuristica_id="g10_immediate_reward",
            heuristica_nome="Immediate Reward Delivery",
            categoria="gamificacao",
            cumprida=has_reward,
            score=1.0 if has_reward else 0.0,
            evidencias=(
                ["Immediate reward elements found"]
                if has_reward
                else ["No instant reward mechanisms"]
            ),
            recomendacoes=(
                [
                    "Add instant point gains, toast notifications, or immediate feedback after actions"
                ]
                if not has_reward
                else []
            ),
            severidade="alta",
        )

    def _check_level_progression(self, html_files: List) -> Optional[EvaluationResult]:
        """G11: Level Progression System - Clear level-up mechanics."""
        has_level = False
        selectors = [
            _class_selector("level"),
            _class_selector("nivel"),
            _class_selector("level-up"),
            _class_selector("subir-nivel"),
            _class_selector("rank-up"),
            _class_selector("progression"),
            _class_selector("level-bar"),
            _class_selector("xp-bar"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_level = True
                        break
                except Exception:
                    continue
            if has_level:
                break

        return EvaluationResult(
            heuristica_id="g11_level_progression",
            heuristica_nome="Level Progression System",
            categoria="gamificacao",
            cumprida=has_level,
            score=1.0 if has_level else 0.0,
            evidencias=(
                ["Level progression elements found"]
                if has_level
                else ["No level or rank progression system"]
            ),
            recomendacoes=(
                ["Add level-up indicators, XP bars, or rank progression tracking"]
                if not has_level
                else []
            ),
            severidade="alta",
        )

    def _check_achievement_badge(self, html_files: List) -> Optional[EvaluationResult]:
        """G12: Achievement Badge System - Visible badge collection."""
        has_badge = False
        selectors = [
            _class_selector("badge"),
            _class_selector("conquista"),
            _class_selector("achievement"),
            _class_selector("medalha"),
            _class_selector("trofeu"),
            _class_selector("trophy"),
            _class_selector("badge-collection"),
            _class_selector("collection"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_badge = True
                        break
                except Exception:
                    continue
            if has_badge:
                break

        return EvaluationResult(
            heuristica_id="g12_achievement_badge",
            heuristica_nome="Achievement Badge System",
            categoria="gamificacao",
            cumprida=has_badge,
            score=1.0 if has_badge else 0.0,
            evidencias=(
                ["Badge/achievement elements found"]
                if has_badge
                else ["No badge or achievement collection system"]
            ),
            recomendacoes=(
                ["Add achievement badges, trophies, or visible badge collection"]
                if not has_badge
                else []
            ),
            severidade="media",
        )

    def _check_competitive_leaderboard(
        self, html_files: List
    ) -> Optional[EvaluationResult]:
        """G13: Competitive Leaderboard - Ranking against peers."""
        has_leaderboard = False
        selectors = [
            _class_selector("leaderboard"),
            _class_selector("ranking"),
            _class_selector("rank"),
            _class_selector("top-10"),
            _class_selector("classificacao"),
            _class_selector("melhores"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_leaderboard = True
                        break
                except Exception:
                    continue
            if has_leaderboard:
                break

        return EvaluationResult(
            heuristica_id="g13_competitive_leaderboard",
            heuristica_nome="Competitive Leaderboard",
            categoria="gamificacao",
            cumprida=has_leaderboard,
            score=1.0 if has_leaderboard else 0.0,
            evidencias=(
                ["Leaderboard elements found"]
                if has_leaderboard
                else ["No competitive leaderboard or ranking"]
            ),
            recomendacoes=(
                ["Add leaderboards, top player rankings, or competitive positioning"]
                if not has_leaderboard
                else []
            ),
            severidade="alta",
        )

    def _check_mastery_path(self, html_files: List) -> Optional[EvaluationResult]:
        """G14: Mastery Path / Skill Tree - Visual skill progression."""
        has_mastery = False
        selectors = [
            _class_selector("skill-tree"),
            _class_selector("arvore-habilidade"),
            _class_selector("mastery"),
            _class_selector("maestria"),
            _class_selector("skill-path"),
            _class_selector("trilha-habilidade"),
            _class_selector("skill-map"),
            _class_selector("progress-map"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_mastery = True
                        break
                except Exception:
                    continue
            if has_mastery:
                break

        return EvaluationResult(
            heuristica_id="g14_mastery_path",
            heuristica_nome="Mastery Path / Skill Tree",
            categoria="gamificacao",
            cumprida=has_mastery,
            score=1.0 if has_mastery else 0.0,
            evidencias=(
                ["Skill tree or mastery path elements found"]
                if has_mastery
                else ["No skill tree or mastery progression"]
            ),
            recomendacoes=(
                ["Add skill trees, mastery paths, or visual skill progression maps"]
                if not has_mastery
                else []
            ),
            severidade="media",
        )

    def _check_streak_maintenance(self, html_files: List) -> Optional[EvaluationResult]:
        """G15: Streak Maintenance - Consecutive day engagement / habit formation."""
        has_streak = False
        selectors = [
            _class_selector("streak"),
            _class_selector("sequencia"),
            _class_selector("consecutive"),
            _class_selector("consecutivo"),
            _class_selector("daily-streak"),
            _class_selector("habit"),
            _class_selector("habito"),
            _class_selector("dia-consecutivo"),
        ]

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for selector in selectors:
                try:
                    if soup.select(selector):
                        has_streak = True
                        break
                except Exception:
                    continue
            if has_streak:
                break

        return EvaluationResult(
            heuristica_id="g15_streak_maintenance",
            heuristica_nome="Streak Maintenance",
            categoria="gamificacao",
            cumprida=has_streak,
            score=1.0 if has_streak else 0.0,
            evidencias=(
                ["Streak/consecutive day elements found"]
                if has_streak
                else ["No streak or consecutive day mechanics"]
            ),
            recomendacoes=(
                [
                    "Add daily streaks, consecutive day counters, or habit formation mechanics"
                ]
                if not has_streak
                else []
            ),
            severidade="media",
        )
