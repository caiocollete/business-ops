from __future__ import annotations

from typing import Any

from src.core.models import Opportunity


class TrendHunterAgent:
    def __init__(self, sources_config: dict[str, Any]) -> None:
        self.sources_config = sources_config

    def discover(
        self,
        niche: str,
        target_country: str,
        source_markets: list[str],
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        candidates = self.sources_config.get("seed_companies", [])
        matched: list[Opportunity] = []
        niche_terms = {token.lower() for token in niche.replace("/", " ").replace(",", " ").split()}
        allowed_markets = {item.lower() for item in source_markets}
        allowed_models = {item.lower() for item in business_models}
        allowed_tickets = {item.lower() for item in tickets}

        enabled_sources = [
            source["name"]
            for source in self.sources_config.get("sources", [])
            if source.get("enabled", False)
        ]

        for raw in candidates:
            raw_tags = {tag.lower() for tag in raw.get("niche_tags", [])}
            category = str(raw.get("category", "")).lower()
            description = str(raw.get("description", "")).lower()
            searchable = raw_tags | set(category.split()) | set(description.split())

            if niche_terms and not searchable.intersection(niche_terms):
                continue
            company_markets = {item.lower() for item in raw.get("source_markets", [])}
            if allowed_markets and not company_markets.intersection(allowed_markets):
                continue
            model = str(raw.get("business_model", "")).lower()
            if allowed_models and model not in allowed_models:
                continue
            ticket = str(raw.get("ticket", "")).lower()
            if allowed_tickets and ticket not in allowed_tickets:
                continue

            local_presence = raw.get("local_presence", {}).get(target_country, [])
            matched.append(
                Opportunity(
                    name=raw["name"],
                    website=raw["website"],
                    origin_country=raw["origin_country"],
                    category=raw["category"],
                    description=raw["description"],
                    problem_solved=raw["problem_solved"],
                    target_audience=raw["target_audience"],
                    business_model=raw["business_model"],
                    ticket=raw["ticket"],
                    price_estimate=raw["price_estimate"],
                    launched_year=raw.get("launched_year"),
                    niche_tags=list(raw.get("niche_tags", [])),
                    growth_signals=list(raw.get("growth_signals", [])),
                    known_customers=list(raw.get("known_customers", [])),
                    local_presence_signals=list(local_presence),
                    source_markets=list(raw.get("source_markets", [])),
                    discovered_from=enabled_sources,
                    sources=[f"seed:{name}" for name in enabled_sources[:3]],
                    target_country=target_country,
                )
            )

        deduped = {company.name: company for company in matched}
        ranked = sorted(
            deduped.values(),
            key=lambda item: (len(item.growth_signals), item.launched_year or 0),
            reverse=True,
        )
        return ranked[:limit]
