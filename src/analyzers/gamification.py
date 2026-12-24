"""Gamification heuristics analyzer.

G1-G10 follow the gamificacao section of src/config/heuristics.yaml
(docs/heuristicas.md). The Octalysis core drives (CD1-CD8) and the extra
literature checks G11-G15 are kept after them.
"""

import re
import unicodedata
from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper
from src.utils.validators import extract_keywords, clean_text


def _class_selector(word: str) -> str:
    """Creates a CSS selector that matches elements whose class contains the word."""
    return f'[class*="{word}"], [id*="{word}"]'


def _normalize(texto: str) -> str:
    """Strip accents and case-fold the text."""
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).casefold()


def _whole_word(word: str) -> "re.Pattern[str]":
    """Pattern for the word not glued to other letters or digits."""
    return re.compile(rf"(?<![a-z0-9]){re.escape(_normalize(word))}(?![a-z0-9])")


class GamificationAnalyzer:
    """Analyzes gamification heuristics based on Octalysis Framework and HCI literature."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Runs all gamification checks."""
        results: List[Optional[EvaluationResult]] = []

        # G1-G10: gamification heuristics from heuristics.yaml
        results.append(self._check_g1_clear_objectives(html_files))
        results.append(self._check_g2_immediate_feedback(html_files))
        results.append(self._check_g3_visible_progression(html_files))
        results.append(self._check_g4_positive_reinforcement(html_files))
        results.append(self._check_g5_coherent_narrative(html_files))
        results.append(self._check_g6_clear_mechanics(html_files))
        results.append(self._check_g7_challenge_balance(html_files))
        results.append(self._check_g8_user_autonomy(html_files))
        results.append(self._check_g9_social_elements(html_files))
        results.append(self._check_g10_personalization(html_files))

        # Octalysis Core Drives
        results.append(self._check_epic_meaning_calling(html_files))  # CD1
        results.append(self._check_development_accomplishment(html_files))  # CD2
        results.append(self._check_empowerment_creativity(html_files))  # CD3
        results.append(self._check_ownership_possession(html_files))  # CD4
        results.append(self._check_social_influence_relatedness(html_files))  # CD5
        results.append(self._check_scarcity_impatience(html_files))  # CD6
        results.append(self._check_unpredictability_curiosity(html_files))  # CD7
        results.append(self._check_loss_avoidance(html_files))  # CD8

        # Additional gamification heuristics from literature (G11-G15)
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

    # ===== G1-G10: GAMIFICATION HEURISTICS FROM heuristics.yaml =====

    def _find_selectors(
        self,
        html_files: List,
        seletores: List[str],
        palavras: List[str],
        palavras_inteiras: List[str],
    ) -> List[str]:
        """Return evidence for the selectors and class/id words found.

        `palavras` match anywhere inside a class or id; `palavras_inteiras`
        only as a whole word (``meta-diaria`` counts, ``metadata`` does not).
        """
        padroes = [(p, _whole_word(p)) for p in palavras_inteiras]
        evidencias = []
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores:
                if soup.select(seletor):
                    evidencias.append(f"Encontrado '{seletor}' em {file_path.name}")
            for palavra in palavras:
                if soup.select(_class_selector(palavra)):
                    evidencias.append(
                        f"Encontrada classe/id contendo '{palavra}' em {file_path.name}"
                    )
            if not padroes:
                continue
            nomes: List[str] = []
            for tag in soup.select("[class], [id]"):
                nomes.extend(tag.get("class") or [])
                nomes.append(str(tag.get("id") or ""))
            nomes_norm = [_normalize(n) for n in nomes if n]
            for palavra, padrao in padroes:
                if any(padrao.search(n) for n in nomes_norm):
                    evidencias.append(
                        f"Encontrada classe/id com a palavra '{palavra}' "
                        f"em {file_path.name}"
                    )
        return evidencias

    def _find_keywords(
        self,
        html_files: List,
        keywords: List[str],
        minimo: int,
        palavra_inteira: bool = False,
    ) -> List[str]:
        """Return evidence for files whose visible text has `minimo` keywords.

        With `palavra_inteira`, keywords match only as whole words of the
        accent-stripped, case-folded text; otherwise as substrings.
        """
        padroes = [(k, _whole_word(k)) for k in keywords]
        evidencias = []
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            texto = clean_text(self.scraper.extract_text_content(soup))
            if palavra_inteira:
                texto_norm = _normalize(texto)
                encontradas = [k for k, p in padroes if p.search(texto_norm)]
            else:
                encontradas = extract_keywords(texto.lower(), keywords)
            if len(encontradas) >= minimo:
                evidencias.append(
                    f"Termos encontrados em {file_path.name}: "
                    f"{', '.join(encontradas)}"
                )
        return evidencias

    def _yaml_result(
        self,
        html_files: List,
        heuristica_id: str,
        heuristica_nome: str,
        severidade: str,
        seletores_yaml: str,
        recomendacoes: List[str],
        palavras: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None,
        minimo_keywords: int = 1,
        seletores_extras: Optional[List[str]] = None,
        palavras_inteiras: Optional[List[str]] = None,
        keywords_palavra_inteira: bool = False,
    ) -> EvaluationResult:
        """Binary result for a G1-G10 heuristic.

        Met when any `seletor_css` selector from heuristics.yaml, any legacy
        class/id word, or (when given) enough keywords in the visible text are
        found in the HTML files. `seletores_extras` are CSS selectors checked
        besides the YAML ones.
        """
        seletores = [s.strip() for s in seletores_yaml.split(",")]
        evidencias = self._find_selectors(
            html_files,
            seletores + (seletores_extras or []),
            palavras or [],
            palavras_inteiras or [],
        )
        if keywords:
            evidencias += self._find_keywords(
                html_files, keywords, minimo_keywords, keywords_palavra_inteira
            )
        cumprida = bool(evidencias)
        return EvaluationResult(
            heuristica_id=heuristica_id,
            heuristica_nome=heuristica_nome,
            categoria="gamificacao",
            cumprida=cumprida,
            score=1.0 if cumprida else 0.0,
            evidencias=(
                evidencias
                if cumprida
                else [f"Nenhum elemento ({', '.join(seletores)}) encontrado"]
            ),
            recomendacoes=[] if cumprida else recomendacoes,
            severidade=severidade,
        )

    def _check_g1_clear_objectives(self, html_files: List) -> EvaluationResult:
        """G1: Game and learning objectives are clearly defined and communicated."""
        return self._yaml_result(
            html_files,
            "g1_clareza_objetivos",
            "Clareza de objetivos",
            "alta",
            "[data-objetivo], .objective, .goal, .missao, .objetivo",
            [
                "Exibir os objetivos de aprendizagem e as metas do jogo em "
                "destaque (ex.: .objetivo, .missao, [data-objetivo])"
            ],
            palavras=[
                "goal",
                "objetivo",
                "objective",
                "mission",
                "missao",
                "target",
                "learning-objective",
            ],
            palavras_inteiras=["meta"],
        )

    def _check_g2_immediate_feedback(self, html_files: List) -> EvaluationResult:
        """G2: The user receives immediate feedback on their actions."""
        return self._yaml_result(
            html_files,
            "g2_feedback_imediato",
            "Feedback imediato",
            "alta",
            ".feedback, .toast, .notification, [data-feedback], .alert, .message",
            [
                "Dar feedback imediato após cada ação com mensagens, toasts ou "
                "notificações (ex.: .feedback, .toast, [data-feedback])"
            ],
            palavras=[
                "feedback",
                "toast",
                "notification",
                "alert",
                "message",
                "snackbar",
                "popup",
                "alerta",
                "retorno",
            ],
        )

    def _check_g3_visible_progression(self, html_files: List) -> EvaluationResult:
        """G3: Visible progression elements (levels, badges, progress bars)."""
        return self._yaml_result(
            html_files,
            "g3_progressao_visivel",
            "Progressão visível",
            "alta",
            ".progress-bar, .level, .badge, .xp, [data-nivel], [data-pontos]",
            [
                "Mostrar a progressão do usuário com barras de progresso, níveis, "
                "badges ou XP (ex.: .progress-bar, .level, [data-nivel])"
            ],
            palavras=[
                "progress",
                "progresso",
                "completion",
                "conclusao",
                "percentage",
                "percentual",
                "xp-bar",
                "skill-tree",
            ],
            seletores_extras=["[data-progress]", "[data-progresso]"],
        )

    def _check_g4_positive_reinforcement(self, html_files: List) -> EvaluationResult:
        """G4: Rewards are delivered for desired learning behaviours."""
        return self._yaml_result(
            html_files,
            "g4_reforco_positivo",
            "Reforço positivo",
            "media",
            ".recompensa, .conquista, .badge-ganho, [data-recompensa]",
            [
                "Entregar recompensas (pontos, conquistas, desbloqueios) logo após "
                "comportamentos de aprendizagem desejados (ex.: .recompensa, "
                ".conquista, [data-recompensa])"
            ],
            palavras=[
                "reward",
                "recompensa",
                "achievement",
                "conquista",
                "medal",
                "medalha",
                "xp-gain",
                "xp-ganho",
                "unlock",
                "desbloque",
            ],
        )

    def _check_g5_coherent_narrative(self, html_files: List) -> EvaluationResult:
        """G5: A story or narrative context ties the game mechanics together."""
        return self._yaml_result(
            html_files,
            "g5_narrativa_coerente",
            "Narrativa coerente",
            "media",
            ".historia, .narrativa, .enredo, .lore",
            [
                "Criar uma narrativa (história, personagens, capítulos) que dê "
                "sentido às atividades e mecânicas (ex.: .historia, .narrativa)"
            ],
            keywords=[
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
            ],
            minimo_keywords=2,
        )

    def _check_g6_clear_mechanics(self, html_files: List) -> EvaluationResult:
        """G6: Game rules are transparent and understandable."""
        return self._yaml_result(
            html_files,
            "g6_clareza_mecanicas",
            "Clareza de mecânicas",
            "media",
            ".regras, .como-jogar, .tutorial, [data-regras]",
            [
                "Explicar as regras do jogo (como ganhar pontos, subir de nível e "
                "desbloquear conteúdo) em uma seção 'Como jogar' ou tutorial "
                "(ex.: .regras, .como-jogar, [data-regras])"
            ],
            palavras=[
                "regras",
                "rules",
                "como-jogar",
                "how-to-play",
                "tutorial",
            ],
            keywords=[
                "como jogar",
                "regras do jogo",
                "como ganhar",
                "como pontuar",
                "how to play",
                "game rules",
            ],
        )

    def _check_g7_challenge_balance(self, html_files: List) -> EvaluationResult:
        """G7: Challenge level matches the user's skills (flow)."""
        return self._yaml_result(
            html_files,
            "g7_equilibrio_desafio",
            "Equilíbrio de desafio",
            "alta",
            ".dificuldade, .nivel-dificuldade, [data-dificuldade]",
            [
                "Oferecer níveis de dificuldade ou desafio adaptativo alinhado à "
                "habilidade do usuário (ex.: .dificuldade, [data-dificuldade])"
            ],
            keywords=[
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
            ],
            minimo_keywords=2,
            keywords_palavra_inteira=True,
        )

    def _check_g8_user_autonomy(self, html_files: List) -> EvaluationResult:
        """G8: The user controls choices and the learning path."""
        return self._yaml_result(
            html_files,
            "g8_autonomia_usuario",
            "Autonomia do usuário",
            "media",
            "[data-escolha], .caminho, .opcao",
            [
                "Permitir que o usuário escolha trilhas, módulos ou caminhos de "
                "aprendizagem (ex.: [data-escolha], .caminho, .opcao)"
            ],
            palavras=[
                "path",
                "trilha",
                "track",
                "choose",
                "escolha",
                "option",
                "opcao",
                "elective",
                "branch",
                "learning-path",
                "curriculum",
                "module",
            ],
        )

    def _check_g9_social_elements(self, html_files: List) -> EvaluationResult:
        """G9: Comparison, cooperation or competition with peers."""
        return self._yaml_result(
            html_files,
            "g9_elementos_sociais",
            "Elementos sociais",
            "baixa",
            ".ranking, .leaderboard, .social, .compartilhar",
            [
                "Adicionar ranking, equipes, compartilhamento ou discussão entre "
                "pares (ex.: .ranking, .leaderboard, .compartilhar)"
            ],
            palavras=[
                "leaderboard",
                "ranking",
                "team",
                "equipe",
                "group",
                "grupo",
                "collaborate",
                "share",
                "compartilhar",
                "mentor",
                "peer",
                "discussion",
                "forum",
            ],
        )

    def _check_g10_personalization(self, html_files: List) -> EvaluationResult:
        """G10: The user can personalize avatar, theme or game preferences."""
        return self._yaml_result(
            html_files,
            "g10_personalizacao",
            "Personalização",
            "baixa",
            "[data-avatar], .avatar, .tema, .configuracao, .preferencia",
            [
                "Permitir personalizar avatar, tema ou preferências de jogo "
                "(ex.: .avatar, .tema, .preferencia)"
            ],
            palavras=[
                "avatar",
                "theme",
                "tema",
                "settings",
                "configuracoes",
                "preferences",
                "customize",
                "personalizar",
                "skin",
            ],
        )

    # ===== ADDITIONAL LITERATURE-BASED HEURISTICS (G11-G15) =====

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
