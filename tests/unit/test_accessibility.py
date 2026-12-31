"""Accessibility checks A2-D2 (WCAG 2.1), from docs/heuristicas.md section 2."""

from pathlib import Path

import pytest

from src.analyzers.accessibility import AccessibilityAnalyzer
from src.utils.scraper import PlatformScraper

EXEMPLO = Path(__file__).resolve().parents[2] / "exemplo_plataforma"


def pagina(corpo, head=""):
    return (
        f'<!DOCTYPE html><html lang="pt-BR"><head><title>t</title>{head}</head>'
        f"<body>{corpo}</body></html>"
    )


def analisar(tmp_path, *paginas):
    for i, html in enumerate(paginas):
        (tmp_path / f"p{i}.html").write_text(html, encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    resultados = AccessibilityAnalyzer(scraper).analyze_all(
        scraper.get_all_html_files()
    )
    return {r.heuristica_id: r for r in resultados}


def exemplo():
    scraper = PlatformScraper(str(EXEMPLO))
    resultados = AccessibilityAnalyzer(scraper).analyze_all(
        scraper.get_all_html_files()
    )
    return {r.heuristica_id: r for r in resultados}


# A2 - adaptable content (WCAG 1.3.1)

A2 = "a2_conteudo_adaptavel"


def test_a2_metadados():
    r = exemplo()[A2]
    assert r.heuristica_nome == "Conteúdo adaptável sem perda de informação"
    assert r.severidade == "alta"
    assert r.wcag_criterio == "1.3.1"
    assert r.categoria == "acessibilidade"


def test_a2_cumprida_com_titulos_rotulos_e_cabecalhos(tmp_path):
    r = analisar(
        tmp_path,
        pagina(
            '<h1>Módulos</h1><label for="n">Nome</label><input id="n">'
            "<label>Tema <input type='radio' name='t'></label>"
            '<input type="search" aria-label="Buscar"><input type="hidden" name="x">'
            "<table><tr><th>Aluno</th></tr><tr><td>Ana</td></tr></table>"
        ),
    )[A2]
    assert r.cumprida is True
    assert r.score == 1.0
    assert r.recomendacoes == []


@pytest.mark.parametrize(
    "corpo,trecho",
    [
        ("<p>Sem títulos</p>", "sem títulos"),
        ('<h1>T</h1><input id="n" placeholder="Nome">', "campos sem rótulo"),
        ("<h1>T</h1><select><option>a</option></select>", "campos sem rótulo"),
        ("<h1>T</h1><table><tr><td>Ana</td></tr></table>", "tabelas sem cabeçalho"),
    ],
)
def test_a2_nao_cumprida(tmp_path, corpo, trecho):
    r = analisar(tmp_path, pagina(corpo))[A2]
    assert r.cumprida is False
    assert 0.0 <= r.score < 1.0
    assert any(trecho in e for e in r.evidencias), r.evidencias
    assert r.recomendacoes


def test_a2_tabela_de_layout_nao_precisa_de_cabecalho(tmp_path):
    corpo = '<h1>T</h1><table role="presentation"><tr><td>x</td></tr></table>'
    assert analisar(tmp_path, pagina(corpo))[A2].cumprida is True


def test_a2_plataforma_de_exemplo_cumpre():
    assert exemplo()[A2].cumprida is True


# B2 - enough time (WCAG 2.2.1)

B2 = "b2_tempo_suficiente"


def test_b2_metadados():
    r = exemplo()[B2]
    assert r.heuristica_nome == "Tempo suficiente para ler e usar conteúdo"
    assert r.severidade == "alta"
    assert r.wcag_criterio == "2.2.1"


def test_b2_sem_limite_de_tempo_cumpre(tmp_path):
    r = analisar(tmp_path, pagina("<h1>Quiz</h1>"))[B2]
    assert r.cumprida is True
    assert r.score == 1.0
    assert any("Nenhum limite de tempo" in e for e in r.evidencias)


@pytest.mark.parametrize(
    "timer",
    [
        '<div class="timer">00:30</div>',
        '<span data-timer="60">60</span>',
        '<p class="countdown">5</p>',
    ],
)
@pytest.mark.parametrize(
    "controle",
    [
        "<button>Pausar</button>",
        '<button aria-label="Mais tempo">+</button>',
        "<a href='#'>Desativar cronômetro</a>",
        '<button data-timer-controle="estender">+30s</button>',
    ],
)
def test_b2_cronometro_com_controle_cumpre(tmp_path, timer, controle):
    r = analisar(tmp_path, pagina(timer + controle))[B2]
    assert r.cumprida is True, (timer, controle)


@pytest.mark.parametrize(
    "corpo,head",
    [
        ('<div class="timer">00:30</div><button>Enviar</button>', ""),
        ("<p>Placar</p>", '<meta http-equiv="refresh" content="30">'),
        ("<p>Placar</p>", '<meta http-equiv="Refresh" content="5; url=fim.html">'),
    ],
)
def test_b2_limite_sem_controle_nao_cumpre(tmp_path, corpo, head):
    r = analisar(tmp_path, pagina(corpo, head))[B2]
    assert r.cumprida is False
    assert r.score < 1.0
    assert r.evidencias and r.recomendacoes


def test_b2_redirecionamento_imediato_nao_e_limite(tmp_path):
    head = '<meta http-equiv="refresh" content="0; url=novo.html">'
    assert analisar(tmp_path, pagina("<p>x</p>", head))[B2].cumprida is True


def test_b2_score_pela_fracao_de_paginas(tmp_path):
    r = analisar(
        tmp_path,
        pagina('<div class="timer">1</div>'),
        pagina('<div class="timer">1</div><button>Pausar</button>'),
    )[B2]
    assert r.score == 0.5


# C2 - predictable (WCAG 3.2.1 to 3.2.5)

C2 = "c2_previsibilidade"

NAV = '<nav><a href="a.html">A</a><a href="b.html">B</a><a href="c.html">C</a></nav>'


def test_c2_metadados():
    r = exemplo()[C2]
    assert r.heuristica_nome == "Previsibilidade (aparição e operação previsíveis)"
    assert r.severidade == "media"
    assert r.wcag_criterio == "3.2.1 - 3.2.5"


def test_c2_cumprida_com_navegacao_consistente(tmp_path):
    r = analisar(
        tmp_path,
        pagina(
            NAV + '<select onchange="filtrar(this.value)"><option>a</option></select>'
        ),
        pagina(NAV.replace("<nav>", '<nav><a href="extra.html">X</a>')),
    )[C2]
    assert r.cumprida is True
    assert r.score == 1.0


@pytest.mark.parametrize(
    "corpo",
    [
        '<select onchange="window.location=this.value"><option>a</option></select>',
        '<select onchange="this.form.submit()"><option>a</option></select>',
        "<input aria-label='x' onfocus=\"window.open('ajuda.html')\">",
        "<a href='#' onfocus=\"location.href='b.html'\">b</a>",
    ],
)
def test_c2_mudanca_de_contexto_inesperada(tmp_path, corpo):
    r = analisar(tmp_path, pagina(corpo))[C2]
    assert r.cumprida is False
    assert any("mudança de contexto" in e for e in r.evidencias), r.evidencias
    assert r.recomendacoes


def test_c2_navegacao_em_ordem_diferente(tmp_path):
    outra = (
        '<nav><a href="c.html">C</a><a href="a.html">A</a><a href="b.html">B</a></nav>'
    )
    r = analisar(tmp_path, pagina(NAV), pagina(outra))[C2]
    assert r.cumprida is False
    assert any("ordem" in e for e in r.evidencias), r.evidencias


def test_c2_plataforma_de_exemplo_cumpre():
    assert exemplo()[C2].cumprida is True


# D2 - compatible with assistive technologies (WCAG 4.1.2)

D2 = "d2_tecnologias_assistivas"


def test_d2_metadados():
    r = exemplo()[D2]
    assert r.heuristica_nome == "Compatibilidade com tecnologias assistivas"
    assert r.severidade == "alta"
    assert r.wcag_criterio == "4.1.2"


def test_d2_cumprida_com_nome_funcao_e_valor(tmp_path):
    r = analisar(
        tmp_path,
        pagina(
            "<button>Enviar</button><a href='a.html'>Início</a>"
            '<button aria-label="Fechar">×</button>'
            "<a href='p.html'><img src='p.png' alt='Perfil'></a>"
            '<input type="submit" value="Salvar"><label>Nome <input></label>'
            '<div role="checkbox" aria-checked="false" tabindex="0">Lembrar</div>'
            '<div role="slider" aria-valuenow="3" aria-label="Nível"></div>'
        ),
    )[D2]
    assert r.cumprida is True, r.evidencias
    assert r.score == 1.0


@pytest.mark.parametrize(
    "corpo,trecho",
    [
        ("<button></button>", "sem nome acessível"),
        ("<a href='x.html'><img src='x.png'></a>", "sem nome acessível"),
        ('<input type="image" src="ok.png">', "sem nome acessível"),
        ('<div role="button"></div>', "sem nome acessível"),
        ('<div role="checkbox">Lembrar</div>', "aria-checked"),
        ('<div role="switch" aria-label="Som"></div>', "aria-checked"),
        ('<div role="slider" aria-label="Nível"></div>', "aria-valuenow"),
    ],
)
def test_d2_nao_cumprida(tmp_path, corpo, trecho):
    r = analisar(tmp_path, pagina(corpo))[D2]
    assert r.cumprida is False
    assert r.score < 1.0
    assert any(trecho in e for e in r.evidencias), r.evidencias
    assert r.recomendacoes


def test_d2_plataforma_de_exemplo_cumpre():
    assert exemplo()[D2].cumprida is True, exemplo()[D2].evidencias
