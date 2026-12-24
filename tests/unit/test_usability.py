"""Tests for the usability analyzer (Nielsen's 10 heuristics)."""

from pathlib import Path

import pytest
import yaml

from src.analyzers.usability import UsabilityAnalyzer
from src.utils.scraper import PlatformScraper

YAML_PATH = Path(__file__).resolve().parents[2] / "src" / "config" / "heuristics.yaml"

PAGINA_COMPLETA = """<!DOCTYPE html>
<html lang="pt-BR"><body>
<nav><a href="index.html">Início</a></nav>
<div class="progress-bar" data-progress="40"></div>
<p>Seu nível atual é 3. Você tem 120 pontos. Próxima missão: desafio de frações.</p>
<form><input name="nome" pattern="[a-z]+"></form>
<button class="btn-voltar">Voltar</button>
<button accesskey="s">Salvar</button>
<div class="error" role="alert"></div>
<section class="ajuda">Como jogar</section>
</body></html>
"""

PAGINA_VAZIA = """<!DOCTYPE html>
<html lang="pt-BR"><body><p>Conteúdo da aula.</p></body></html>
"""


@pytest.fixture(scope="module")
def heuristicas_usabilidade():
    with open(YAML_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)["heuristicas"]["usabilidade"]


def analisar(tmp_path, html):
    (tmp_path / "index.html").write_text(html, encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    resultados = UsabilityAnalyzer(scraper).analyze_all(scraper.get_all_html_files())
    return {r.heuristica_id: r for r in resultados}


def test_analyze_all_cobre_as_10_heuristicas_do_yaml(tmp_path, heuristicas_usabilidade):
    (tmp_path / "index.html").write_text(PAGINA_COMPLETA, encoding="utf-8")
    scraper = PlatformScraper(str(tmp_path))
    resultados = UsabilityAnalyzer(scraper).analyze_all(scraper.get_all_html_files())

    assert len(resultados) == 10
    assert {r.heuristica_id for r in resultados} == set(heuristicas_usabilidade)
    assert all(r.cumprida for r in resultados)


def test_ids_nomes_e_severidades_seguem_o_yaml(tmp_path, heuristicas_usabilidade):
    resultados = analisar(tmp_path, PAGINA_COMPLETA)
    for hid, cfg in heuristicas_usabilidade.items():
        assert resultados[hid].heuristica_nome == cfg["nome"]
        assert resultados[hid].severidade == cfg["severidade"]
        assert resultados[hid].categoria == "usabilidade"


POSITIVOS = {
    "h2_correspondencia_mundo_real": "<p>Ganhe pontos e suba de nível no ranking.</p>",
    "h3_controle_liberdade": "<button data-cancel>Cancelar</button>",
    "h7_flexibilidade_eficiencia": '<span class="shortcut">Ctrl+S</span>',
    "h9_ajuda_reconhecer_erros": '<div class="error">Senha incorreta</div>',
    "h10_ajuda_documentacao": '<a class="help" href="#">Ajuda</a>',
}

NEGATIVOS = {
    "h2_correspondencia_mundo_real": "<p>Ganhe pontos.</p>",
    "h3_controle_liberdade": "<button>Enviar</button>",
    "h7_flexibilidade_eficiencia": "<button>Salvar</button>",
    "h9_ajuda_reconhecer_erros": '<div class="alert-success">OK</div>',
    "h10_ajuda_documentacao": "<p>Sem ajuda.</p>",
}


@pytest.mark.parametrize("hid", sorted(POSITIVOS))
def test_heuristica_nova_cumprida(tmp_path, hid):
    r = analisar(tmp_path, f"<html><body>{POSITIVOS[hid]}</body></html>")[hid]
    assert r.cumprida is True
    assert r.score > 0
    assert r.evidencias
    assert r.recomendacoes == []


@pytest.mark.parametrize("hid", sorted(NEGATIVOS))
def test_heuristica_nova_nao_cumprida(tmp_path, hid):
    r = analisar(tmp_path, f"<html><body>{NEGATIVOS[hid]}</body></html>")[hid]
    assert r.cumprida is False
    assert r.recomendacoes
    assert all(isinstance(rec, str) and rec for rec in r.recomendacoes)


@pytest.mark.parametrize("hid", ["h9_ajuda_reconhecer_erros"])
def test_h9_aceita_role_alert(tmp_path, hid):
    r = analisar(tmp_path, '<html><body><p role="alert">Erro</p></body></html>')[hid]
    assert r.cumprida is True


def test_h2_ignora_acentos_e_caixa(tmp_path):
    r = analisar(
        tmp_path, "<html><body><p>NIVEL 2 - Missao concluida</p></body></html>"
    )["h2_correspondencia_mundo_real"]
    assert r.cumprida is True
    termos = " ".join(r.evidencias)
    assert "nível" in termos and "missão" in termos


def test_h9_ignora_aria_live(tmp_path):
    """aria-live also marks score counters: it is not evidence of an error area."""
    html = '<html><body><span aria-live="polite">120 pontos</span></body></html>'
    r = analisar(tmp_path, html)["h9_ajuda_reconhecer_erros"]
    assert r.cumprida is False


def test_h2_exige_fronteira_de_palavra_no_fim(tmp_path):
    html = "<html><body><p>Teste de nivelamento e pontos.</p></body></html>"
    r = analisar(tmp_path, html)["h2_correspondencia_mundo_real"]
    assert r.cumprida is False
    assert "nível" not in " ".join(r.evidencias)


def test_h2_score_coerente_com_regra(tmp_path):
    uma = analisar(tmp_path, "<html><body><p>Ganhe pontos.</p></body></html>")
    assert uma["h2_correspondencia_mundo_real"].score == 0.5
    duas = analisar(
        tmp_path, "<html><body><p>Ganhe pontos no ranking.</p></body></html>"
    )
    assert duas["h2_correspondencia_mundo_real"].cumprida is True
    assert duas["h2_correspondencia_mundo_real"].score == 1.0


@pytest.mark.parametrize(
    "html",
    [
        "<button>Cancelar</button>",
        "<a href='index.html'>  Voltar ao início</a>",
        "<button><span>FECHAR</span></button>",
        "<a href='#'>Sair</a>",
    ],
)
def test_h3_aceita_texto_de_saida(tmp_path, html):
    r = analisar(tmp_path, f"<html><body>{html}</body></html>")["h3_controle_liberdade"]
    assert r.cumprida is True
    assert r.score == 1.0


def test_h3_ignora_texto_que_nao_comeca_com_saida(tmp_path):
    html = "<html><body><button>Não quero sair</button><a>Saiba mais</a></body></html>"
    r = analisar(tmp_path, html)["h3_controle_liberdade"]
    assert r.cumprida is False


def test_h2_ignora_texto_de_script(tmp_path):
    html = "<html><body><script>var nivel = 1; var pontos = 2;</script></body></html>"
    r = analisar(tmp_path, html)["h2_correspondencia_mundo_real"]
    assert r.cumprida is False


def test_pagina_vazia_nao_cumpre_novas_heuristicas(tmp_path):
    resultados = analisar(tmp_path, PAGINA_VAZIA)
    for hid in POSITIVOS:
        assert resultados[hid].cumprida is False
        assert resultados[hid].score == 0.0


def test_h5_required_sem_valor_cumpre(tmp_path):
    """H5: the boolean `required` attribute with no value counts as validation."""
    (tmp_path / "index.html").write_text(
        '<html lang="pt-BR"><body><form><input type="text" required></form></body></html>',
        encoding="utf-8",
    )
    scraper = PlatformScraper(str(tmp_path))
    resultados = UsabilityAnalyzer(scraper).analyze_all(scraper.get_all_html_files())
    h5 = next(r for r in resultados if r.heuristica_id == "h5_prevencao_erros")
    assert h5.cumprida
