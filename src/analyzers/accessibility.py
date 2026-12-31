"""Analisadores de heurísticas de acessibilidade (WCAG 2.1)."""

import re
from typing import List, Optional

from src.models.result import EvaluationResult
from src.utils.scraper import PlatformScraper

# Input types that need no label of their own (WCAG 1.3.1 and 4.1.2).
TIPOS_SEM_ROTULO = {"hidden", "submit", "button", "reset", "image"}


def _tem_rotulo(campo, rotulados) -> bool:
    """True when a form field has an accessible label."""
    if campo.get("id") and campo["id"] in rotulados:
        return True
    if campo.find_parent("label"):
        return True
    return any(campo.get(attr) for attr in ("aria-label", "aria-labelledby", "title"))


# Words that name a control over a time limit (pause, extend, turn off).
CONTROLE_DE_TEMPO = re.compile(
    r"paus|parar|estend|prorrog|mais tempo|desativ|ajust|pause|stop|extend",
    re.IGNORECASE,
)


def _atualizacao_automatica(soup) -> Optional[str]:
    """Delay in seconds of a meta refresh that is not an instant redirect."""
    for meta in soup.find_all("meta"):
        if str(meta.get("http-equiv", "")).lower() != "refresh":
            continue
        atraso = str(meta.get("content", "")).split(";", 1)[0].strip()
        try:
            if float(atraso) > 0:
                return atraso
        except ValueError:
            continue
    return None


def _tem_controle_de_tempo(soup) -> bool:
    """True when the page has a control to pause, extend or turn off a timer."""
    if soup.select_one("[data-timer-controle]"):
        return True
    for controle in soup.find_all(["button", "a", "input"]):
        texto = " ".join(
            [
                controle.get_text(" ", strip=True),
                str(controle.get("aria-label") or ""),
                str(controle.get("value") or ""),
                str(controle.get("title") or ""),
            ]
        )
        if CONTROLE_DE_TEMPO.search(texto):
            return True
    return False


# Handler code that changes the context (navigates, submits or opens a window).
MUDANCA_DE_CONTEXTO = re.compile(r"location|\.submit\(|window\.open|\.href\s*=")


# Interface components that need a name, role and value (WCAG 4.1.2).
COMPONENTES_INTERATIVOS = (
    "button, a[href], input, select, textarea, [role=button], [role=link], "
    "[role=checkbox], [role=switch], [role=radio], [role=tab], [role=menuitem], "
    "[role=slider], [role=textbox], [role=combobox]"
)

# ARIA state each custom role must declare.
ESTADO_OBRIGATORIO = {
    "checkbox": "aria-checked",
    "switch": "aria-checked",
    "radio": "aria-checked",
    "slider": "aria-valuenow",
}


def _tem_nome_acessivel(componente) -> bool:
    """True when a component has an accessible name."""
    if any(componente.get(attr) for attr in ("aria-label", "aria-labelledby", "title")):
        return True
    if componente.name in ("input", "select", "textarea"):
        if componente.name == "input" and str(componente.get("type") or "") == "image":
            return bool(componente.get("alt"))
        rotulados = {
            label.get("for")
            for label in componente.find_parents()[-1].find_all("label")
            if label.get("for")
        }
        return _tem_rotulo(componente, rotulados)
    if componente.get_text(strip=True):
        return True
    return any(img.get("alt") for img in componente.find_all("img"))


