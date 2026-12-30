"""Gerador de recomendações de melhoria a partir de resultados de avaliação."""

from typing import List, Dict, Any
from datetime import datetime

from src.models.result import EvaluationReport, EvaluationResult


class RecommendationEngine:
    """Gera recomendações priorizadas baseadas nos resultados da avaliação."""

    def __init__(self, report: EvaluationReport):
        self.report = report

    def gerar_recomendacoes(self) -> List[Dict[str, Any]]:
        """Gera lista de recomendações priorizadas por severidade e categoria."""
        recomendacoes = []

        # Agrupar resultados não cumpridos por severidade
        nao_cumpridas = [r for r in self.report.resultados if not r.cumprida]

        # Ordenar por severidade
        ordem_severidade = {"critico": 0, "alta": 1, "media": 2, "baixa": 3}
        nao_cumpridas.sort(key=lambda r: ordem_severidade.get(r.severidade, 99))

        for r in nao_cumpridas:
            for rec in r.recomendacoes:
                recomendacoes.append(
                    {
                        "heuristica_id": r.heuristica_id,
                        "heuristica_nome": r.heuristica_nome,
                        "categoria": r.categoria,
                        "severidade": r.severidade,
                        "recomendacao": rec,
                        "prioridade": self._calcular_prioridade(r),
                    }
                )

        return recomendacoes

    def _calcular_prioridade(self, resultado: EvaluationResult) -> str:
        """Calcula prioridade baseada em severidade e categoria."""
        pesos_severidade = {"critico": 4, "alta": 3, "media": 2, "baixa": 1}
        pesos_categoria = {
            "usabilidade": 3,
            "acessibilidade": 3,
            "gamificacao": 2,
            "educacional": 1,
        }

        score = pesos_severidade.get(resultado.severidade, 0) + pesos_categoria.get(
            resultado.categoria, 0
        )

        if score >= 6:
            return "alta"
        if score >= 4:
            return "media"
        return "baixa"

    @staticmethod
    def _linha_scorecard(scorecard: Dict[str, Any]) -> str:
        """Format the weighted scorecard line (metodologia, section 8)."""
        score_final = scorecard.get("score_final")
        valor = "sem dados" if score_final is None else f"{score_final:.1f}%"
        return f"Scorecard: {valor} ({scorecard.get('classificacao', 'sem dados')})"

    def gerar_texto(self) -> str:
        """Gera relatório de recomendações em formato de texto."""
        recs = self.gerar_recomendacoes()

        linhas = [
            "# Recomendações de Melhoria",
            "",
            f"Plataforma: {self.report.plataforma}",
            f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            f"Score geral: {self.report.score_geral:.1f}%",
            f"Classificação: {self.report.classificacao}",
        ]
        if self.report.scorecard is not None:
            linhas.append(self._linha_scorecard(self.report.scorecard))
        linhas += [
            "",
            "## Resumo",
            f"Total de recomendações: {len(recs)}",
            "",
        ]

        # Contar por prioridade
        por_prioridade = {"alta": 0, "media": 0, "baixa": 0}
        for r in recs:
            por_prioridade[r["prioridade"]] += 1

        linhas.extend(
            [
                f"- Alta prioridade: {por_prioridade['alta']}",
                f"- Média prioridade: {por_prioridade['media']}",
                f"- Baixa prioridade: {por_prioridade['baixa']}",
                "",
                "## Detalhamento por Prioridade",
                "",
            ]
        )

        for prioridade in ["alta", "media", "baixa"]:
            recs_p = [r for r in recs if r["prioridade"] == prioridade]
            if recs_p:
                linhas.append(f"### {prioridade.title()} Prioridade")
                linhas.append("")
                for r in recs_p:
                    linhas.append(
                        f"- **{r['heuristica_nome']}** "
                        f"({r['categoria']}, severidade: {r['severidade']})"
                    )
                    linhas.append(f"  - {r['recomendacao']}")
                linhas.append("")

        return "\n".join(linhas)


def gerar_recomendacoes_para_relatorio(report: EvaluationReport) -> List[str]:
    """Função utilitária para extrair recomendações únicas de um relatório."""
    engine = RecommendationEngine(report)
    recs = engine.gerar_recomendacoes()
    # Retorna recomendações únicas por texto
    textos_vistos = set()
    unicas = []
    for r in recs:
        if r["recomendacao"] not in textos_vistos:
            textos_vistos.add(r["recomendacao"])
            unicas.append(r["recomendacao"])
    return unicas
