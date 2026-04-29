from __future__ import annotations

from src.core.models import Opportunity


class CountryGapAgent:
    def assess(self, opportunity: Opportunity) -> Opportunity:
        signal_count = len(opportunity.local_presence_signals)
        if signal_count == 0:
            presence_level = "none"
            score = 95
        elif signal_count == 1:
            presence_level = "weak"
            score = 78
        elif signal_count <= 3:
            presence_level = "moderate"
            score = 52
        else:
            presence_level = "strong"
            score = 20

        opportunity.country_gap_score = float(score)
        opportunity.presence_level = presence_level
        opportunity.gap_summary = (
            "No relevant local presence signals found."
            if signal_count == 0
            else "Local presence signals: " + ", ".join(opportunity.local_presence_signals)
        )
        opportunity.sources.append(f"heuristic:country_gap:{opportunity.target_country}")
        return opportunity
