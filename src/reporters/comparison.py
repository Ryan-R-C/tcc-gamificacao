"""Comparison reporter: literature findings vs automated heuristic evaluation.

Generates an Excel (.xlsx) workbook cross-referencing the automated
heuristic evaluation of a platform against the gamification evidence found
in the systematic literature review articles.
"""

from typing import List, Dict, Any
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# Keywords used to detect heuristic mentions in literature article text.
# Each entry maps an EvaluationResult.heuristica_id to search keywords.
HEURISTIC_LITERATURE_KEYWORDS: Dict[str, List[str]] = {
    "cd1_epic_meaning": ["epic meaning", "significado épico", "propósito", "calling"],
    "cd2_development_accomplishment": [
        "accomplishment",
        "realização",
        "progress",
        "achievement",
        "conquista",
    ],
    "cd3_empowerment_creativity": [
        "empowerment",
        "criatividade",
        "creativity",
        "autonomia criativa",
    ],
    "cd4_ownership_possession": ["ownership", "posse", "avatar", "customização"],
    "cd5_social_influence": [
        "social influence",
        "influência social",
        "social presence",
        "interação social",
    ],
    "cd6_scarcity_impatience": [
        "scarcity",
        "escassez",
        "limited time",
        "tempo limitado",
    ],
    "cd7_unpredictability": [
        "unpredictability",
        "imprevisibilidade",
        "curiosity",
        "curiosidade",
        "surprise",
    ],
    "cd8_loss_avoidance": [
        "loss avoidance",
        "perda",
        "fear of losing",
        "aversion to loss",
    ],
    "g1_clareza_objetivos": ["clear goal", "objetivo claro", "goals", "metas"],
    "g2_feedback_imediato": [
        "immediate feedback",
        "feedback imediato",
        "real-time feedback",
    ],
    "g3_progressao_visivel": [
        "visible progress",
        "progresso visível",
        "progress bar",
        "barra de progresso",
    ],
    "g4_reforco_positivo": [
        "positive reinforcement",
        "reforço positivo",
        "reward",
        "recompensa",
        "points",
        "badges",
        "pontos",
        "instant reward",
        "immediate reward",
        "instant gratification",
        "gratificação imediata",
    ],
    "g5_narrativa_coerente": ["narrative", "narrativa", "storytelling", "story"],
    "g6_clareza_mecanicas": [
        "game rules",
        "regras do jogo",
        "clear rules",
        "regras claras",
        "rules of the game",
        "how to play",
        "como jogar",
    ],
    "g7_equilibrio_desafio": ["challenge", "desafio", "difficulty balance", "flow"],
    "g8_autonomia_usuario": ["autonomy", "autonomia", "choice", "escolha"],
    "g9_elementos_sociais": [
        "social feature",
        "social element",
        "elementos sociais",
        "colaboração",
        "collaboration",
        "peer",
    ],
    "g10_personalizacao": [
        "personalization",
        "personalização",
        "adaptive learning",
        "aprendizagem adaptativa",
    ],
    "g11_level_progression": ["level", "nível", "leveling", "level up"],
    "g12_achievement_badge": ["badge", "achievement", "conquista", "medalha"],
    "g13_competitive_leaderboard": [
        "leaderboard",
        "ranking",
        "competition",
        "competição",
    ],
    "g14_mastery_path": ["mastery", "maestria", "skill tree", "learning path"],
    "g15_streak_maintenance": [
        "streak",
        "sequência",
        "daily engagement",
        "habit formation",
    ],
}

# Alignment status labels (user-facing, pt-BR)
STATUS_SUPPORTED_MET = "Suportada pela literatura e cumprida"
STATUS_SUPPORTED_NOT_MET = "NÃO cumprida com suporte na literatura (prioridade alta)"
STATUS_MET_NO_SUPPORT = "Cumprida sem suporte direto na literatura"
STATUS_NOT_MET_NO_SUPPORT = "Não cumprida e sem suporte direto na literatura"

