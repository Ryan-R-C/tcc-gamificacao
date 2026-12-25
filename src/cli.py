"""Command-line interface for the heuristic gamification evaluation tool."""

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, NoReturn, Optional, Tuple

from src.config.loader import carregar_heuristicas
from src.utils.scraper import PlatformScraper
from src.analyzers.accessibility import AccessibilityAnalyzer
from src.analyzers.usability import UsabilityAnalyzer
from src.analyzers.gamification import GamificationAnalyzer
from src.analyzers.content import ContentAnalyzer
from src.metrics.scorecard import calcular_scorecard
from src.reporters.html_report import (
    BaseReporter,
    CSVReporter,
    HTMLReporter,
    JSONReporter,
    MarkdownReporter,
)
from src.models.result import EvaluationReport, EvaluationResult

SEVERITY_ORDER = {"baixa": 0, "media": 1, "alta": 2, "critico": 3}

# Maps a category name to (analyzer class, status message).
# avaliar() walks this dict, so its insertion order is the execution order,
# whatever order (or repetition) the user gives in --categorias.
CATEGORY_ANALYZERS: Dict[str, Tuple[type, str]] = {
    "usabilidade": (
        UsabilityAnalyzer,
        "📐 Analisando heurísticas de usabilidade (Nielsen)...",
    ),
    "acessibilidade": (
        AccessibilityAnalyzer,
        "♿ Analisando heurísticas de acessibilidade (WCAG 2.1)...",
    ),
    "gamificacao": (
        GamificationAnalyzer,
        "🎮 Analisando heurísticas de gamificação...",
    ),
    "educacional": (
        ContentAnalyzer,
        "📚 Analisando heurísticas educacionais (UDL)...",
    ),
}


