from __future__ import annotations

from typing import Any

from src.agents.source_adapters import SourceRun, fetch_from_enabled_sources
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
        source_mode: str = "live",
    ) -> tuple[list[Opportunity], list[SourceRun]]:
        if source_mode != "live":
            raise ValueError("Only live source mode is allowed. Seed and hybrid modes are disabled.")

        matched, runs = fetch_from_enabled_sources(
            self.sources_config,
            niche=niche,
            target_country=target_country,
            limit=limit,
            business_models=business_models,
            tickets=tickets,
        )

        filtered = self._filter_candidates(
            matched,
            niche=niche,
            source_markets=source_markets,
            business_models=business_models,
            tickets=tickets,
        )
        deduped = self._dedupe(filtered)
        ranked = sorted(
            deduped,
            key=lambda item: (len(item.growth_signals), item.launched_year or 0),
            reverse=True,
        )
        return ranked[:limit], runs

    def _filter_candidates(
        self,
        candidates: list[Opportunity],
        niche: str,
        source_markets: list[str],
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        niche_terms = {token.lower() for token in niche.replace("/", " ").replace(",", " ").split()}
        allowed_markets = {item.lower() for item in source_markets}
        allowed_models = {item.lower() for item in business_models}
        allowed_tickets = {item.lower() for item in tickets}
        filtered: list[Opportunity] = []

        for company in candidates:
            searchable = (
                set(company.name.lower().split())
                | {tag.lower() for tag in company.niche_tags}
                | set(company.category.lower().split())
                | set(company.description.lower().split())
            )
            if niche_terms and not searchable.intersection(niche_terms):
                continue

            company_markets = {item.lower() for item in company.source_markets}
            if (
                allowed_markets
                and company_markets
                and "global" not in company_markets
                and not company_markets.intersection(allowed_markets)
            ):
                continue

            if allowed_models and company.business_model.lower() not in allowed_models:
                continue
            if allowed_tickets and company.ticket.lower() not in allowed_tickets:
                continue
            filtered.append(company)

        return filtered

    def _dedupe(self, candidates: list[Opportunity]) -> list[Opportunity]:
        merged: dict[str, Opportunity] = {}
        for company in candidates:
            key = self._normalize_key(company)
            existing = merged.get(key)
            if not existing:
                merged[key] = company
                continue

            existing.growth_signals = _combine(existing.growth_signals, company.growth_signals)
            existing.known_customers = _combine(existing.known_customers, company.known_customers)
            existing.local_presence_signals = _combine(existing.local_presence_signals, company.local_presence_signals)
            existing.source_markets = _combine(existing.source_markets, company.source_markets)
            existing.discovered_from = _combine(existing.discovered_from, company.discovered_from)
            existing.sources = _combine(existing.sources, company.sources)
            existing.niche_tags = _combine(existing.niche_tags, company.niche_tags)
            existing.description = existing.description or company.description
            existing.problem_solved = existing.problem_solved or company.problem_solved
            existing.target_audience = existing.target_audience if existing.target_audience != "Unknown" else company.target_audience
            existing.website = existing.website or company.website
            existing.origin_country = existing.origin_country if existing.origin_country != "Unknown" else company.origin_country
            if not existing.launched_year:
                existing.launched_year = company.launched_year

        return list(merged.values())

    def _normalize_key(self, company: Opportunity) -> str:
        if company.website.strip():
            return company.website.strip().lower()
        return company.name.strip().lower()


def _combine(left: list[str], right: list[str]) -> list[str]:
    seen: list[str] = []
    for value in left + right:
        if value and value not in seen:
            seen.append(value)
    return seen
