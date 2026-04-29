from __future__ import annotations

from typing import Any

from src.core.models import Opportunity


class OpportunityAgent:
    def __init__(self, scoring_config: dict[str, Any]) -> None:
        self.weights = scoring_config.get("weights", {})
        self.thresholds = scoring_config.get("thresholds", {})
        self.heuristics = scoring_config.get("heuristics", {})

    def score(self, opportunity: Opportunity, niche: str) -> Opportunity:
        opportunity.local_market_pain = self._market_pain(opportunity, niche)
        opportunity.ease_of_entry = self._ease_of_entry(opportunity)
        opportunity.revenue_potential = self._revenue_potential(opportunity)

        final_score = (
            opportunity.growth_score * float(self.weights.get("growth_score", 0.30))
            + opportunity.country_gap_score * float(self.weights.get("country_gap_score", 0.30))
            + opportunity.local_market_pain * float(self.weights.get("local_market_pain", 0.20))
            + opportunity.ease_of_entry * float(self.weights.get("ease_of_entry", 0.10))
            + opportunity.revenue_potential * float(self.weights.get("revenue_potential", 0.10))
        )
        opportunity.final_score = round(min(100, max(0, final_score)), 2)
        opportunity.opportunity_score = opportunity.final_score
        opportunity.opportunity_level = self._level(opportunity.final_score)
        opportunity.recommended_strategy = self._strategy(opportunity)
        opportunity.risks = self._risks(opportunity)
        opportunity.tropicalization_suggestion = self._tropicalization(opportunity)
        opportunity.recommended_mvp = self._recommended_mvp(opportunity)
        opportunity.acquisition_channels = self._acquisition_channels(opportunity)
        return opportunity

    def _market_pain(self, opportunity: Opportunity, niche: str) -> float:
        mapping = self.heuristics.get("local_market_pain", {})
        combined = " ".join(opportunity.niche_tags + niche.lower().split())
        for token, score in mapping.items():
            if token != "default" and token in combined:
                return float(score)
        return float(mapping.get("default", 60))

    def _ease_of_entry(self, opportunity: Opportunity) -> float:
        mapping = self.heuristics.get("ease_of_entry", {})
        return float(mapping.get(opportunity.business_model, mapping.get("default", 55)))

    def _revenue_potential(self, opportunity: Opportunity) -> float:
        mapping = self.heuristics.get("revenue_potential", {})
        return float(mapping.get(opportunity.ticket, mapping.get("default", 60)))

    def _level(self, score: float) -> str:
        very_high = float(self.thresholds.get("very_high", 80))
        high = float(self.thresholds.get("high", 60))
        medium = float(self.thresholds.get("medium", 40))
        if score >= very_high:
            return "very_high"
        if score >= high:
            return "high"
        if score >= medium:
            return "medium"
        return "low"

    def _strategy(self, opportunity: Opportunity) -> str:
        if opportunity.presence_level == "none" and opportunity.ticket == "low_ticket":
            return "clone"
        if opportunity.presence_level in {"none", "weak"} and opportunity.ticket == "mid_ticket":
            return "localize"
        if opportunity.ticket == "enterprise":
            return "partner"
        if opportunity.presence_level == "moderate":
            return "resell"
        return "ignore"

    def _risks(self, opportunity: Opportunity) -> list[str]:
        risks = []
        if opportunity.ticket == "enterprise":
            risks.append("Longer enterprise sales cycle.")
        if "legal" in opportunity.category.lower():
            risks.append("Higher regulatory adaptation effort.")
        if opportunity.presence_level in {"moderate", "strong"}:
            risks.append("Local competitive gap may be smaller than expected.")
        if not risks:
            risks.append("Need stronger validation with live external data.")
        return risks

    def _tropicalization(self, opportunity: Opportunity) -> str:
        return (
            f"Translate onboarding, pricing and support for {opportunity.target_country}, "
            "adapt payment methods and local use cases."
        )

    def _recommended_mvp(self, opportunity: Opportunity) -> str:
        return (
            f"Start with a narrow {opportunity.category.lower()} workflow for "
            f"{opportunity.target_audience.lower()}"
        )

    def _acquisition_channels(self, opportunity: Opportunity) -> list[str]:
        channels = ["Founder-led outbound", "LinkedIn content", "Partnerships"]
        if "ecommerce" in opportunity.category.lower():
            channels.append("Shopify communities")
        if "support" in opportunity.category.lower():
            channels.append("Help desk integration partners")
        return channels