def avaliar(
    plataforma: str,
    config: Optional[str] = None,
    output: str = "relatorio.html",
    formato: str = "html",
    categorias: Optional[List[str]] = None,
    severidade_minima: Optional[str] = None,
    gerar_recomendacoes_texto: bool = False,
) -> EvaluationReport:
    """Run a full heuristic evaluation of a gamified platform.

    Args:
        plataforma: Path to the platform files.
        config: Path to configuration file (heuristics.yaml).
        output: Output file path.
        formato: Report format (html, json, markdown, csv).
        categorias: Categories to evaluate (usabilidade, acessibilidade,
            gamificacao, educacional).
        severidade_minima: Minimum severity to include (baixa, media, alta,
            critico).
        gerar_recomendacoes_texto: If True, also generate a text file of
            recommendations.

    Returns:
        EvaluationReport: Complete evaluation report.
    """
    print(f"🔍 Iniciando avaliação da plataforma: {plataforma}")

    # 1. Inicializar scraper
    scraper = PlatformScraper(plataforma)
    resumo = scraper.summary()
    print(
        f"📁 Arquivos encontrados: {resumo['total']} "
        f"(HTML: {resumo['html_files']}, JS: {resumo['js_files']}, "
        f"CSS: {resumo['css_files']}, JSON: {resumo['json_files']})"
    )

    html_files = scraper.get_all_html_files()
    if not html_files:
        print("⚠️  Nenhum arquivo HTML encontrado na plataforma.")
        html_files = []

    # 2. Determinar categorias a avaliar
    if categorias is None:
        categorias = ["usabilidade", "acessibilidade", "gamificacao", "educacional"]

    # 3. Executar analisadores
    resultados: List[EvaluationResult] = []
    for cat, (analyzer_cls, msg) in CATEGORY_ANALYZERS.items():
        if cat not in categorias:
            continue
        print(msg)
        analyzer = analyzer_cls(scraper)
        resultados.extend(analyzer.analyze_all(html_files))

    # 3b. Apply severity and name from heuristics.yaml, when given
    if config:
        heuristicas = carregar_heuristicas(config)
        print(f"⚙️  Configuração carregada: {config} ({len(heuristicas)} heurísticas)")
        sem_config = []
        for r in resultados:
            h = heuristicas.get(r.heuristica_id)
            if h is None:
                sem_config.append(r.heuristica_id)
                continue
            r.severidade = h.severidade
            r.heuristica_nome = h.nome
        if sem_config:
            print(
                f"⚠️  {len(sem_config)} heurística(s) sem entrada em {config} "
                f"(severidade padrão mantida): {', '.join(sem_config)}"
            )

    # 4. Filtrar por severidade mínima se especificado
    if severidade_minima:
        min_level = SEVERITY_ORDER.get(severidade_minima.lower(), 0)
        resultados = [
            r
            for r in resultados
            if SEVERITY_ORDER.get(r.severidade.lower(), 0) >= min_level
        ]

    # 5. Calcular estatísticas
    total = len(resultados)
    cumpridas = sum(1 for r in resultados if r.cumprida)
    score_geral = (sum(r.score for r in resultados) / total * 100) if total > 0 else 0.0

    # Agrupar por categoria
    por_categoria: dict = {}
    for r in resultados:
        cat = r.categoria
        if cat not in por_categoria:
            por_categoria[cat] = {"total": 0, "cumpridas": 0, "score_medio": 0.0}
        por_categoria[cat]["total"] += 1
        if r.cumprida:
            por_categoria[cat]["cumpridas"] += 1
        por_categoria[cat]["score_medio"] += r.score

    for cat in por_categoria:
        n = por_categoria[cat]["total"]
        por_categoria[cat]["score_medio"] = (
            (por_categoria[cat]["score_medio"] / n * 100) if n > 0 else 0.0
        )

    # 6. Gerar recomendações
    recomendacoes = []
    for r in resultados:
        if not r.cumprida:
            recomendacoes.extend(r.recomendacoes)
    recomendacoes = list(set(recomendacoes))

    # 7. Criar relatório
    report = EvaluationReport(
        plataforma=plataforma,
        data_avaliacao=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_heuristicas=total,
        heuristicas_cumpridas=cumpridas,
        score_geral=round(score_geral, 2),
        resultados=resultados,
        por_categoria=por_categoria,
        recomendacoes=recomendacoes,
    )

    print(f"\n✅ Avaliação concluída!")
    print(f"   Score geral: {score_geral:.1f}%")
    print(f"   Heurísticas cumpridas: {cumpridas}/{total}")
    print(f"   Classificação (média simples): {report.classificacao}")
    scorecard = calcular_scorecard(resultados).to_dict()
    report.scorecard = scorecard
    score_final = scorecard["score_final"]
    print(
        f"   Scorecard: {'sem dados' if score_final is None else f'{score_final:.1f}%'} "
        f"({scorecard['classificacao']})"
    )

    # 8. Gerar relatório de saída
    reporter: BaseReporter
    if formato == "html":
        reporter = HTMLReporter()
    elif formato == "json":
        reporter = JSONReporter()
    elif formato == "markdown":
        reporter = MarkdownReporter()
    elif formato == "csv":
        reporter = CSVReporter()
    else:
        raise ValueError(f"Formato não suportado: {formato}")

    reporter.generate(report, output)
    print(f"📄 Relatório salvo em: {output}")

    if gerar_recomendacoes_texto:
        from src.reporters.recommendations import RecommendationEngine

        engine = RecommendationEngine(report)
        texto_recs = engine.gerar_texto()
        recs_output = output.rsplit(".", 1)[0] + "_recomendacoes.md"
        with open(recs_output, "w", encoding="utf-8") as f:
            f.write(texto_recs)
        print(f"📋 Recomendações salvas em: {recs_output}")

    return report


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Ferramenta de Avaliação Heurística de Gamificação - TCC UNINTER"
    )
    subparsers = parser.add_subparsers(dest="comando", help="Comandos disponíveis")

    # Comando: avaliar
    avaliar_parser = subparsers.add_parser(
        "avaliar", help="Avaliar uma plataforma gamificada"
    )
    avaliar_parser.add_argument(
        "--plataforma", required=True, help="Caminho para os arquivos da plataforma"
    )
    avaliar_parser.add_argument(
        "--config", help="Caminho para arquivo de configuração (heuristics.yaml)"
    )
    avaliar_parser.add_argument(
        "--output", default="relatorio.html", help="Caminho do arquivo de saída"
    )
    avaliar_parser.add_argument(
        "--formato",
        choices=["html", "json", "markdown", "csv"],
        default="html",
        help="Formato do relatório",
    )
    avaliar_parser.add_argument(
        "--categorias",
        nargs="+",
        choices=["usabilidade", "acessibilidade", "gamificacao", "educacional"],
        default=["usabilidade", "acessibilidade", "gamificacao", "educacional"],
        help="Categorias para avaliar",
    )
    avaliar_parser.add_argument(
        "--severidade-minima",
        choices=["baixa", "media", "alta", "critico"],
        help="Severidade mínima para incluir",
    )
    avaliar_parser.add_argument(
        "--gerar-recomendacoes-texto",
        action="store_true",
        help="Gerar arquivo de recomendações em texto",
    )

    # Comando: recomendar
    recomendar_parser = subparsers.add_parser(
        "recomendar", help="Gerar recomendações a partir de um relatório existente"
    )
    recomendar_parser.add_argument(
        "--resultado", required=True, help="Caminho para o arquivo de resultado JSON"
    )
    recomendar_parser.add_argument(
        "--output", default="recomendacoes.md", help="Caminho do arquivo de saída"
    )

    # Command: comparar
    comparar_parser = subparsers.add_parser(
        "comparar",
        help="Gerar planilha comparativa: literatura x avaliação automatizada",
    )
    comparar_parser.add_argument(
        "--relatorio",
        required=True,
        help="Caminho para o relatório JSON gerado por 'avaliar'",
    )
    comparar_parser.add_argument(
        "--artigos",
        required=True,
        nargs="+",
        help="Arquivos ou diretórios HTML dos artigos da revisão",
    )
    comparar_parser.add_argument(
        "--output",
        default="comparativo.xlsx",
        help="Caminho da planilha .xlsx de saída",
    )

    args = parser.parse_args()

    if args.comando == "avaliar":
        avaliar(
            plataforma=args.plataforma,
            config=args.config,
            output=args.output,
            formato=args.formato,
            categorias=args.categorias,
            severidade_minima=args.severidade_minima,
            gerar_recomendacoes_texto=args.gerar_recomendacoes_texto,
        )
    elif args.comando == "recomendar":
        recomendar(resultado=args.resultado, output=args.output)
    elif args.comando == "comparar":
        comparar(
            relatorio_path=args.relatorio,
            artigos=args.artigos,
            output=args.output,
        )
    else:
        parser.print_help()
        sys.exit(1)


