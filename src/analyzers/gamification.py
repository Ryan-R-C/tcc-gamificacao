"""Gamification heuristics analyzer.

G1-G10 follow the gamificacao section of src/config/heuristics.yaml
(docs/heuristicas.md). The Octalysis core drives (CD1-CD8) and the extra
literature checks G11-G15 are kept after them.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional

from src.analyzers.common import Heuristica, binary_result, find_selectors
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


@dataclass(frozen=True)
class Busca:
    """Extra evidence a G1-G10 check looks for besides the YAML selectors.

    `palavras` match anywhere inside a class or id, `palavras_inteiras` only
    as a whole word; `keywords` are searched in the visible text and count
    when at least `minimo_keywords` are found.
    """

    palavras: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    minimo_keywords: int = 1
    seletores_extras: List[str] = field(default_factory=list)
    palavras_inteiras: List[str] = field(default_factory=list)
    keywords_palavra_inteira: bool = False


def _seletores(seletor_css: str) -> List[str]:
    """Split the comma-separated `seletor_css` of heuristics.yaml."""
    return [s.strip() for s in seletor_css.split(",")]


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
            evidencias += find_selectors(self.scraper, [file_path], seletores)
            soup = self.scraper.parse_html(file_path)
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
        self, html_files: List, heuristica: Heuristica, busca: "Busca"
    ) -> EvaluationResult:
        """Binary result for a G1-G10 heuristic.

        Met when any `seletor_css` selector from heuristics.yaml, any legacy
        class/id word, or (when given) enough keywords in the visible text are
        found in the HTML files. `busca.seletores_extras` are CSS selectors
        checked besides the YAML ones.
        """
        evidencias = self._find_selectors(
            html_files,
            heuristica.seletores + busca.seletores_extras,
            busca.palavras,
            busca.palavras_inteiras,
        )
        if busca.keywords:
            evidencias += self._find_keywords(
                html_files,
                busca.keywords,
                busca.minimo_keywords,
                busca.keywords_palavra_inteira,
            )
        return binary_result(heuristica, evidencias)

    def _check_g1_clear_objectives(self, html_files: List) -> EvaluationResult:
        """G1: Game and learning objectives are clearly defined and communicated."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g1_clareza_objetivos",
                "Clareza de objetivos",
                "gamificacao",
                "alta",
                _seletores("[data-objetivo], .objective, .goal, .missao, .objetivo"),
                [
                    "Exibir os objetivos de aprendizagem e as metas do jogo em "
                    "destaque (ex.: .objetivo, .missao, [data-objetivo])"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g2_immediate_feedback(self, html_files: List) -> EvaluationResult:
        """G2: The user receives immediate feedback on their actions."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g2_feedback_imediato",
                "Feedback imediato",
                "gamificacao",
                "alta",
                _seletores(
                    ".feedback, .toast, .notification, [data-feedback], .alert, .message"
                ),
                [
                    "Dar feedback imediato após cada ação com mensagens, toasts ou "
                    "notificações (ex.: .feedback, .toast, [data-feedback])"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g3_visible_progression(self, html_files: List) -> EvaluationResult:
        """G3: Visible progression elements (levels, badges, progress bars)."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g3_progressao_visivel",
                "Progressão visível",
                "gamificacao",
                "alta",
                _seletores(
                    ".progress-bar, .level, .badge, .xp, [data-nivel], [data-pontos]"
                ),
                [
                    "Mostrar a progressão do usuário com barras de progresso, níveis, "
                    "badges ou XP (ex.: .progress-bar, .level, [data-nivel])"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g4_positive_reinforcement(self, html_files: List) -> EvaluationResult:
        """G4: Rewards are delivered for desired learning behaviours."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g4_reforco_positivo",
                "Reforço positivo",
                "gamificacao",
                "media",
                _seletores(".recompensa, .conquista, .badge-ganho, [data-recompensa]"),
                [
                    "Entregar recompensas (pontos, conquistas, desbloqueios) logo após "
                    "comportamentos de aprendizagem desejados (ex.: .recompensa, "
                    ".conquista, [data-recompensa])"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g5_coherent_narrative(self, html_files: List) -> EvaluationResult:
        """G5: A story or narrative context ties the game mechanics together."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g5_narrativa_coerente",
                "Narrativa coerente",
                "gamificacao",
                "media",
                _seletores(".historia, .narrativa, .enredo, .lore"),
                [
                    "Criar uma narrativa (história, personagens, capítulos) que dê "
                    "sentido às atividades e mecânicas (ex.: .historia, .narrativa)"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g6_clear_mechanics(self, html_files: List) -> EvaluationResult:
        """G6: Game rules are transparent and understandable."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g6_clareza_mecanicas",
                "Clareza de mecânicas",
                "gamificacao",
                "media",
                _seletores(".regras, .como-jogar, .tutorial, [data-regras]"),
                [
                    "Explicar as regras do jogo (como ganhar pontos, subir de nível e "
                    "desbloquear conteúdo) em uma seção 'Como jogar' ou tutorial "
                    "(ex.: .regras, .como-jogar, [data-regras])"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g7_challenge_balance(self, html_files: List) -> EvaluationResult:
        """G7: Challenge level matches the user's skills (flow)."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g7_equilibrio_desafio",
                "Equilíbrio de desafio",
                "gamificacao",
                "alta",
                _seletores(".dificuldade, .nivel-dificuldade, [data-dificuldade]"),
                [
                    "Oferecer níveis de dificuldade ou desafio adaptativo alinhado à "
                    "habilidade do usuário (ex.: .dificuldade, [data-dificuldade])"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g8_user_autonomy(self, html_files: List) -> EvaluationResult:
        """G8: The user controls choices and the learning path."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g8_autonomia_usuario",
                "Autonomia do usuário",
                "gamificacao",
                "media",
                _seletores("[data-escolha], .caminho, .opcao"),
                [
                    "Permitir que o usuário escolha trilhas, módulos ou caminhos de "
                    "aprendizagem (ex.: [data-escolha], .caminho, .opcao)"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g9_social_elements(self, html_files: List) -> EvaluationResult:
        """G9: Comparison, cooperation or competition with peers."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g9_elementos_sociais",
                "Elementos sociais",
                "gamificacao",
                "baixa",
                _seletores(".ranking, .leaderboard, .social, .compartilhar"),
                [
                    "Adicionar ranking, equipes, compartilhamento ou discussão entre "
                    "pares (ex.: .ranking, .leaderboard, .compartilhar)"
                ],
            ),
            Busca(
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
            ),
        )

    def _check_g10_personalization(self, html_files: List) -> EvaluationResult:
        """G10: The user can personalize avatar, theme or game preferences."""
        return self._yaml_result(
            html_files,
            Heuristica(
                "g10_personalizacao",
                "Personalização",
                "gamificacao",
                "baixa",
                _seletores(
                    "[data-avatar], .avatar, .tema, .configuracao, .preferencia"
                ),
                [
                    "Permitir personalizar avatar, tema ou preferências de jogo "
                    "(ex.: .avatar, .tema, .preferencia)"
                ],
            ),
            Busca(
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
            ),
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
                if soup.select(selector):
                    has_level = True
                    break
            if has_level:
                break

        return EvaluationResult(
            heuristica_id="g11_level_progression",
            heuristica_nome="Sistema de progressão por níveis",
            categoria="gamificacao",
            cumprida=has_level,
            score=1.0 if has_level else 0.0,
            evidencias=(
                ["Elementos de progressão por níveis encontrados"]
                if has_level
                else ["Nenhum sistema de progressão por nível ou patente"]
            ),
            recomendacoes=(
                [
                    "Adicionar indicadores de subida de nível, barras de XP ou acompanhamento de "
                    "progressão"
                ]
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
                if soup.select(selector):
                    has_badge = True
                    break
            if has_badge:
                break

        return EvaluationResult(
            heuristica_id="g12_achievement_badge",
            heuristica_nome="Sistema de conquistas (badges)",
            categoria="gamificacao",
            cumprida=has_badge,
            score=1.0 if has_badge else 0.0,
            evidencias=(
                ["Elementos de badge ou conquista encontrados"]
                if has_badge
                else ["Nenhum sistema de coleção de badges ou conquistas"]
            ),
            recomendacoes=(
                ["Adicionar badges de conquista, troféus ou coleção visível de badges"]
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
                if soup.select(selector):
                    has_leaderboard = True
                    break
            if has_leaderboard:
                break

        return EvaluationResult(
            heuristica_id="g13_competitive_leaderboard",
            heuristica_nome="Ranking competitivo",
            categoria="gamificacao",
            cumprida=has_leaderboard,
            score=1.0 if has_leaderboard else 0.0,
            evidencias=(
                ["Elementos de ranking encontrados"]
                if has_leaderboard
                else ["Nenhum ranking ou placar competitivo"]
            ),
            recomendacoes=(
                [
                    "Adicionar rankings, lista dos melhores estudantes ou posição competitiva"
                ]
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
                if soup.select(selector):
                    has_mastery = True
                    break
            if has_mastery:
                break

        return EvaluationResult(
            heuristica_id="g14_mastery_path",
            heuristica_nome="Trilha de maestria (árvore de habilidades)",
            categoria="gamificacao",
            cumprida=has_mastery,
            score=1.0 if has_mastery else 0.0,
            evidencias=(
                ["Elementos de árvore de habilidades ou trilha de maestria encontrados"]
                if has_mastery
                else ["Nenhuma árvore de habilidades ou progressão de maestria"]
            ),
            recomendacoes=(
                [
                    "Adicionar árvores de habilidades, trilhas de maestria ou mapas visuais de "
                    "progressão"
                ]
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
                if soup.select(selector):
                    has_streak = True
                    break
            if has_streak:
                break

        return EvaluationResult(
            heuristica_id="g15_streak_maintenance",
            heuristica_nome="Manutenção de sequência (streak)",
            categoria="gamificacao",
            cumprida=has_streak,
            score=1.0 if has_streak else 0.0,
            evidencias=(
                ["Elementos de sequência de dias consecutivos encontrados"]
                if has_streak
                else ["Nenhuma mecânica de sequência de dias consecutivos"]
            ),
            recomendacoes=(
                [
                    "Adicionar sequências diárias, contadores de dias consecutivos ou mecânicas "
                    "de formação de hábito"
                ]
                if not has_streak
                else []
            ),
            severidade="media",
        )
