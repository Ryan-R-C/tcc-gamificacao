"""Geradores de relatório de avaliação heurística."""

import csv
import json
from html import escape
from typing import List, Optional

from src.models.result import EvaluationReport, EvaluationResult


class BaseReporter:
    """Classe base para geradores de relatório."""

    def generate(self, report: EvaluationReport, output_path: str) -> Optional[str]:
        """Write the report to output_path; may also return the text written."""
        raise NotImplementedError

    def _gerar_recomendacoes(self, resultados: List[EvaluationResult]) -> List[str]:
        """Gera recomendações baseadas nos resultados."""
        recomendacoes = []
        for r in resultados:
            if not r.cumprida:
                recomendacoes.extend(r.recomendacoes)
        return list(set(recomendacoes))


class HTMLReporter(BaseReporter):
    """Gera relatório em formato HTML."""

    def generate(self, report: EvaluationReport, output_path: str) -> None:
        html = self._montar_html(report)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

    def _montar_html(self, report: EvaluationReport) -> str:
        cores_severidade = {
            "baixa": "#28a745",
            "media": "#ffc107",
            "alta": "#fd7e14",
            "critico": "#dc3545",
        }

        linhas_resultados = ""
        for r in report.resultados:
            cor = cores_severidade.get(r.severidade, "#6c757d")
            status_classe = "sucesso" if r.cumprida else "falha"
            status_texto = "✓ Cumprida" if r.cumprida else "✗ Não Cumprida"
            evidencias = (
                "<br>".join([f"• {escape(e)}" for e in r.evidencias])
                if r.evidencias
                else "—"
            )
            recomendacoes = (
                "<br>".join([f"• {escape(rec)}" for rec in r.recomendacoes])
                if r.recomendacoes
                else "—"
            )

            linhas_resultados += f"""
            <tr class="{status_classe}">
                <td>{escape(r.heuristica_id)}</td>
                <td>{escape(r.heuristica_nome)}</td>
                <td>{escape(r.categoria)}</td>
                <td><span style="color: {cor}; font-weight: bold"
                    >{escape(r.severidade.upper())}</span></td>
                <td>{r.score * 100:.0f}%</td>
                <td>{status_texto}</td>
                <td>{evidencias}</td>
                <td>{recomendacoes}</td>
            </tr>
            """

        bloco_scorecard = _html_scorecard(report.scorecard) if report.scorecard else ""

        if report.recomendacoes:
            itens_recomendacoes = "".join(
                f"<li>{escape(rec)}</li>" for rec in report.recomendacoes
            )
        else:
            itens_recomendacoes = "<li>Nenhuma recomendação crítica. Parabéns!</li>"

        html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Avaliação Heurística - {escape(report.plataforma)}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f7fa;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .header h1 {{ margin: 0; font-size: 24px; }}
        .header p {{ margin: 10px 0 0; opacity: 0.9; }}
        .stats {{ display: flex; gap: 20px; margin-bottom: 30px; }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            flex: 1;
        }}
        .stat-card h3 {{ margin: 0 0 10px; color: #667eea; }}
        .stat-card .valor {{ font-size: 32px; font-weight: bold; color: #333; }}
        .stat-card .label {{ color: #666; font-size: 14px; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #e0e0e0; }}
        th {{ background: #667eea; color: white; font-weight: 600; }}
        tr.sucesso td {{ background-color: #f0fff4; }}
        tr.falha td {{ background-color: #fff5f5; }}
        tr:hover {{ background-color: #f8f9fa; }}
        .recomendacoes {{
            background: white;
            padding: 25px;
            border-radius: 8px;
            margin-top: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .recomendacoes h3 {{ color: #667eea; margin-top: 0; }}
        .recomendacoes ul {{ padding-left: 20px; }}
        .classificacao {{
            display: inline-block;
            padding: 6px 12px;
            border-radius: 20px;
            font-weight: bold;
            color: white;
        }}
        .excelente {{ background: #28a745; }}
        .bom {{ background: #17a2b8; }}
        .regular {{ background: #ffc107; color: #333; }}
        .precisa {{ background: #dc3545; }}
        .footer {{ margin-top: 30px; text-align: center; color: #666; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Relatório de Avaliação Heurística</h1>
            <p>Plataforma: {escape(report.plataforma)} | Data: {escape(report.data_avaliacao)}</p>
        </div>

        <div class="stats">
            <div class="stat-card">
                <h3>Score Geral</h3>
                <div class="valor">{report.score_geral:.1f}%</div>
                <div class="label">Conformidade total</div>
            </div>
            <div class="stat-card">
                <h3>Heurísticas Cumpridas</h3>
                <div class="valor">{report.heuristicas_cumpridas}/{report.total_heuristicas}</div>
                <div class="label">{report.percentual_cumprimento:.0f}% de conformidade</div>
            </div>
            <div class="stat-card">
                <h3>Classificação</h3>
                <div class="valor classificacao {escape(report.classificacao.lower())}"
                    >{escape(report.classificacao)}</div>
                <div class="label">Avaliação geral</div>
            </div>
        </div>

        {bloco_scorecard}

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Heurística</th>
                    <th>Categoria</th>
                    <th>Severidade</th>
                    <th>Score</th>
                    <th>Status</th>
                    <th>Evidências</th>
                    <th>Recomendações</th>
                </tr>
            </thead>
            <tbody>
                {linhas_resultados}
            </tbody>
        </table>

        <div class="recomendacoes">
            <h3>📋 Recomendações de Melhoria</h3>
            <ul>
                {itens_recomendacoes}
            </ul>
        </div>

        <div class="footer">
            Gerado pela ferramenta de avaliação heurística de gamificação - TCC UNINTER
        </div>
    </div>
</body>
</html>"""

        return html


class JSONReporter(BaseReporter):
    """Gera relatório em formato JSON."""

    def generate(self, report: EvaluationReport, output_path: str) -> None:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, indent=2, ensure_ascii=False)


class MarkdownReporter(BaseReporter):
    """Gera relatório em formato Markdown."""

    def generate(self, report: EvaluationReport, output_path: str) -> str:
        lines = [
            "# Relatório de Avaliação Heurística",
            "",
            f"**Plataforma:** {report.plataforma}",
            f"**Data:** {report.data_avaliacao}",
            f"**Score Geral:** {report.score_geral:.1f}%",
            f"**Classificação:** {report.classificacao}",
            f"**Heurísticas Cumpridas:** {report.heuristicas_cumpridas}/"
            f"{report.total_heuristicas} ({report.percentual_cumprimento:.0f}%)",
            "",
            "## Resultados por Heurística",
            "",
            "| ID | Heurística | Categoria | Severidade | Score | Status |",
            "|----|------------|-----------|------------|-------|--------|",
        ]

        for r in report.resultados:
            status = "✓" if r.cumprida else "✗"
            lines.append(
                f"| {r.heuristica_id} | {r.heuristica_nome} | {r.categoria} "
                f"| {r.severidade} | {r.score*100:.0f}% | {status} |"
            )

        if report.scorecard:
            lines.extend(_linhas_scorecard_markdown(report.scorecard))

        lines.extend(
            [
                "",
                "## Recomendações",
                "",
            ]
        )

        for rec in report.recomendacoes:
            lines.append(f"- {rec}")

        content = "\n".join(lines)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)

        return content


NOMES_CRITERIOS = {
    "conformidade": "Conformidade geral",
    "gravidade": "Gravidade",
    "gamificacao": "Cobertura de gamificação",
    "acessibilidade": "Acessibilidade",
}


def _linhas_scorecard_markdown(scorecard: dict) -> List[str]:
    lines = [
        "",
        "## Scorecard",
        "",
        "| Critério | Peso | Score |",
        "|----------|------|-------|",
    ]
    for nome, dados in scorecard["criterios"].items():
        score = "não avaliado" if dados["score"] is None else f"{dados['score']:.1f}%"
        lines.append(
            f"| {NOMES_CRITERIOS.get(nome, nome)} | {dados['peso'] * 100:.0f}% | {score} |"
        )
    lines.extend(
        [
            "",
            f"**Score final:** {_texto_score_final(scorecard)} ({scorecard['classificacao']})",
        ]
    )
    return lines


def _texto_score_final(scorecard: dict) -> str:
    score = scorecard["score_final"]
    return "sem dados" if score is None else f"{score:.1f}%"


def _html_scorecard(scorecard: dict) -> str:
    linhas = "".join(
        f"<tr><td>{escape(NOMES_CRITERIOS.get(nome, nome))}</td><td>{dados['peso'] * 100:.0f}%</td>"
        f"<td>{'não avaliado' if dados['score'] is None else format(dados['score'], '.1f') + '%'}"
        "</td></tr>"
        for nome, dados in scorecard["criterios"].items()
    )
    score_final = (
        f"{_texto_score_final(scorecard)} ({escape(scorecard['classificacao'])})"
    )
    return f"""<div class="recomendacoes" style="margin: 0 0 30px">
            <h3>🎯 Scorecard</h3>
            <table>
                <thead><tr><th>Critério</th><th>Peso</th><th>Score</th></tr></thead>
                <tbody>{linhas}</tbody>
            </table>
            <p><strong>Score final:</strong> {score_final}</p>
        </div>"""


class CSVReporter(BaseReporter):
    """CSV report: one row per heuristic, for spreadsheets."""

    COLUNAS = [
        "heuristica_id",
        "heuristica_nome",
        "categoria",
        "severidade",
        "wcag_criterio",
        "cumprida",
        "score",
        "evidencias",
        "recomendacoes",
    ]

    def generate(self, report: EvaluationReport, output_path: str) -> None:
        # utf-8-sig: Excel only reads accented characters in a CSV that has a BOM.
        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.COLUNAS)
            writer.writeheader()
            for r in report.resultados:
                writer.writerow(
                    {
                        k: _celula_segura(v)
                        for k, v in {
                            "heuristica_id": r.heuristica_id,
                            "heuristica_nome": r.heuristica_nome,
                            "categoria": r.categoria,
                            "severidade": r.severidade,
                            "wcag_criterio": r.wcag_criterio or "",
                            "cumprida": "sim" if r.cumprida else "nao",
                            "score": f"{r.score * 100:.0f}",
                            "evidencias": " | ".join(r.evidencias),
                            "recomendacoes": " | ".join(r.recomendacoes),
                        }.items()
                    }
                )


def _celula_segura(valor: str) -> str:
    """Prevent formula injection in Excel/LibreOffice by prefixing ``'``."""
    if valor and valor[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + valor
    return valor