def recomendar(resultado: str, output: str = "recomendacoes.md") -> str:
    """Write prioritised recommendations from a JSON report made by 'avaliar'.

    Args:
        resultado: Path to the JSON written by ``avaliar --formato json``.
        output: Destination Markdown path.

    Returns:
        The Markdown text written to ``output``.

    Raises:
        SystemExit: The file is missing, is not valid JSON, or is not an
            'avaliar' report. A Portuguese message goes to stderr first.
    """
    import json

    from src.reporters.recommendations import RecommendationEngine

    print(f"📋 Gerando recomendações a partir de: {resultado}")

    try:
        with open(resultado, "r", encoding="utf-8") as f:
            dados = json.load(f)
    except FileNotFoundError:
        _exit_with_error(f"Arquivo de resultado não encontrado: {resultado}")
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        _exit_with_error(f"O arquivo {resultado} não é um JSON válido: {exc}")
    except OSError as exc:
        _exit_with_error(f"Não foi possível ler {resultado}: {exc}")

    try:
        report = EvaluationReport.from_dict(dados)
    except (KeyError, TypeError, ValueError) as exc:
        _exit_with_error(
            f"O arquivo {resultado} não é um relatório JSON gerado por "
            f"'avaliar --formato json' (campo ausente ou inválido: {exc})"
        )

    texto = RecommendationEngine(report).gerar_texto()
    with open(output, "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"✅ Recomendações salvas em: {output}")
    return texto


def _exit_with_error(mensagem: str) -> NoReturn:
    """Print an error message to stderr and exit with status 1."""
    print(f"❌ Erro: {mensagem}", file=sys.stderr)
    sys.exit(1)


def comparar(
    relatorio_path: str, artigos: List[str], output: str = "comparativo.xlsx"
) -> str:
    """Generate the literature x automated evaluation comparison spreadsheet.

    Args:
        relatorio_path: Path to the JSON report generated by 'avaliar'.
        artigos: Files or directories with the review article HTML pages.
        output: Destination .xlsx spreadsheet path.

    Returns:
        The generated file path.
    """
    import json

    from src.analyzers.literature import LiteratureAnalyzer
    from src.reporters.comparison import ComparisonReporter

    print("📊 Gerando comparativo: literatura x avaliação automatizada")

    with open(relatorio_path, "r", encoding="utf-8") as f:
        report_data = json.load(f)

    # Collect article HTML files (individual files or directories)
    html_paths: List[str] = []
    for item in artigos:
        path = Path(item)
        if path.is_dir():
            html_paths.extend(str(p) for p in sorted(path.glob("*.html")))
        elif path.is_file():
            html_paths.append(str(path))
        else:
            print(f"⚠️  Aviso: '{item}' não encontrado, ignorando.")

    if not html_paths:
        print(
            "⚠️  Nenhum artigo HTML fornecido — o comparativo terá apenas dados da avaliação."
        )

    # Analyze articles with LiteratureAnalyzer
    analyzer = LiteratureAnalyzer()
    articles = []
    for html_path in html_paths:
        try:
            analysis = analyzer.analyze_article(html_path)
            articles.append(analysis)
            titulo = analysis.get("metadata", {}).get("titulo", html_path)
            print(f"   📄 Artigo analisado: {titulo[:80]}")
        # Keep processing remaining articles even if one analysis fails
        except Exception as exc:  # pylint: disable=broad-exception-caught
            print(f"⚠️  Falha ao analisar '{html_path}': {exc}")

    print(f"   Artigos carregados: {len(articles)}")
    print(f"   Heurísticas no relatório: {len(report_data.get('resultados', []))}")

    reporter = ComparisonReporter(report_data, articles)
    reporter.generate(output)

    rows = reporter.build_comparison_rows()
    summary = reporter.build_summary(rows)
    print(f"✅ Planilha comparativa salva em: {output}")
    print(
        f"   Heurísticas com suporte na literatura: "
        f"{summary['heuristicas_com_suporte_literatura']}/{summary['total_heuristicas']}"
    )
    print(
        f"   Lacunas prioritárias (suportadas e não cumpridas): "
        f"{summary['lacunas_prioritarias']}"
    )

    return output


if __name__ == "__main__":
    main()
