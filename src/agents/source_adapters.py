from __future__ import annotations

import json
import logging
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from src.core.http import HttpError, get_json
from src.core.models import Opportunity

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class SourceRun:
    name: str
    status: str
    detail: str
    count: int = 0


class BaseSourceAdapter:
    source_name = "unknown"

    def fetch(
        self,
        niche: str,
        target_country: str,
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        raise NotImplementedError

    def _default_business_model(self, business_models: list[str]) -> str:
        return business_models[0] if business_models else "b2b_saas"

    def _default_ticket(self, tickets: list[str]) -> str:
        return tickets[0] if tickets else "mid_ticket"

    def _infer_tags(self, niche: str, extra: list[str] | None = None) -> list[str]:
        tags = [token.lower() for token in niche.replace("/", " ").replace(",", " ").split()]
        if extra:
            tags.extend(item.lower() for item in extra)
        return sorted({tag for tag in tags if tag})


class ProductHuntAdapter(BaseSourceAdapter):
    source_name = "Product Hunt"

    def fetch(
        self,
        niche: str,
        target_country: str,
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        rows = _run_playwright_scraper("product_hunt", niche, limit)
        return _rows_to_opportunities(
            rows,
            source_name=self.source_name,
            source_tag="product_hunt:playwright",
            niche=niche,
            target_country=target_country,
            business_model=self._default_business_model(business_models),
            ticket=self._default_ticket(tickets),
            default_category="Product Hunt launch",
        )


class G2Adapter(BaseSourceAdapter):
    source_name = "G2"

    def fetch(
        self,
        niche: str,
        target_country: str,
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        rows = _run_playwright_scraper("g2", niche, limit)
        return _rows_to_opportunities(
            rows,
            source_name=self.source_name,
            source_tag="g2:playwright",
            niche=niche,
            target_country=target_country,
            business_model=self._default_business_model(business_models),
            ticket=self._default_ticket(tickets),
            default_category="G2 product listing",
        )


class HackerNewsAdapter(BaseSourceAdapter):
    source_name = "Hacker News"
    base_url = "https://hacker-news.firebaseio.com/v0"

    def fetch(
        self,
        niche: str,
        target_country: str,
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        story_ids = get_json(f"{self.base_url}/topstories.json")
        candidates: list[Opportunity] = []
        niche_terms = {term.lower() for term in niche.split()}

        for story_id in story_ids[: min(limit * 10, 80)]:
            item = get_json(f"{self.base_url}/item/{story_id}.json")
            if not isinstance(item, dict) or item.get("type") != "story":
                continue
            title = item.get("title", "")
            lowered_title = title.lower()
            if not (lowered_title.startswith("show hn:") or lowered_title.startswith("launch hn:")):
                continue
            text = item.get("text", "")
            haystack = f"{title} {text}".lower()
            if niche_terms and not any(term in haystack for term in niche_terms):
                continue
            company_name = title.split(":", 1)[1].strip() if ":" in title else title
            candidates.append(
                Opportunity(
                    name=company_name[:120] or f"HN story {story_id}",
                    website=item.get("url") or f"https://news.ycombinator.com/item?id={story_id}",
                    origin_country="Unknown",
                    category="Hacker News launch",
                    description=_clean_text(text) or title,
                    problem_solved="Product or launch shared on Hacker News.",
                    target_audience="Founders, builders and technical operators",
                    business_model=self._default_business_model(business_models),
                    ticket=self._default_ticket(tickets),
                    price_estimate="Unknown",
                    launched_year=_extract_unix_year(item.get("time")),
                    niche_tags=self._infer_tags(niche, ["hacker-news"]),
                    growth_signals=[
                        f"HN score: {item.get('score', 0)}",
                        f"HN comments: {item.get('descendants', 0)}",
                        "Show HN or Launch HN post",
                    ],
                    source_markets=["Global"],
                    discovered_from=[self.source_name],
                    sources=["hacker_news:firebase_api"],
                    target_country=target_country,
                )
            )
            if len(candidates) >= limit:
                break

        return candidates


class RedditAdapter(BaseSourceAdapter):
    source_name = "Reddit"

    def fetch(
        self,
        niche: str,
        target_country: str,
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        rows = _run_playwright_scraper("reddit", niche, limit)
        return _rows_to_opportunities(
            rows,
            source_name=self.source_name,
            source_tag="reddit:playwright",
            niche=niche,
            target_country=target_country,
            business_model=self._default_business_model(business_models),
            ticket=self._default_ticket(tickets),
            default_category="Reddit discussion",
        )


class YCombinatorAdapter(BaseSourceAdapter):
    source_name = "Y Combinator"
    base_url = "https://www.ycombinator.com/companies/industry"

    def fetch(
        self,
        niche: str,
        target_country: str,
        limit: int,
        business_models: list[str],
        tickets: list[str],
    ) -> list[Opportunity]:
        slugs = _yc_industry_slugs(niche)
        rows = _run_playwright_scraper("y_combinator", niche, limit, {"slugs": slugs})
        return _rows_to_opportunities(
            rows,
            source_name=self.source_name,
            source_tag="ycombinator:playwright",
            niche=niche,
            target_country=target_country,
            business_model=self._default_business_model(business_models),
            ticket=self._default_ticket(tickets),
            default_category="Y Combinator company",
        )


def build_adapters() -> dict[str, BaseSourceAdapter]:
    return {
        "product_hunt": ProductHuntAdapter(),
        "g2": G2Adapter(),
        "hacker_news": HackerNewsAdapter(),
        "reddit": RedditAdapter(),
        "y_combinator": YCombinatorAdapter(),
    }


def fetch_from_enabled_sources(
    sources_config: dict[str, Any],
    niche: str,
    target_country: str,
    limit: int,
    business_models: list[str],
    tickets: list[str],
) -> tuple[list[Opportunity], list[SourceRun]]:
    adapters = build_adapters()
    opportunities: list[Opportunity] = []
    runs: list[SourceRun] = []

    for source in sources_config.get("sources", []):
        if not source.get("enabled", False):
            continue
        if source.get("mode") != "live":
            continue

        adapter_key = source.get("adapter")
        adapter = adapters.get(adapter_key)
        if not adapter:
            runs.append(
                SourceRun(
                    name=source.get("name", adapter_key or "unknown"),
                    status="skipped",
                    detail="No adapter implemented",
                    count=0,
                )
            )
            continue

        try:
            fetched = adapter.fetch(
                niche=niche,
                target_country=target_country,
                limit=source.get("limit", limit),
                business_models=business_models,
                tickets=tickets,
            )
            opportunities.extend(fetched)
            runs.append(
                SourceRun(
                    name=source.get("name", adapter.source_name),
                    status="ok",
                    detail="Fetched successfully",
                    count=len(fetched),
                )
            )
        except Exception as exc:
            logging.warning("Source %s failed: %s", source.get("name", adapter_key), exc)
            runs.append(
                SourceRun(
                    name=source.get("name", adapter.source_name),
                    status="error",
                    detail=str(exc),
                    count=0,
                )
            )

    return opportunities, runs


def _run_playwright_scraper(
    source: str,
    niche: str,
    limit: int,
    extra: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    command = [
        "node",
        str(REPO_ROOT / "scripts" / "scrapers" / "collect.mjs"),
        source,
        niche,
        str(limit),
        json.dumps(extra or {}),
    ]
    try:
        result = subprocess.run(
            command,
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=90,
        )
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.strip() or exc.stdout.strip() or str(exc)
        raise HttpError(f"Playwright scraper failed for {source}: {stderr}") from exc
    except subprocess.TimeoutExpired as exc:
        raise HttpError(f"Playwright scraper timed out for {source}") from exc

    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise HttpError(f"Playwright scraper returned invalid JSON for {source}") from exc
    return payload.get("items", [])


def _rows_to_opportunities(
    rows: list[dict[str, Any]],
    *,
    source_name: str,
    source_tag: str,
    niche: str,
    target_country: str,
    business_model: str,
    ticket: str,
    default_category: str,
) -> list[Opportunity]:
    candidates: list[Opportunity] = []
    for row in rows:
        name = str(row.get("name", "")).strip()
        if len(name) < 2:
            continue
        description = str(row.get("description", "")).strip()
        category = str(row.get("category", default_category)).strip() or default_category
        url = str(row.get("website") or row.get("url") or "").strip()
        signals = [str(item).strip() for item in row.get("signals", []) if str(item).strip()]
        candidates.append(
            Opportunity(
                name=name,
                website=url,
                origin_country=str(row.get("location", "Unknown")).strip() or "Unknown",
                category=category,
                description=description or name,
                problem_solved=description or name,
                target_audience="Unknown",
                business_model=business_model,
                ticket=ticket,
                price_estimate="Unknown",
                launched_year=_extract_year(row.get("created_at")),
                niche_tags=_infer_tags_from_row(niche, row, category),
                growth_signals=signals or [f"Discovered via {source_name}"],
                source_markets=["Global"],
                discovered_from=[source_name],
                sources=[source_tag],
                target_country=target_country,
            )
        )
    return candidates


def _extract_year(timestamp: str | None) -> int | None:
    if not timestamp:
        return None
    try:
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).year
    except ValueError:
        return None


def _extract_unix_year(value: int | float | None) -> int | None:
    if not value:
        return None
    return datetime.utcfromtimestamp(value).year


def _clean_text(value: str) -> str:
    return value.replace("<p>", " ").replace("</p>", " ").replace("\n", " ").strip()


def _infer_tags_from_row(niche: str, row: dict[str, Any], category: str) -> list[str]:
    tags = [token.lower() for token in niche.replace("/", " ").replace(",", " ").split()]
    extra = []
    for key in ("category", "name"):
        value = row.get(key)
        if isinstance(value, str):
            extra.extend(value.lower().replace("/", " ").replace(",", " ").split())
    extra.extend(category.lower().split())
    return sorted({tag for tag in tags + extra if tag})


def _yc_industry_slugs(niche: str) -> list[str]:
    tokens = niche.lower()
    ordered: list[str] = []
    mapping = [
        ("ai", "artificial-intelligence"),
        ("artificial intelligence", "artificial-intelligence"),
        ("b2b", "b2b"),
        ("saas", "enterprise-software"),
        ("enterprise", "enterprise-software"),
        ("hr", "recruiting-and-talent"),
        ("recruit", "recruiting-and-talent"),
        ("sales", "sales"),
        ("support", "customer-service"),
        ("ecommerce", "retail"),
        ("analytics", "analytics"),
        ("finance", "fintech"),
        ("legal", "legal"),
        ("operations", "operations"),
        ("api", "api"),
    ]
    for needle, slug in mapping:
        if needle in tokens and slug not in ordered:
            ordered.append(slug)
    if not ordered:
        ordered.append("b2b")
    return ordered[:3]