class AccessibilityAnalyzer:
    """Analisador de heurísticas de acessibilidade conforme WCAG 2.1."""

    def __init__(self, scraper: PlatformScraper):
        self.scraper = scraper

    def analyze_all(self, html_files: List) -> List[EvaluationResult]:
        """Executa todas as verificações de acessibilidade."""
        results = []

        # A1: Alternativas de texto para imagens
        results.append(self._check_image_alt(html_files))

        # A2: Conteúdo adaptável (estrutura expressa na marcação)
        results.append(self._check_adaptable_content(html_files))

        # B1: Navegação por teclado
        results.append(self._check_keyboard_navigation(html_files))

        # B2: Tempo suficiente (limites de tempo controláveis)
        results.append(self._check_enough_time(html_files))

        # C1: Idioma da página
        results.append(self._check_page_language(html_files))

        # C2: Previsibilidade (sem mudança de contexto inesperada)
        results.append(self._check_predictable(html_files))

        # D1: Compatibilidade com tecnologias assistivas (landmarks)
        results.append(self._check_landmarks(html_files))

        # D2: Nome, função e valor dos componentes (tecnologias assistivas)
        results.append(self._check_name_role_value(html_files))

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

        cumprida = not imagens_sem_alt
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

    def _check_adaptable_content(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica se a estrutura do conteúdo está na marcação (WCAG 1.3.1)."""
        paginas_sem_titulo = []
        campos_sem_rotulo = 0
        tabelas_sem_cabecalho = 0
        total_itens = 0

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            total_itens += 1
            if not soup.find(["h1", "h2", "h3", "h4", "h5", "h6"]):
                paginas_sem_titulo.append(file_path.name)

            rotulados = {
                label.get("for") for label in soup.find_all("label") if label.get("for")
            }
            for campo in soup.find_all(["input", "select", "textarea"]):
                if (
                    campo.name == "input"
                    and str(campo.get("type") or "text").lower() in TIPOS_SEM_ROTULO
                ):
                    continue
                total_itens += 1
                if not _tem_rotulo(campo, rotulados):
                    campos_sem_rotulo += 1

            for tabela in soup.find_all("table"):
                if tabela.get("role") in ("presentation", "none"):
                    continue
                total_itens += 1
                if not tabela.find("th"):
                    tabelas_sem_cabecalho += 1

        evidencias = []
        if paginas_sem_titulo:
            evidencias.append(
                f"{len(paginas_sem_titulo)} páginas sem títulos (h1-h6): "
                f"{', '.join(paginas_sem_titulo)}"
            )
        if campos_sem_rotulo:
            evidencias.append(f"{campos_sem_rotulo} campos sem rótulo associado")
        if tabelas_sem_cabecalho:
            evidencias.append(f"{tabelas_sem_cabecalho} tabelas sem cabeçalho (th)")

        problemas = len(paginas_sem_titulo) + campos_sem_rotulo + tabelas_sem_cabecalho
        cumprida = problemas == 0
        return EvaluationResult(
            heuristica_id="a2_conteudo_adaptavel",
            heuristica_nome="Conteúdo adaptável sem perda de informação",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=1.0 if cumprida else max(0.0, 1.0 - problemas / max(total_itens, 1)),
            evidencias=evidencias
            or [
                "Títulos, rótulos de formulário e cabeçalhos de tabela presentes na marcação"
            ],
            recomendacoes=(
                []
                if cumprida
                else [
                    "Estruturar o conteúdo na marcação: títulos h1-h6, label associado "
                    "a cada campo e th nas tabelas de dados"
                ]
            ),
            severidade="alta",
            wcag_criterio="1.3.1",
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

        cumprida = not elementos_sem_foco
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

    def _check_enough_time(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica se limites de tempo podem ser controlados (WCAG 2.2.1)."""
        paginas_com_limite = 0
        problemas = []

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            atualizacao = _atualizacao_automatica(soup)
            cronometro = soup.select_one("[data-timer], .timer, .countdown")
            if not atualizacao and not cronometro:
                continue
            paginas_com_limite += 1
            if atualizacao:
                problemas.append(
                    f"{file_path.name}: atualização automática em {atualizacao} s "
                    "(meta refresh)"
                )
            elif not _tem_controle_de_tempo(soup):
                problemas.append(
                    f"{file_path.name}: cronômetro sem controle para pausar, "
                    "estender ou desativar"
                )

        cumprida = not problemas
        if not paginas_com_limite:
            evidencias = ["Nenhum limite de tempo encontrado"]
        elif cumprida:
            evidencias = [
                f"{paginas_com_limite} páginas com cronômetro, todas com controle de tempo"
            ]
        else:
            evidencias = problemas
        return EvaluationResult(
            heuristica_id="b2_tempo_suficiente",
            heuristica_nome="Tempo suficiente para ler e usar conteúdo",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=(
                1.0
                if cumprida
                else max(0.0, 1.0 - len(problemas) / max(paginas_com_limite, 1))
            ),
            evidencias=evidencias,
            recomendacoes=(
                []
                if cumprida
                else [
                    "Permitir pausar, estender ou desativar cronômetros e evitar "
                    "atualização automática da página (meta refresh)"
                ]
            ),
            severidade="alta",
            wcag_criterio="2.2.1",
        )

    def _check_page_language(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica se a página declara o idioma (WCAG 3.1.1)."""
        paginas_sem_idioma = []

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            html_tag = soup.find("html")
            if not html_tag or not html_tag.get("lang"):
                paginas_sem_idioma.append(str(file_path))

        cumprida = not paginas_sem_idioma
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

    def _check_predictable(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica mudanças de contexto e navegação consistente (WCAG 3.2.1-3.2.5)."""
        problemas = []
        total_itens = 0
        navegacoes = []

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for elemento in soup.select("[onfocus], [onchange]"):
                total_itens += 1
                evento = "onfocus" if elemento.get("onfocus") else "onchange"
                if MUDANCA_DE_CONTEXTO.search(str(elemento.get(evento) or "")):
                    problemas.append(
                        f"{file_path.name}: mudança de contexto em {evento} "
                        f"de <{elemento.name}>"
                    )
            nav = soup.find("nav") or soup.select_one("[role=navigation]")
            if nav:
                total_itens += 1
                hrefs = [str(a.get("href")) for a in nav.find_all("a") if a.get("href")]
                navegacoes.append((file_path.name, hrefs))

        if navegacoes:
            referencia = navegacoes[0][1]
            for nome, hrefs in navegacoes[1:]:
                comuns = set(referencia) & set(hrefs)
                if [h for h in hrefs if h in comuns] != [
                    h for h in referencia if h in comuns
                ]:
                    problemas.append(
                        f"{nome}: links de navegação em ordem diferente de "
                        f"{navegacoes[0][0]}"
                    )

        cumprida = not problemas
        return EvaluationResult(
            heuristica_id="c2_previsibilidade",
            heuristica_nome="Previsibilidade (aparição e operação previsíveis)",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=(
                1.0
                if cumprida
                else max(0.0, 1.0 - len(problemas) / max(total_itens, 1))
            ),
            evidencias=problemas
            or [
                "Sem mudança de contexto ao focar ou alterar campos; "
                "navegação na mesma ordem em todas as páginas"
            ],
            recomendacoes=(
                []
                if cumprida
                else [
                    "Mudar de página ou enviar formulários só por ação explícita "
                    "(botão) e manter os links de navegação na mesma ordem"
                ]
            ),
            severidade="media",
            wcag_criterio="3.2.1 - 3.2.5",
        )

    def _check_name_role_value(self, html_files: List) -> Optional[EvaluationResult]:
        """Verifica nome, função e valor dos componentes de interface (WCAG 4.1.2)."""
        sem_nome = 0
        sem_estado: List[str] = []
        total = 0

        for file_path in html_files:
            soup = self.scraper.parse_html(file_path)
            for componente in soup.select(COMPONENTES_INTERATIVOS):
                if componente.name == "input" and str(
                    componente.get("type") or ""
                ).lower() in ("hidden", "submit", "reset", "button"):
                    continue
                total += 1
                if not _tem_nome_acessivel(componente):
                    sem_nome += 1
                role = str(componente.get("role") or "")
                atributo = ESTADO_OBRIGATORIO.get(role)
                if atributo and not componente.get(atributo):
                    sem_estado.append(f'role="{role}" sem {atributo}')

        evidencias = []
        if sem_nome:
            evidencias.append(f"{sem_nome} componentes sem nome acessível de {total}")
        if sem_estado:
            evidencias.append(
                f"{len(sem_estado)} componentes sem estado ARIA: "
                f"{', '.join(sorted(set(sem_estado)))}"
            )
        problemas = sem_nome + len(sem_estado)
        cumprida = problemas == 0
        return EvaluationResult(
            heuristica_id="d2_tecnologias_assistivas",
            heuristica_nome="Compatibilidade com tecnologias assistivas",
            categoria="acessibilidade",
            cumprida=cumprida,
            score=1.0 if cumprida else max(0.0, 1.0 - problemas / max(total, 1)),
            evidencias=evidencias
            or [
                f"Todos os {total} componentes interativos têm nome e estado acessíveis"
            ],
            recomendacoes=(
                []
                if cumprida
                else [
                    "Dar nome acessível a botões, links e campos (texto, aria-label ou "
                    "alt da imagem) e declarar o estado ARIA dos roles personalizados"
                ]
            ),
            severidade="alta",
            wcag_criterio="4.1.2",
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

        cumprida = not paginas_sem_landmark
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
