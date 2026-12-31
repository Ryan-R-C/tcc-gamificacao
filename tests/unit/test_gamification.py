"""Tests for the gamification analyzer: G1-G10 follow heuristics.yaml."""

import re
from pathlib import Path

import pytest
import yaml

from src.analyzers.gamification import GamificationAnalyzer
from src.cli import avaliar
from src.utils.scraper import PlatformScraper

ROOT = Path(__file__).resolve().parents[2]
YAML_PATH = ROOT / "src" / "config" / "heuristics.yaml"
EXEMPLO = ROOT / "exemplo_plataforma"

G_PREFIX = re.compile(r"^g(10|[1-9])_")

OLD_IDS = {
    "g1_clear_goals",
    "g2_immediate_feedback",
    "g3_visible_progress",
    "g4_challenge_balance",
    "g5_personalization",
    "g6_narrative_context",
    "g7_social_features",
    "g8_reward_variety",
    "g9_autonomy_choice",
    "g10_immediate_reward",
}

KEPT_IDS = {
    "cd1_epic_meaning",
    "cd2_development_accomplishment",
    "cd3_empowerment_creativity",
    "cd4_ownership_possession",
    "cd5_social_influence",
    "cd6_scarcity_impatience",
    "cd7_unpredictability",
    "cd8_loss_avoidance",
    "g11_level_progression",
    "g12_achievement_badge",
    "g13_competitive_leaderboard",
    "g14_mastery_path",
    "g15_streak_maintenance",
}

PAGINA_VAZIA = "<p>Conteúdo da aula.</p>"

POSITIVOS = {
    "g1_clareza_objetivos": '<div class="objetivo">Objetivo: somar frações</div>',
    "g2_feedback_imediato": '<div class="feedback">Resposta correta!</div>',
    "g3_progressao_visivel": '<div class="progress-bar" style="width:40%"></div>',
    "g4_reforco_positivo": '<span class="recompensa">+10 moedas</span>',
    "g5_narrativa_coerente": '<section class="narrativa">Era uma vez...</section>',
    "g6_clareza_mecanicas": '<section class="regras">Acerte para ganhar</section>',
    "g7_equilibrio_desafio": '<select class="dificuldade"><option>1</option></select>',
    "g8_autonomia_usuario": '<a data-escolha="trilha-a" href="#">Trilha A</a>',
    "g9_elementos_sociais": '<ol class="ranking"><li>Ana</li></ol>',
    "g10_personalizacao": '<img class="avatar" alt="Seu avatar" src="a.png">',
}

# Text-only positives: the checks that also read the visible text.
POSITIVOS_TEXTO = {
    "g5_narrativa_coerente": "<p>A história do personagem continua no capítulo 2.</p>",
    "g6_clareza_mecanicas": "<h2>Como jogar</h2><p>Responda para avançar.</p>",
    "g7_equilibrio_desafio": "<p>Escolha: fácil, médio ou difícil.</p>",
}


@pytest.fixture(scope="module")
def heuristicas_gamificacao():
    with open(YAML_PATH, encoding="utf-8") as f:
        gam = yaml.safe_load(f)["heuristicas"]["gamificacao"]
    return {hid: cfg for hid, cfg in gam.items() if G_PREFIX.match(hid)}


def analisar_lista(tmp_path, corpo):
    (tmp_path / "index.html").write_text(
        f'<html lang="pt-BR"><body>{corpo}</body></html>', encoding="utf-8"
    )
    scraper = PlatformScraper(str(tmp_path))
    return GamificationAnalyzer(scraper).analyze_all(scraper.get_all_html_files())


def analisar(tmp_path, corpo):
    return {r.heuristica_id: r for r in analisar_lista(tmp_path, corpo)}


def elemento_para(seletor):
    """Build an HTML element that matches a simple `.class` or `[attr]` selector."""
    seletor = seletor.strip()
    if seletor.startswith("."):
        return f'<div class="{seletor[1:]}">x</div>'
    atributo = re.fullmatch(r"\[([\w-]+)\]", seletor)
    assert atributo, f"unsupported selector in test: {seletor}"
    return f'<div {atributo.group(1)}="1">x</div>'


