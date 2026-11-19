#!/usr/bin/env python3
"""Export total Google Ads cost by day for a requested inclusive date range."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()


def iso_date(value: str) -> date:
    return date.fromisoformat(value)


def load_config(path: Path) -> dict[str, str]:
    data = json.loads(path.expanduser().read_text(encoding="utf-8"))
    required = ("developer_token", "login_customer_id", "customer_id")
    missing = [key for key in required if not str(data.get(key, "")).strip()]
    if missing:
        raise SystemExit(f"Google Ads config is missing: {', '.join(missing)}")
    return {
        "developer_token": str(data["developer_token"]).strip(),
        "login_customer_id": str(data["login_customer_id"]).replace("-", "").strip(),
        "customer_id": str(data["customer_id"]).replace("-", "").strip(),
    }


def make_client(config: dict[str, str]) -> GoogleAdsClient:
    return load_ads_client(
        {
            "developer_token": config["developer_token"],
            "login_customer_id": config["login_customer_id"],
            "use_application_default_credentials": True,
            "use_proto_plus": True,
        }
    )


def export_daily_cost(
    client: GoogleAdsClient, customer_id: str, start: date, end: date
) -> tuple[str, list[dict[str, object]]]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT segments.date, customer.currency_code, metrics.cost_micros
            FROM campaign
            WHERE segments.date BETWEEN '{start.isoformat()}' AND '{end.isoformat()}'
            ORDER BY segments.date
        """,
    )
    daily_micros: dict[str, int] = defaultdict(int)
    currencies: set[str] = set()
    for row in rows:
        daily_micros[str(row.segments.date)] += int(row.metrics.cost_micros)
        currencies.add(str(row.customer.currency_code))
    if len(currencies) > 1:
        raise RuntimeError(f"Google Ads returned multiple currencies: {sorted(currencies)}")
    currency = next(iter(currencies), "USD")
    return currency, [
        {
            "date": day,
            "cost": float(Decimal(micros) / Decimal(1_000_000)),
        }
        for day, micros in sorted(daily_micros.items())
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--start-date", type=iso_date, required=True)
    parser.add_argument("--end-date", type=iso_date, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.end_date < args.start_date:
        raise SystemExit("--end-date must be on or after --start-date")

    config = load_config(args.config)
    client = make_client(config)
    try:
        currency, rows = export_daily_cost(
            client, config["customer_id"], args.start_date, args.end_date
        )
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc

    payload = {
        "schema_version": 1,
        "channel": "Google Ads",
        "currency": currency,
        "timezone": "America/Los_Angeles",
        "start_date": args.start_date.isoformat(),
        "end_date": args.end_date.isoformat(),
        "retrieved_at": datetime.now(UTC).isoformat(),
        "rows": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(rows)} Google Ads daily cost row(s) to {args.output}")


if __name__ == "__main__":
    main()
