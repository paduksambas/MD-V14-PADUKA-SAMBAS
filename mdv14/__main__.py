"""Run MD V14 from local JSON signals and optional RSS/Atom feeds."""
from __future__ import annotations

import argparse
import json
import os
from datetime import date, timedelta
from pathlib import Path

from .pipeline import collect_and_run, run_pipeline
from .storage import load_signals, save_json_atomic
from .sqlite_store import SQLiteTrendStore
from .trend_registry import signal_id
from .dashboard import build_dashboard_html
from .advanced_scoring import assess_advanced_trend
from .economic_data import fetch_world_bank_indicators
from .market_data import fetch_fred_market_data, fetch_public_market_data
from .market_analytics import build_market_analytics
from .public_assets import fetch_public_asset_data
from .commodity_data import fetch_world_bank_commodity_data
from .indonesia_intelligence import build_indonesia_economic_intelligence
from .regional_intelligence import build_regional_intelligence, fetch_bps_region_catalog, fetch_bps_regional_tables, load_bps_public_export
from .content_team import ContentTeamOrchestrator


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the MD V14 intelligence pipeline.")
    parser.add_argument("input", nargs="?", help="Optional JSON array of local trend signals.")
    parser.add_argument("--feeds", help="Optional JSON array of RSS/Atom feed definitions.")
    parser.add_argument("--output", default="mdv14-report.json", help="Output report path.")
    parser.add_argument("--database", help="Optional SQLite path for persistent trend history.")
    parser.add_argument("--dashboard", help="Optional path for a self-contained HTML dashboard.")
    parser.add_argument("--limit", type=int, default=10, help="Maximum brief entries.")
    parser.add_argument("--date", default=None, help="Brief date in YYYY-MM-DD format.")
    parser.add_argument("--research-question", default=None, help="Optional question for the auditable multi-source research report (requires --feeds).")
    parser.add_argument("--economic-countries", default="", help="Optional comma-separated ISO alpha-2 country codes for World Bank indicators, e.g. ID,US,CN.")
    parser.add_argument("--economic-start-year", type=int, default=2020, help="First World Bank observation year (default: 2020).")
    parser.add_argument("--economic-end-year", type=int, default=None, help="Last World Bank observation year (default: current year).")
    parser.add_argument("--fred-api-key-env", default="FRED_API_KEY", help="Environment variable holding an optional FRED API key (default: FRED_API_KEY).")
    parser.add_argument("--market-start-date", default=None, help="First public FX/asset/FRED observation date (YYYY-MM-DD; default: 30 days before today).")
    parser.add_argument("--market-end-date", default=None, help="Last public-market observation date (default: today).")
    parser.add_argument("--enable-public-assets", action="store_true", help="Opt in to Stooq daily equity/commodity history; disabled by default because the free endpoint may rate-limit automated runners.")
    parser.add_argument("--regional-data", default=None, help="Optional normalized JSON export of BPS provincial/regency indicator observations.")
    parser.add_argument("--bps-api-key-env", default="BPS_API_KEY", help="Environment variable holding optional BPS WebAPI key (default: BPS_API_KEY).")
    parser.add_argument("--bps-tables-config", default=None, help="Optional JSON configuration of bounded BPS domain/variable/period requests.")
    parser.add_argument("--bps-public-export", default=None, help="Optional public BPS export file (.csv, .xlsx or .json); no API key required.")
    parser.add_argument("--bps-public-config", default=None, help="JSON column mapping/default metadata for --bps-public-export.")
    parser.add_argument("--content-team", action="store_true", help="Generate editorial content package using the 8-Agent team from top brief signals.")
    parser.add_argument("--content-channel", choices=["facebook", "blogger"], default="facebook", help="Editorial channel for 8-Agent production ('facebook' or 'blogger', default: facebook).")
    parser.add_argument("--content-topic", default=None, help="Explicit topic headline for the 8-Agent content engine.")
    parser.add_argument("--content-output-md", default=None, help="Markdown file path to save the 8-Agent editorial dossier.")
    parser.add_argument("--content-output-article-md", default=None, help="Markdown file path to save the generated Blogger article (blogger channel only).")
    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be at least 1")
    local_signals = load_signals(args.input) if args.input else []
    if args.research_question and not args.feeds:
        parser.error("--research-question requires --feeds")
    if args.feeds:
        with open(args.feeds, "r", encoding="utf-8") as handle:
            feeds = json.load(handle)
        if not isinstance(feeds, list) or any(not isinstance(item, dict) for item in feeds):
            parser.error("--feeds must contain a JSON array of objects")
        report = collect_and_run(
            feeds, extra_signals=local_signals, brief_date=args.date, limit=args.limit,
            research_question=args.research_question
        )
    else:
        report = run_pipeline(local_signals, brief_date=args.date, limit=args.limit)

    if args.economic_countries.strip():
        try:
            report["economic_data"] = fetch_world_bank_indicators(
                args.economic_countries, start_year=args.economic_start_year,
                end_year=args.economic_end_year,
            )
        except ValueError as exc:
            parser.error(str(exc))
    market_start_date = args.market_start_date or (date.today() - timedelta(days=30)).isoformat()
    market_end_date = args.market_end_date or date.today().isoformat()
    report["market_data"] = fetch_public_market_data(
        start_date=market_start_date, end_date=market_end_date,
    )
    if args.enable_public_assets:
        report["public_asset_data"] = fetch_public_asset_data(
            start_date=market_start_date, end_date=market_end_date,
        )
    else:
        report["public_asset_data"] = {
            "build": "3.6", "provider": "Stooq public daily CSV",
            "status": "not_requested", "request_count": 0,
            "requests_succeeded": 0, "requests_failed": 0,
            "observation_count": 0, "observations": [], "errors": [],
            "limitations": [
                "Stooq collection is opt-in via --enable-public-assets because its free endpoint may rate-limit automated runner IPs.",
                "No public asset observations were requested in this run.",
            ],
        }
    report["commodity_data"] = fetch_world_bank_commodity_data(
        start_date=(date.today().replace(year=date.today().year - 2)).isoformat(),
        end_date=market_end_date,
    )
    report["indonesia_economic_intelligence"] = build_indonesia_economic_intelligence(
        report.get("economic_data", {}), report.get("commodity_data", {})
    )
    regional_input = []
    if args.regional_data:
        try:
            with open(args.regional_data, "r", encoding="utf-8") as handle:
                regional_input = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            parser.error(f"cannot read --regional-data: {exc}")
    bps_key = os.environ.get(args.bps_api_key_env)
    bps_catalog = fetch_bps_region_catalog(bps_key)
    bps_table_result = {"build": "4.0", "status": "not_configured", "request_count": 0,
                        "requests_succeeded": 0, "requests_failed": 0, "observations": [], "errors": []}
    if args.bps_tables_config:
        try:
            with open(args.bps_tables_config, "r", encoding="utf-8") as handle:
                bps_config = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            parser.error(f"cannot read --bps-tables-config: {exc}")
        bps_table_result = fetch_bps_regional_tables(bps_key, bps_config)
    public_export_result = {"build": "4.1", "status": "not_configured", "observation_count": 0, "observations": [], "rejected_rows": 0}
    if args.bps_public_export:
        if not args.bps_public_config:
            parser.error("--bps-public-export requires --bps-public-config with explicit column mapping and indicator metadata")
        try:
            with open(args.bps_public_config, "r", encoding="utf-8") as handle:
                public_config = json.load(handle)
            public_export_result = load_bps_public_export(args.bps_public_export, public_config)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            parser.error(f"cannot import --bps-public-export: {exc}")
    report["bps_public_export"] = public_export_result
    existing_rows = regional_input.get("observations", []) if isinstance(regional_input, dict) else regional_input
    if not isinstance(existing_rows, list):
        parser.error("--regional-data must contain an observations array or JSON array")
    combined_regional_input = {"observations": existing_rows + bps_table_result.get("observations", []) + public_export_result.get("observations", [])}
    report["bps_regional_tables"] = bps_table_result
    report["regional_intelligence"] = build_regional_intelligence(combined_regional_input, bps_catalog)
    airtable_source = regional_input if isinstance(regional_input, dict) and regional_input.get("source") == "Airtable" else {}
    pending_airtable = airtable_source.get("pending_observations", [])
    pending_airtable = pending_airtable if isinstance(pending_airtable, list) else []
    report["airtable_regional_data"] = {
        key: airtable_source.get(key) for key in (
            "source", "base_name", "table_name", "snapshot_date", "status",
            "records_read", "valid_count", "pending_validation_count", "rejected_count",
        )
    }
    report["regional_intelligence"]["airtable"] = {
        key: airtable_source.get(key) for key in (
            "source", "base_name", "table_name", "snapshot_date", "status",
            "records_read", "valid_count", "pending_validation_count", "rejected_count",
        )
    }
    report["regional_intelligence"]["airtable"]["pending_observations"] = pending_airtable
    if report["regional_intelligence"].get("observation_count", 0) == 0 and pending_airtable:
        report["regional_intelligence"]["status"] = "pending_validation"
    report["regional_intelligence"]["public_export"] = {key: public_export_result.get(key) for key in ("status", "file_name", "file_sha256", "source_url", "format", "rows_read", "observation_count", "rejected_rows")}
    try:
        report["fred_market_data"] = fetch_fred_market_data(
            os.environ.get(args.fred_api_key_env), start_date=market_start_date,
            end_date=market_end_date,
        )
    except ValueError as exc:
        parser.error(str(exc))
    report['market_analytics'] = build_market_analytics(report.get('market_data', {}), report.get('fred_market_data', {}), report.get('public_asset_data', {}), report.get('commodity_data', {}))
    store = SQLiteTrendStore(args.database) if args.database else None
    if store:
        store.record_signals(report["signals"])
        history = {item["signal_id"]: item for item in store.list_trends()}
        report["history"] = {
            "database": args.database,
            "tracked_trends": len(history),
            "observations_recorded": len(report["signals"]),
            "method": "earliest-versus-latest supplied score",
            "notice": "Historical score movement is descriptive, not a forecast.",
        }
    for item in report["signals"]:
        key = signal_id(item)
        observations = store.get_observations(key) if store else []
        item["advanced_intelligence"] = assess_advanced_trend(
            observations, current_score=item.get("score", 0)
        )
        if store:
            item["history"] = store.get_growth(key)
    for item in report["daily_brief"]["top_signals"]:
        key = signal_id(item)
        match = next((entry for entry in report["signals"] if signal_id(entry) == key), None)
        if match:
            item["advanced_intelligence"] = match["advanced_intelligence"]
            if store:
                item["history"] = match.get("history")

    if args.content_team or args.content_topic:
        orchestrator = ContentTeamOrchestrator()
        target_topic = args.content_topic
        if not target_topic and report["daily_brief"]["top_signals"]:
            target_topic = report["daily_brief"]["top_signals"][0]["title"]
        target_topic = target_topic or "Isu Kebijakan Strategis dan Stabilitas Ekonomi"
        pkg = orchestrator.run_on_topic(target_topic, channel=args.content_channel)
        report["content_team_package"] = pkg.to_dict()
        if args.content_output_md:
            md_path = Path(args.content_output_md)
            md_path.parent.mkdir(parents=True, exist_ok=True)
            md_path.write_text(orchestrator.render_markdown_package(pkg), encoding="utf-8")
        if args.content_output_article_md and pkg.blogger_draft:
            art_path = Path(args.content_output_article_md)
            art_path.parent.mkdir(parents=True, exist_ok=True)
            art_path.write_text(orchestrator.render_blogger_post_markdown(pkg), encoding="utf-8")

    save_json_atomic(args.output, report)
    if args.dashboard:
        dashboard_path = Path(args.dashboard)
        dashboard_path.parent.mkdir(parents=True, exist_ok=True)
        dashboard_path.write_text(build_dashboard_html(report), encoding="utf-8")

    print(json.dumps({
        "output": args.output,
        "dashboard": args.dashboard,
        "signals_received": report["registry_size"],
        "signals_in_brief": report["daily_brief"]["signals_included"],
        "signals_needing_review": report["evidence_review_required"],
        "feeds_succeeded": report.get("collection", {}).get("feeds_succeeded", 0),
        "history_tracked": report.get("history", {}).get("tracked_trends", 0),
        "research_records_reviewed": report.get("research", {}).get("records_reviewed", 0),
        "analyst_report_findings": len(report.get("analyst_report", {}).get("key_findings", [])),
        "analyst_report_actions": len(report.get("analyst_report", {}).get("recommended_human_actions", [])),
        "command_center_build": report.get("command_center", {}).get("build"),
        "command_center_posture": report.get("command_center", {}).get("strategic_posture", {}).get("status"),
        "command_center_operational_state": report.get("command_center", {}).get("operational_state"),
        "country_explorer_build": report.get("country_explorer", {}).get("build"),
        "countries_mapped": report.get("country_explorer", {}).get("countries_mapped", 0),
        "countries_unmapped": report.get("country_explorer", {}).get("countries_unmapped", 0),
        "economic_intelligence_build": report.get("economic_intelligence", {}).get("build"),
        "economic_signals_classified": report.get("economic_intelligence", {}).get("signals_assessed", 0),
        "economic_sectors_represented": report.get("economic_intelligence", {}).get("sector_count", 0),
        "economic_data_build": report.get("economic_data", {}).get("build"),
        "economic_data_status": report.get("economic_data", {}).get("status"),
        "economic_data_observations": report.get("economic_data", {}).get("observation_count", 0),
        "economic_data_requests_succeeded": report.get("economic_data", {}).get("requests_succeeded", 0),
        "economic_data_requests_failed": report.get("economic_data", {}).get("requests_failed", 0),
        "market_data_build": report.get("market_data", {}).get("build"),
        "market_data_status": report.get("market_data", {}).get("status"),
        "market_data_observations": report.get("market_data", {}).get("observation_count", 0),
        "market_data_requests_succeeded": report.get("market_data", {}).get("requests_succeeded", 0),
        "market_data_requests_failed": report.get("market_data", {}).get("requests_failed", 0),
        "fred_market_data_status": report.get("fred_market_data", {}).get("status"),
        "fred_market_data_observations": report.get("fred_market_data", {}).get("observation_count", 0),
        "public_asset_data_build": report.get("public_asset_data", {}).get("build"),
        "public_asset_data_status": report.get("public_asset_data", {}).get("status"),
        "public_asset_data_observations": report.get("public_asset_data", {}).get("observation_count", 0),
        "public_asset_data_requests_succeeded": report.get("public_asset_data", {}).get("requests_succeeded", 0),
        "public_asset_data_requests_failed": report.get("public_asset_data", {}).get("requests_failed", 0),
        "public_asset_data_errors": report.get("public_asset_data", {}).get("errors", [])[:6],
        "market_analytics_build": report.get("market_analytics", {}).get("build"),
        "market_analytics_status": report.get("market_analytics", {}).get("status"),
        "market_analytics_series": report.get("market_analytics", {}).get("series_analyzed", 0),
        "commodity_data_build": report.get("commodity_data", {}).get("build"),
        "commodity_data_status": report.get("commodity_data", {}).get("status"),
        "commodity_data_observations": report.get("commodity_data", {}).get("observation_count", 0),
        "commodity_data_requests_failed": report.get("commodity_data", {}).get("requests_failed", 0),
        "commodity_data_errors": report.get("commodity_data", {}).get("errors", []),
        "indonesia_economic_build": report.get("indonesia_economic_intelligence", {}).get("build"),
        "indonesia_economic_status": report.get("indonesia_economic_intelligence", {}).get("status"),
        "indonesia_indicator_count": report.get("indonesia_economic_intelligence", {}).get("indicator_count", 0),
        "indonesia_commodity_channels": report.get("indonesia_economic_intelligence", {}).get("commodity_channel_count", 0),
        "regional_intelligence_build": report.get("regional_intelligence", {}).get("build"),
        "regional_intelligence_status": report.get("regional_intelligence", {}).get("status"),
        "regional_observations": report.get("regional_intelligence", {}).get("observation_count", 0),
        "regional_provinces": report.get("regional_intelligence", {}).get("regions_with_indicator_data", {}).get("province", 0),
        "regional_regencies_cities": report.get("regional_intelligence", {}).get("regions_with_indicator_data", {}).get("regency_city", 0),
        "bps_region_catalog_status": report.get("regional_intelligence", {}).get("bps_region_catalog", {}).get("status"),
        "bps_region_catalog_count": report.get("regional_intelligence", {}).get("bps_region_catalog", {}).get("region_count", 0),
        "bps_table_status": report.get("bps_regional_tables", {}).get("status"),
        "bps_table_requests": report.get("bps_regional_tables", {}).get("request_count", 0),
        "bps_table_observations": len(report.get("bps_regional_tables", {}).get("observations", [])),
        "bps_table_errors": report.get("bps_regional_tables", {}).get("requests_failed", 0),
        "bps_public_export_status": report.get("bps_public_export", {}).get("status"),
        "bps_public_export_observations": report.get("bps_public_export", {}).get("observation_count", 0),
        "bps_public_export_rejected_rows": report.get("bps_public_export", {}).get("rejected_rows", 0),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