def test_ids_g1_a_g10_iguais_ao_yaml(tmp_path, heuristicas_gamificacao):
    resultados = analisar_lista(tmp_path, PAGINA_VAZIA)
    emitidos = {r.heuristica_id for r in resultados if G_PREFIX.match(r.heuristica_id)}
    assert emitidos == set(heuristicas_gamificacao)


def test_nomes_e_severidades_seguem_o_yaml(tmp_path, heuristicas_gamificacao):
    resultados = analisar(tmp_path, PAGINA_VAZIA)
    for hid, cfg in heuristicas_gamificacao.items():
        assert resultados[hid].heuristica_nome == cfg["nome"]
        assert resultados[hid].severidade == cfg["severidade"]
        assert resultados[hid].categoria == "gamificacao"


def test_ordem_g1_a_g10_antes_das_demais(tmp_path, heuristicas_gamificacao):
    ids = [r.heuristica_id for r in analisar_lista(tmp_path, PAGINA_VAZIA)]
    assert ids[:10] == list(heuristicas_gamificacao)


def test_ids_antigos_nao_sao_emitidos(tmp_path):
    ids = {r.heuristica_id for r in analisar_lista(tmp_path, PAGINA_VAZIA)}
    assert not ids & OLD_IDS


def test_cd_e_g11_a_g15_mantidos(tmp_path):
    ids = [r.heuristica_id for r in analisar_lista(tmp_path, PAGINA_VAZIA)]
    assert set(ids[10:]) == KEPT_IDS
    assert len(ids) == 23


@pytest.mark.parametrize("hid", sorted(POSITIVOS))
def test_heuristica_cumprida(tmp_path, hid):
    r = analisar(tmp_path, POSITIVOS[hid])[hid]
    assert r.cumprida is True
    assert r.score == 1.0
    assert r.evidencias
    assert r.recomendacoes == []


@pytest.mark.parametrize("hid", sorted(POSITIVOS_TEXTO))
def test_heuristica_cumprida_pelo_texto(tmp_path, hid):
    r = analisar(tmp_path, POSITIVOS_TEXTO[hid])[hid]
    assert r.cumprida is True
    assert r.evidencias


@pytest.mark.parametrize("hid", sorted(POSITIVOS))
def test_heuristica_nao_cumprida(tmp_path, hid):
    r = analisar(tmp_path, PAGINA_VAZIA)[hid]
    assert r.cumprida is False
    assert r.score == 0.0
    assert r.evidencias
    assert r.recomendacoes
    assert all(isinstance(rec, str) and rec for rec in r.recomendacoes)
    # Portuguese recommendation text, not the old English strings
    assert not re.match(r"^(Add|Use|Provide)\b", r.recomendacoes[0])


def _pares_seletor():
    with open(YAML_PATH, encoding="utf-8") as f:
        gam = yaml.safe_load(f)["heuristicas"]["gamificacao"]
    return [
        (hid, seletor.strip())
        for hid, cfg in gam.items()
        if G_PREFIX.match(hid)
        for seletor in cfg["seletor_css"].split(",")
    ]


def _pares_seletor_complementares():
    with open(YAML_PATH, encoding="utf-8") as f:
        gam = yaml.safe_load(f)["heuristicas"]["gamificacao"]
    return [
        (hid, seletor.strip())
        for hid, cfg in gam.items()
        if hid in KEPT_IDS
        for seletor in cfg["seletor_css"].split(",")
    ]


def test_yaml_tem_cd_e_g11_a_g15_com_a_severidade_do_codigo(tmp_path):
    with open(YAML_PATH, encoding="utf-8") as f:
        gam = yaml.safe_load(f)["heuristicas"]["gamificacao"]
    resultados = analisar(tmp_path, PAGINA_VAZIA)
    assert KEPT_IDS <= set(gam)
    for hid in KEPT_IDS:
        assert gam[hid]["severidade"] == resultados[hid].severidade, hid


