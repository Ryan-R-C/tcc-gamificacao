"""Analisador de heurísticas de usabilidade (Nielsen)."""

import re
import unicodedata
from typing import List, Optional
from bs4 import BeautifulSoup

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper


class UsabilityAnalyzer:
    """Analisador das 10 heurísticas de usabilidade de Nielsen (H1 a H10).

    IDs, nomes e severidades seguem as entradas ``usabilidade`` de
    ``src/config/heuristics.yaml``.
    """

    # H2: termos familiares ao estudante (comparados sem acento e sem caixa)
    PALAVRAS_CHAVE_H2 = ["nível", "pontos", "badge", "ranking", "missão", "desafio"]
    MIN_PALAVRAS_H2 = 2

    SELETORES_H3 = ["[data-cancel]", ".btn-cancel", ".btn-voltar", ".close"]
    # H3: palavras de saída; um button/a cujo texto visível (sem acento e sem
    # caixa) seja uma delas ou comece com ela também cumpre a heurística
    TEXTOS_SAIDA_H3 = ["cancelar", "voltar", "fechar", "sair"]
    SELETORES_H7 = ["[data-shortcut]", ".shortcut", "[accesskey]"]
    # H9: seletores do heuristics.yaml + [role=alert], que anuncia mensagens
    # urgentes (erros) a leitores de tela. [aria-live] fica de fora: também
    # marca contadores de pontos e placares, o que daria falso positivo.
    SELETORES_H9 = [".error", ".alert-error", "[data-erro]", "[role=alert]"]
    SELETORES_H10 = [".ajuda", ".tutorial", ".guide", ".help", "[data-tutorial]"]

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Executa todas as verificações de usabilidade."""
        results = []

        # H1: Visibilidade do estado do sistema
        results.append(self._check_visibility_of_system_status(html_files))

        # H2: Correspondência entre sistema e mundo real
        results.append(self._check_match_real_world(html_files))

        # H3: Controle e liberdade do usuário
        results.append(self._check_user_control_freedom(html_files))

        # H4: Consistência e padrões
        results.append(self._check_consistency(html_files))

        # H5: Prevenção de erros
        results.append(self._check_error_prevention(html_files))

        # H6: Reconhecimento em vez de recordação
        results.append(self._check_recognition_over_recall(html_files))

        # H7: Flexibilidade e eficiência de uso
        results.append(self._check_flexibility_efficiency(html_files))

        # H8: Estética e design minimalista
        results.append(self._check_minimalist_design(html_files))

        # H9: Ajuda para reconhecer, diagnosticar e recuperar erros
        results.append(self._check_error_recovery(html_files))

        # H10: Ajuda e documentação
        results.append(self._check_help_documentation(html_files))

        return [r for r in results if r is not None]

    def _check_visibility_of_system_status(self, html_files: List) -> Optional[EvaluationResult]:
        """H1: Verifica se há indicadores de progresso/estado do sistema."""
        tem_progresso = False
        evidencias = []

        seletores_progresso = [
            "[data-progress]", ".progress-bar", ".level-indicator",
            ".xp-bar", ".status", ".notification", ".feedback"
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
            evidencias=evidencias if evidencias else ["Nenhum indicador de progresso encontrado"],
            recomendacoes=["Adicionar barras de progresso, notificações ou indicadores de status"] if not tem_progresso else [],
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
            evidencias=["Elementos de navegação encontrados"] if tem_navegacao else ["Nenhum elemento de navegação consistente encontrado"],
            recomendacoes=["Adicionar menu de navegação consistente entre páginas"] if not tem_navegacao else [],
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
                    if any(inp.has_attr(a) for a in ("required", "pattern", "min", "max")):
                        tem_validacao = True
                        break

        return EvaluationResult(
            heuristica_id="h5_prevencao_erros",
            heuristica_nome="Prevenção de erros",
            categoria="usabilidade",
            cumprida=tem_validacao,
            score=1.0 if tem_validacao else 0.0,
            evidencias=["Campos com validação encontrados"] if tem_validacao else ["Nenhuma validação de entrada encontrada"],
            recomendacoes=["Adicionar atributos required, pattern, min/max aos campos de formulário"] if not tem_validacao else [],
            severidade="media",
        )

    def _check_recognition_over_recall(self, html_files: List) -> Optional[EvaluationResult]:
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
            evidencias=["Elementos com rótulos visíveis encontrados"] if tem_labels_visiveis else ["Elementos interativos sem rótulos visíveis"],
            recomendacoes=["Adicionar texto visível ou aria-label a botões e links"] if not tem_labels_visiveis else [],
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
            evidencias=[f"{total_inline_styles} elementos com estilo inline encontrados"],
            recomendacoes=["Mover estilos inline para arquivos CSS externos"] if not cumprida else [],
            severidade="baixa",
        )

    @staticmethod
    def _normalize(texto: str) -> str:
        """Remove acentos e converte para minúsculas."""
        decomposto = unicodedata.normalize("NFKD", texto)
        return "".join(c for c in decomposto if not unicodedata.combining(c)).casefold()

    def _find_selectors(self, html_files: List, seletores: List[str]) -> List[str]:
        """Retorna evidências dos seletores CSS encontrados nos arquivos HTML."""
        evidencias = []
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for seletor in seletores:
                if soup.select(seletor):
                    evidencias.append(f"Encontrado '{seletor}' em {file_path.name}")
        return evidencias

    def _selector_result(
        self,
        html_files: List,
        seletores: List[str],
        heuristica_id: str,
        heuristica_nome: str,
        severidade: str,
        recomendacoes: List[str],
    ) -> EvaluationResult:
        """Resultado binário: cumprida se algum seletor for encontrado."""
        evidencias = self._find_selectors(html_files, seletores)
        cumprida = bool(evidencias)
        return EvaluationResult(
            heuristica_id=heuristica_id,
            heuristica_nome=heuristica_nome,
            categoria="usabilidade",
            cumprida=cumprida,
            score=1.0 if cumprida else 0.0,
            evidencias=evidencias if cumprida else [f"Nenhum elemento ({', '.join(seletores)}) encontrado"],
            recomendacoes=[] if cumprida else recomendacoes,
            severidade=severidade,
        )

    def _check_match_real_world(self, html_files: List) -> Optional[EvaluationResult]:
        """H2: Verifica se a interface usa termos familiares (nível, pontos, missão...)."""
        encontradas = {}
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            texto = self._normalize(self.scraper.extract_text_content(soup))
            for palavra in self.PALAVRAS_CHAVE_H2:
                if palavra in encontradas:
                    continue
                if re.search(rf"\b{re.escape(self._normalize(palavra))}\b", texto):
                    encontradas[palavra] = file_path.name

        total = len(encontradas)
        cumprida = total >= self.MIN_PALAVRAS_H2
        evidencias = [f"Termo '{p}' encontrado em {arq}" for p, arq in encontradas.items()]

        return EvaluationResult(
            heuristica_id="h2_correspondencia_mundo_real",
            heuristica_nome="Correspondência entre sistema e mundo real",
            categoria="usabilidade",
            cumprida=cumprida,
            score=min(1.0, total / self.MIN_PALAVRAS_H2),
            evidencias=evidencias if evidencias else ["Nenhum termo familiar de gamificação encontrado no texto"],
            recomendacoes=[
                "Usar termos familiares ao estudante (nível, pontos, missão, desafio, ranking) "
                f"em vez de jargão técnico; encontrados {total} de {len(self.PALAVRAS_CHAVE_H2)}"
            ] if not cumprida else [],
            severidade="media",
        )

    def _check_user_control_freedom(self, html_files: List) -> Optional[EvaluationResult]:
        """H3: Verifica se há saídas de emergência (cancelar, voltar, fechar).

        Aceita os seletores de SELETORES_H3 ou um ``button``/``a`` cujo texto
        visível seja ou comece com cancelar, voltar, fechar ou sair.
        """
        resultado = self._selector_result(
            html_files,
            self.SELETORES_H3,
            "h3_controle_liberdade",
            "Controle e liberdade do usuário",
            "media",
            ["Adicionar botões de cancelar, voltar ou fechar (ex.: .btn-cancel, .btn-voltar, [data-cancel])"],
        )
        padrao = re.compile(rf"^(?:{'|'.join(self.TEXTOS_SAIDA_H3)})\b")
        evidencias_texto = []
        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for el in soup.find_all(["button", "a"]):
                texto = self._normalize(el.get_text(" ", strip=True))
                if padrao.match(texto):
                    evidencias_texto.append(
                        f"Encontrado <{el.name}> '{el.get_text(' ', strip=True)}' em {file_path.name}"
                    )
                    break
        if evidencias_texto:
            if not resultado.cumprida:
                resultado.evidencias = []
            resultado.evidencias.extend(evidencias_texto)
            resultado.cumprida = True
            resultado.score = 1.0
            resultado.recomendacoes = []
        return resultado

    def _check_flexibility_efficiency(self, html_files: List) -> Optional[EvaluationResult]:
        """H7: Verifica se há aceleradores (atalhos de teclado) para usuários experientes."""
        return self._selector_result(
            html_files,
            self.SELETORES_H7,
            "h7_flexibilidade_eficiencia",
            "Flexibilidade e eficiência de uso",
            "baixa",
            ["Oferecer atalhos de teclado (atributo accesskey ou [data-shortcut]) para ações frequentes"],
        )

    def _check_error_recovery(self, html_files: List) -> Optional[EvaluationResult]:
        """H9: Verifica se há áreas para mensagens de erro claras e anunciadas."""
        return self._selector_result(
            html_files,
            self.SELETORES_H9,
            "h9_ajuda_reconhecer_erros",
            "Ajuda para reconhecer, diagnosticar e recuperar erros",
            "alta",
            [
                "Exibir mensagens de erro em linguagem clara, com sugestão de correção, "
                "em elementos .error ou com role=\"alert\" para leitores de tela"
            ],
        )

    def _check_help_documentation(self, html_files: List) -> Optional[EvaluationResult]:
        """H10: Verifica se há ajuda, tutorial ou guia disponível."""
        return self._selector_result(
            html_files,
            self.SELETORES_H10,
            "h10_ajuda_documentacao",
            "Ajuda e documentação",
            "baixa",
            ["Adicionar seção de ajuda, tutorial ou guia de uso (ex.: .ajuda, .tutorial, [data-tutorial])"],
        )
