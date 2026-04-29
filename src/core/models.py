from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime


@dataclass
class Opportunity:
    name: str
    website: str
    origin_country: str
    category: str
    description: str
    problem_solved: str
    target_audience: str
    business_model: str
    ticket: str
    price_estimate: str
    launched_year: int | None = None
    niche_tags: list[str] = field(default_factory=list)
    growth_signals: list[str] = field(default_factory=list)
    known_customers: list[str] = field(default_factory=list)
    local_presence_signals: list[str] = field(default_factory=list)
    source_markets: list[str] = field(default_factory=list)
    discovered_from: list[str] = field(default_factory=list)
    evidence_summary: str = ""
    gap_summary: str = ""
    traction_level: str = "low"
    presence_level: str = "none"
    opportunity_level: str = "low"
    recommended_strategy: str = "ignore"
    growth_score: float = 0.0
    country_gap_score: float = 0.0
    local_market_pain: float = 0.0
    ease_of_entry: float = 0.0
    revenue_potential: float = 0.0
    opportunity_score: float = 0.0
    final_score: float = 0.0
    risks: list[str] = field(default_factory=list)
    tropicalization_suggestion: str = ""
    recommended_mvp: str = ""
    acquisition_channels: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    target_country: str = ""
    collected_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        data = asdict(self)
        for key, value in list(data.items()):
            if isinstance(value, list):
                data[key] = " | ".join(str(item) for item in value)
        return data