PRIORITY_HIGH = "Alta"
PRIORITY_MEDIUM = "Média"
PRIORITY_LOW = "Baixa"

HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF")
HIGH_PRIORITY_FILL = PatternFill(
    start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
)
MET_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")


class ComparisonReporter:
    """Cross-references automated evaluation results with literature evidence.

    Args:
        report_data: Evaluation report dict (JSONReporter.to_dict() output or
            EvaluationReport.to_dict()).
        articles: List of article analysis dicts as returned by
            LiteratureAnalyzer.analyze_article().
    """

    def __init__(self, report_data: Dict[str, Any], articles: List[Dict[str, Any]]):
        self.report_data = report_data
        self.articles = articles

    def _article_text(self, article: Dict[str, Any]) -> str:
        """Concatenate the searchable text of one article analysis."""
        metadata = article.get("metadata", {})
        parts = [
            str(metadata.get("titulo", "")),
            str(metadata.get("design", "")),
            " ".join(metadata.get("outcomes", []) or []),
            str(metadata.get("conclusao", "")),
            str(article.get("full_text", "")),
        ]
        return " ".join(parts).lower()

    def match_heuristics_to_articles(self) -> Dict[str, List[int]]:
        """Map each heuristic id to indices of articles mentioning it.

        Returns:
            Dict mapping heuristica_id -> sorted list of article indices.
        """
        matches: Dict[str, List[int]] = {}
        article_texts = [self._article_text(a) for a in self.articles]

        for heuristic_id, keywords in HEURISTIC_LITERATURE_KEYWORDS.items():
            indices = []
            for idx, text in enumerate(article_texts):
                if any(keyword.lower() in text for keyword in keywords):
                    indices.append(idx)
            matches[heuristic_id] = sorted(indices)

        return matches

    def build_comparison_rows(self) -> List[Dict[str, Any]]:
        """Build one comparison row per evaluated heuristic.

        Each row contains: heuristic id, name, category, met flag, number of
        supporting articles, supporting article titles and alignment status.
        """
        matches = self.match_heuristics_to_articles()
        rows = []

        for result in self.report_data.get("resultados", []):
            heuristic_id = result.get("heuristica_id", "")
            supporting = matches.get(heuristic_id, [])
            met = result.get("cumprida", False)
            supported = len(supporting) > 0

            if supported and met:
                status = STATUS_SUPPORTED_MET
                priority = PRIORITY_LOW
            elif supported and not met:
                status = STATUS_SUPPORTED_NOT_MET
                priority = PRIORITY_HIGH
            elif met and not supported:
                status = STATUS_MET_NO_SUPPORT
                priority = PRIORITY_LOW
            else:
                status = STATUS_NOT_MET_NO_SUPPORT
                priority = PRIORITY_MEDIUM

            titles = []
            for idx in supporting:
                title = self.articles[idx].get("metadata", {}).get("titulo", "")
                if title:
                    titles.append(title)

            rows.append(
                {
                    "heuristica_id": heuristic_id,
                    "heuristica_nome": result.get("heuristica_nome", ""),
                    "categoria": result.get("categoria", ""),
                    "cumprida": met,
                    "artigos_suporte": len(supporting),
                    "titulos_artigos": titles,
                    "status_alinhamento": status,
                    "prioridade": priority,
                }
            )

        return rows

    def build_summary(self, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build summary statistics for the comparison."""
        total = len(rows)
        met = sum(1 for r in rows if r["cumprida"])
        supported = sum(1 for r in rows if r["artigos_suporte"] > 0)
        high_priority = sum(1 for r in rows if r["prioridade"] == PRIORITY_HIGH)
        aligned = sum(
            1 for r in rows if r["status_alinhamento"] == STATUS_SUPPORTED_MET
        )

        return {
            "plataforma": self.report_data.get("plataforma", ""),
            "data_avaliacao": self.report_data.get("data_avaliacao", ""),
            "score_geral": self.report_data.get("score_geral", 0.0),
            "classificacao": self.report_data.get("classificacao", ""),
            "total_heuristicas": total,
            "heuristicas_cumpridas": met,
            "heuristicas_com_suporte_literatura": supported,
            "alinhadas_suporte_e_cumpridas": aligned,
            "lacunas_prioritarias": high_priority,
            "total_artigos": len(self.articles),
            "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    def build_prioritized_recommendations(
        self, rows: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Recommendations ordered by priority: literature-backed gaps first."""
        recommendations = []
        priority_order = {PRIORITY_HIGH: 0, PRIORITY_MEDIUM: 1, PRIORITY_LOW: 2}

        gaps = [r for r in rows if not r["cumprida"]]
        gaps.sort(key=lambda r: priority_order.get(r["prioridade"], 3))

        for row in gaps:
            recommendations.append(
                {
                    "prioridade": row["prioridade"],
                    "heuristica": f"{row['heuristica_id']} - {row['heuristica_nome']}",
                    "suporte_literatura": row["artigos_suporte"],
                    "acao": self._recommendation_for(row),
                }
            )

        return recommendations

    def _recommendation_for(self, row: Dict[str, Any]) -> str:
        """Recommendation text for one gap row."""
        if row["prioridade"] == PRIORITY_HIGH:
            return (
                "Implementar esta heurística: a literatura indica impacto "
                "positivo e a plataforma ainda não a atende."
            )
        if row["prioridade"] == PRIORITY_MEDIUM:
            return (
                "Avaliar a implementação desta heurística conforme o "
                "contexto da plataforma."
            )
        return "Manter e monitorar esta heurística já atendida."

    def generate(self, output_path: str) -> str:
        """Generate the comparison workbook.

        Args:
            output_path: Destination .xlsx file path.

        Returns:
            The output path written.
        """
        rows = self.build_comparison_rows()
        summary = self.build_summary(rows)
        recommendations = self.build_prioritized_recommendations(rows)

        wb = Workbook()

        self._write_summary_sheet(wb.active, summary)
        self._write_comparison_sheet(wb.create_sheet("Comparativo Heuristicas"), rows)
        self._write_articles_sheet(wb.create_sheet("Artigos"))
        self._write_recommendations_sheet(
            wb.create_sheet("Recomendacoes"), recommendations
        )

        wb.save(output_path)
        return output_path

    def _write_header_row(self, ws, headers: List[str]) -> None:
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")

    def _autosize(self, ws, max_width: int = 60) -> None:
        for column_cells in ws.columns:
            length = max(
                (len(str(cell.value or "")) for cell in column_cells), default=0
            )
            ws.column_dimensions[get_column_letter(column_cells[0].column)].width = min(
                length + 2, max_width
            )

    def _write_summary_sheet(self, ws, summary: Dict[str, Any]) -> None:
        ws.title = "Resumo"
        ws.cell(
            row=1, column=1, value="Comparativo: Literatura x Avaliacao Automatizada"
        )
        ws.cell(row=1, column=1).font = Font(bold=True, size=14)

        labels = [
            ("Plataforma", summary["plataforma"]),
            ("Data da avaliacao", summary["data_avaliacao"]),
            ("Score geral (%)", summary["score_geral"]),
            ("Classificacao", summary["classificacao"]),
            ("Total de heuristicas", summary["total_heuristicas"]),
            ("Heuristicas cumpridas", summary["heuristicas_cumpridas"]),
            (
                "Heuristicas com suporte na literatura",
                summary["heuristicas_com_suporte_literatura"],
            ),
            (
                "Alinhadas (suporte + cumpridas)",
                summary["alinhadas_suporte_e_cumpridas"],
            ),
            ("Lacunas prioritarias", summary["lacunas_prioritarias"]),
            ("Total de artigos analisados", summary["total_artigos"]),
            ("Gerado em", summary["gerado_em"]),
        ]
        for row_idx, (label, value) in enumerate(labels, start=3):
            ws.cell(row=row_idx, column=1, value=label).font = Font(bold=True)
            ws.cell(row=row_idx, column=2, value=value)

        ws.column_dimensions["A"].width = 40
        ws.column_dimensions["B"].width = 50

    def _write_comparison_sheet(self, ws, rows: List[Dict[str, Any]]) -> None:
        headers = [
            "ID",
            "Heuristica",
            "Categoria",
            "Cumprida",
            "Artigos de suporte",
            "Artigos",
            "Status de alinhamento",
            "Prioridade",
        ]
        self._write_header_row(ws, headers)

        for row_idx, row in enumerate(rows, start=2):
            ws.cell(row=row_idx, column=1, value=row["heuristica_id"])
            ws.cell(row=row_idx, column=2, value=row["heuristica_nome"])
            ws.cell(row=row_idx, column=3, value=row["categoria"])
            ws.cell(row=row_idx, column=4, value="Sim" if row["cumprida"] else "Nao")
            ws.cell(row=row_idx, column=5, value=row["artigos_suporte"])
            ws.cell(row=row_idx, column=6, value="; ".join(row["titulos_artigos"]))
            ws.cell(row=row_idx, column=7, value=row["status_alinhamento"])
            ws.cell(row=row_idx, column=8, value=row["prioridade"])

            if row["prioridade"] == PRIORITY_HIGH:
                for col in range(1, len(headers) + 1):
                    ws.cell(row=row_idx, column=col).fill = HIGH_PRIORITY_FILL
            elif row["cumprida"]:
                ws.cell(row=row_idx, column=4).fill = MET_FILL

        self._autosize(ws)
        ws.freeze_panes = "A2"

    def _write_articles_sheet(self, ws) -> None:
        headers = [
            "Titulo",
            "Ano",
            "Journal",
            "Design",
            "Participantes",
            "Desfechos",
            "Conclusao",
            "PRISMA: identificacao",
            "PRISMA: triagem",
            "PRISMA: elegibilidade",
            "PRISMA: incluidos",
        ]
        self._write_header_row(ws, headers)

        for row_idx, article in enumerate(self.articles, start=2):
            metadata = article.get("metadata", {})
            flow = article.get("prisma_flow", {})
            participants = article.get("participants", {})

            ws.cell(row=row_idx, column=1, value=metadata.get("titulo", ""))
            ws.cell(row=row_idx, column=2, value=metadata.get("ano", ""))
            ws.cell(row=row_idx, column=3, value=metadata.get("journal", ""))
            ws.cell(row=row_idx, column=4, value=metadata.get("design", ""))
            ws.cell(
                row=row_idx, column=5, value=participants.get("total_participants", 0)
            )
            ws.cell(
                row=row_idx,
                column=6,
                value="; ".join(metadata.get("outcomes", []) or []),
            )
            ws.cell(row=row_idx, column=7, value=metadata.get("conclusao", ""))
            ws.cell(row=row_idx, column=8, value=flow.get("identification", 0))
            ws.cell(row=row_idx, column=9, value=flow.get("screening", 0))
            ws.cell(row=row_idx, column=10, value=flow.get("eligibility", 0))
            ws.cell(row=row_idx, column=11, value=flow.get("included", 0))

        self._autosize(ws)
        ws.freeze_panes = "A2"

    def _write_recommendations_sheet(
        self, ws, recommendations: List[Dict[str, Any]]
    ) -> None:
        headers = ["Prioridade", "Heuristica", "Artigos de suporte", "Acao recomendada"]
        self._write_header_row(ws, headers)

        for row_idx, rec in enumerate(recommendations, start=2):
            ws.cell(row=row_idx, column=1, value=rec["prioridade"])
            ws.cell(row=row_idx, column=2, value=rec["heuristica"])
            ws.cell(row=row_idx, column=3, value=rec["suporte_literatura"])
            ws.cell(row=row_idx, column=4, value=rec["acao"])

            if rec["prioridade"] == PRIORITY_HIGH:
                for col in range(1, len(headers) + 1):
                    ws.cell(row=row_idx, column=col).fill = HIGH_PRIORITY_FILL

        self._autosize(ws)
        ws.freeze_panes = "A2"