@pytest.mark.parametrize("hid,seletor", _pares_seletor_complementares())
def test_seletores_do_yaml_de_cd_e_g11_a_g15_cumprem(tmp_path, hid, seletor):
    r = analisar(tmp_path, elemento_para(seletor))[hid]
    assert r.cumprida is True, seletor


@pytest.mark.parametrize("hid,seletor", _pares_seletor())
def test_cada_seletor_do_yaml_cumpre_a_heuristica(tmp_path, hid, seletor):
    r = analisar(tmp_path, elemento_para(seletor))[hid]
    assert r.cumprida is True, seletor
    assert any(seletor in e for e in r.evidencias)


def test_g6_nao_confunde_ajuda_generica(tmp_path):
    r = analisar(tmp_path, "<p>Leia as regras de convivência da escola.</p>")
    assert r["g6_clareza_mecanicas"].cumprida is False


def test_avaliar_com_config_nao_avisa_ids_sem_entrada(tmp_path, capsys):
    avaliar(
        str(EXEMPLO),
        config=str(YAML_PATH),
        output=str(tmp_path / "relatorio.json"),
        formato="json",
        categorias=["gamificacao"],
    )
    saida = capsys.readouterr().out
    assert "sem entrada" not in saida


def test_mapa_de_palavras_chave_da_comparacao_usa_os_novos_ids(
    heuristicas_gamificacao,
):
    from src.reporters.comparison import HEURISTIC_LITERATURE_KEYWORDS

    chaves = set(HEURISTIC_LITERATURE_KEYWORDS)
    assert set(heuristicas_gamificacao) <= chaves
    assert KEPT_IDS <= chaves
    assert not chaves & OLD_IDS
    assert all(HEURISTIC_LITERATURE_KEYWORDS[h] for h in heuristicas_gamificacao)


@pytest.mark.parametrize(
    "corpo", ['<div data-progress="40"></div>', '<div data-progresso="40"></div>']
)
def test_g3_aceita_atributos_de_progresso(tmp_path, corpo):
    r = analisar(tmp_path, corpo)["g3_progressao_visivel"]
    assert r.cumprida is True


@pytest.mark.parametrize(
    "corpo",
    [
        "<p>Como funciona a fotossíntese?</p>",
        "<p>Leia as regras da escola.</p>",
        '<div class="instructions">Leia o texto e responda</div>',
    ],
)
def test_g6_ignora_texto_que_nao_e_regra_de_jogo(tmp_path, corpo):
    r = analisar(tmp_path, corpo)["g6_clareza_mecanicas"]
    assert r.cumprida is False


def test_g7_exige_palavra_inteira(tmp_path):
    r = analisar(tmp_path, "<p>Hardware avançado</p>")["g7_equilibrio_desafio"]
    assert r.cumprida is False


def test_g7_normaliza_acentos(tmp_path):
    r = analisar(tmp_path, "<p>Nível: FACIL ou DIFICIL</p>")["g7_equilibrio_desafio"]
    assert r.cumprida is True


def test_g1_meta_exige_palavra_inteira(tmp_path):
    r = analisar(tmp_path, '<div id="metadata">x</div>')["g1_clareza_objetivos"]
    assert r.cumprida is False


def test_g1_meta_como_palavra_cumpre(tmp_path):
    r = analisar(tmp_path, '<div class="meta-diaria">x</div>')["g1_clareza_objetivos"]
    assert r.cumprida is True


INGLES = re.compile(r"\b(found|No|Add|elements|or)\b")


def test_cd_e_g11_a_g15_em_portugues_com_o_nome_do_yaml(tmp_path):
    with open(YAML_PATH, encoding="utf-8") as f:
        gam = yaml.safe_load(f)["heuristicas"]["gamificacao"]
    for corpo in (
        PAGINA_VAZIA,
        '<div class="level badge ranking streak avatar">x</div>',
    ):
        resultados = analisar(tmp_path, corpo)
        for hid in KEPT_IDS:
            r = resultados[hid]
            assert r.heuristica_nome == gam[hid]["nome"], hid
            for texto in r.evidencias + r.recomendacoes:
                assert not INGLES.search(texto), (hid, texto)
