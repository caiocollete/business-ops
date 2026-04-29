from __future__ import annotations

from datetime import datetime

from src.core.models import Opportunity


class ValidationAgent:
    def validate(self, opportunity: Opportunity) -> Opportunity:
        current_year = datetime.utcnow().year
        recency_bonus = max(0, 15 - max(0, current_year - (opportunity.launched_year or current_year)) * 3)
        signal_score = min(55, len(opportunity.growth_signals) * 12)
        customer_bonus = min(20, len(opportunity.known_customers) * 6)
        score = min(100, 20 + recency_bonus + signal_score + customer_bonus)

        if score >= 75:
            traction_level = "high"
        elif score >= 50:
            traction_level = "medium"
        else:
            traction_level = "low"

        opportunity.growth_score = round(score, 2)
        opportunity.traction_level = traction_level
        opportunity.evidence_summary = "; ".join(opportunity.growth_signals[:4]) or "No strong evidence collected."
        opportunity.sources.extend(["heuristic:growth_scoring", "heuristic:customer_bonus"])
        return opportunity
