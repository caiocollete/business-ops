from __future__ import annotations

from statistics import mean

from src.core.models import Opportunity


class ReportWriterAgent:
    def render(self, opportunities: list[Opportunity], params: dict[str, object]) -> str:
        lines: list[str] = []
        lines.append("# SaaS Gap Report")
        lines.append("")
        lines.append("## Executive Summary")
        lines.append("")
        lines.append(f"- Target country: {params['target_country']}")
        lines.append(f"- Niche: {params['niche']}")
        lines.append(f"- Source mode: {params.get('source_mode', 'hybrid')}")
        lines.append(f"- Opportunities analyzed: {len(opportunities)}")
        if opportunities:
            avg_score = round(mean(item.final_score for item in opportunities), 2)
            lines.append(f"- Average final score: {avg_score}")
        source_runs = params.get("source_runs", [])
        if source_runs:
            lines.append("- Source summary:")
            for run in source_runs:
                if isinstance(run, dict):
                    lines.append(
                        f"  - {run['name']}: {run['status']} ({run['count']}) - {run['detail']}"
                    )
        lines.append("")
        lines.append("## Top 3 Opportunities")
        lines.append("")
        for item in opportunities[:3]:
            lines.append(
                f"- **{item.name}**: score {item.final_score}, strategy `{item.recommended_strategy}`, "
                f"presence `{item.presence_level}`"
            )
        lines.append("")
        lines.append("## Ranked Table")
        lines.append("")
        lines.append("| Rank | SaaS | Country | Category | Final Score | Opportunity | Strategy |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for index, item in enumerate(opportunities, start=1):
            lines.append(
                f"| {index} | {item.name} | {item.origin_country} | {item.category} | "
                f"{item.final_score} | {item.opportunity_level} | {item.recommended_strategy} |"
            )
        lines.append("")
        lines.append("## Individual Analysis")
        lines.append("")
        for item in opportunities:
            lines.extend(self._render_item(item))
        lines.append("## Next Steps")
        lines.append("")
        lines.append("1. Validate the top 3 manually with live market research.")
        lines.append("2. Interview local buyers to confirm pain and urgency.")
        lines.append("3. Choose clone, localize or partner path per score and risk profile.")
        return "\n".join(lines)

    def _render_item(self, item: Opportunity) -> list[str]:
        return [
            f"### {item.name}",
            "",
            f"- Site oficial: {item.website}",
            f"- Pais de origem: {item.origin_country}",
            f"- Descricao curta: {item.description}",
            f"- Problema resolvido: {item.problem_solved}",
            f"- Publico-alvo: {item.target_audience}",
            f"- Modelo de receita: {item.business_model}",
            f"- Preco estimado: {item.price_estimate}",
            f"- Sinais de crescimento: {', '.join(item.growth_signals) or 'N/A'}",
            f"- Presenca no pais-alvo: {item.presence_level}",
            f"- Nivel de oportunidade: {item.opportunity_level}",
            f"- Score final: {item.final_score}",
            f"- Riscos: {', '.join(item.risks)}",
            f"- Sugestao de tropicalizacao: {item.tropicalization_suggestion}",
            f"- MVP recomendado: {item.recommended_mvp}",
            f"- Canais de aquisicao: {', '.join(item.acquisition_channels)}",
            f"- Evidence summary: {item.evidence_summary}",
            f"- Gap summary: {item.gap_summary}",
            f"- Fontes consultadas: {', '.join(item.sources)}",
            "",
        ]
