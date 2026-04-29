#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.agents.country_gap_agent import CountryGapAgent
from src.agents.opportunity_agent import OpportunityAgent
from src.agents.report_writer_agent import ReportWriterAgent
from src.agents.trend_hunter import TrendHunterAgent
from src.agents.validation_agent import ValidationAgent
from src.core.config import load_yaml_like
from src.core.storage import ensure_runtime_dirs, load_history, make_run_id, save_csv, save_json, save_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SaaS Gap Agent CLI")
    parser.add_argument("--target-country")
    parser.add_argument("--source-markets", default="")
    parser.add_argument("--source-mode", choices=["live"], default="live")
    parser.add_argument("--niche")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--business-model", default="")
    parser.add_argument("--ticket", default="")
    parser.add_argument("--language", default="pt-BR")
    parser.add_argument("--resume", default="")
    return parser


def parse_csv_arg(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def configure_logging(log_path: Path) -> None:
    logging.basicConfig(
        filename=str(log_path),
        filemode="w",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )


def validate_args(args: argparse.Namespace) -> None:
    if args.resume:
        return
    if not args.target_country:
        raise SystemExit("--target-country is required when --resume is not used")
    if not args.niche:
        raise SystemExit("--niche is required when --resume is not used")
    if args.limit <= 0:
        raise SystemExit("--limit must be a positive integer")
    if args.source_mode != "live":
        raise SystemExit("Only --source-mode live is supported. Fake data execution is disabled.")


def find_history_file(history_dir: Path, resume: str) -> Path:
    if resume == "latest":
        files = sorted(history_dir.glob("*.json"))
        if not files:
            raise SystemExit("No previous runs found.")
        return files[-1]
    path = history_dir / f"{resume}.json"
    if not path.exists():
        raise SystemExit(f"Run id not found: {resume}")
    return path


def run_pipeline(args: argparse.Namespace) -> dict:
    runtime_dirs = ensure_runtime_dirs(REPO_ROOT)

    if args.resume:
        history_path = find_history_file(runtime_dirs["history"], args.resume)
        payload = load_history(history_path)
        print(json.dumps(payload, indent=2))
        return payload

    run_id = make_run_id()
    log_path = runtime_dirs["logs"] / f"{run_id}.log"
    configure_logging(log_path)

    logging.info("Loading configuration files")
    scoring_config = load_yaml_like(REPO_ROOT / "config" / "scoring.yml")
    sources_config = load_yaml_like(REPO_ROOT / "config" / "sources.yml")

    source_markets = parse_csv_arg(args.source_markets)
    business_models = parse_csv_arg(args.business_model)
    tickets = parse_csv_arg(args.ticket)

    if not source_markets:
        source_markets = ["United States", "United Kingdom", "Europe"]
    if not business_models:
        business_models = ["micro_saas", "b2b_saas"]
    if not tickets:
        tickets = ["low_ticket", "mid_ticket", "enterprise"]

    params = {
        "run_id": run_id,
        "target_country": args.target_country,
        "niche": args.niche,
        "language": args.language,
        "source_mode": args.source_mode,
    }

    logging.info("Running discovery pipeline")
    trend_hunter = TrendHunterAgent(sources_config)
    validation_agent = ValidationAgent()
    country_gap_agent = CountryGapAgent()
    opportunity_agent = OpportunityAgent(scoring_config)
    report_writer = ReportWriterAgent()

    opportunities, source_runs = trend_hunter.discover(
        niche=args.niche,
        target_country=args.target_country,
        source_markets=source_markets,
        limit=args.limit,
        business_models=business_models,
        tickets=tickets,
        source_mode=args.source_mode,
    )
    params["source_runs"] = [
        {"name": run.name, "status": run.status, "detail": run.detail, "count": run.count}
        for run in source_runs
    ]
    logging.info("Discovered %s opportunities", len(opportunities))
    if not opportunities:
        raise SystemExit(
            "No live opportunities were found. Check network access, enabled sources, and required API tokens. "
            "The CLI does not fall back to seed or synthetic data."
        )

    enriched = []
    for opportunity in opportunities:
        opportunity = validation_agent.validate(opportunity)
        opportunity = country_gap_agent.assess(opportunity)
        opportunity = opportunity_agent.score(opportunity, args.niche)
        enriched.append(opportunity)

    enriched.sort(key=lambda item: item.final_score, reverse=True)

    report = report_writer.render(enriched, params)
    report_path = runtime_dirs["reports"] / f"{run_id}.md"
    csv_path = runtime_dirs["processed"] / f"{run_id}.csv"
    history_path = runtime_dirs["history"] / f"{run_id}.json"

    save_text(report_path, report)
    save_csv(csv_path, enriched)

    payload = {
        "run_id": run_id,
        "target_country": args.target_country,
        "niche": args.niche,
        "language": args.language,
        "source_mode": args.source_mode,
        "report_path": str(report_path),
        "csv_path": str(csv_path),
        "log_path": str(log_path),
        "opportunity_count": len(enriched),
        "source_runs": params["source_runs"],
        "top_opportunities": [
            {
                "name": item.name,
                "final_score": item.final_score,
                "recommended_strategy": item.recommended_strategy,
            }
            for item in enriched[:3]
        ],
    }
    save_json(history_path, payload)
    logging.info("Saved artifacts for run %s", run_id)
    print(json.dumps(payload, indent=2))
    return payload


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    validate_args(args)
    run_pipeline(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
