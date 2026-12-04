#!/usr/bin/env python3
"""Export total Pinterest Ads cost by day for a requested inclusive date range."""

from __future__ import annotations

import argparse
import gzip
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path


DEFAULT_CONFIG = Path("~/.config/sr-ads/pinterest.json").expanduser()
API_ROOT = "https://api.pinterest.com/v5"


def iso_date(value: str) -> date:
    return date.fromisoformat(value)


def load_config(path: Path) -> dict[str, str]:
    data = json.loads(path.expanduser().read_text(encoding="utf-8"))
    required = ("access_token", "ad_account_id")
    missing = [key for key in required if not str(data.get(key, "")).strip()]
    if missing:
        raise SystemExit(f"Pinterest config is missing: {', '.join(missing)}")
    return {key: str(value) for key, value in data.items()}


def api_json(
    token: str,
    path: str,
    params: list[tuple[str, str]] | None = None,
    payload: dict[str, object] | None = None,
):
    query = urllib.parse.urlencode(params or [])
    url = f"{API_ROOT}{path}" + (f"?{query}" if query else "")
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        method="POST" if payload is not None else "GET",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Pinterest API request failed ({exc.code}): {detail}") from exc


def report_chunks(start: date, end: date, maximum_days: int = 186):
    cursor = start
    while cursor <= end:
        chunk_end = min(end, cursor + timedelta(days=maximum_days - 1))
        yield cursor, chunk_end
        cursor = chunk_end + timedelta(days=1)


def decode_report(raw: bytes) -> list[dict[str, object]]:
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8-sig")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = [json.loads(line) for line in text.splitlines() if line.strip()]
    if isinstance(data, dict):
        for key in ("data", "rows", "items"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            if all(isinstance(value, list) for value in data.values()):
                data = [row for values in data.values() for row in values]
    if not isinstance(data, list):
        raise SystemExit("Pinterest async report did not contain a JSON row list")
    return data


def async_rows(token: str, ad_account_id: str, start: date, end: date):
    all_rows: list[dict[str, object]] = []
    for chunk_start, chunk_end in report_chunks(start, end):
        created = api_json(
            token,
            f"/ad_accounts/{ad_account_id}/reports",
            payload={
                "start_date": chunk_start.isoformat(),
                "end_date": chunk_end.isoformat(),
                "granularity": "DAY",
                "level": "ADVERTISER",
                "columns": ["SPEND_IN_MICRO_DOLLAR"],
                "report_format": "JSON",
                "reporting_timezone": "AD_ACCOUNT_TIME_ZONE",
            },
        )
        report_token = str(created.get("token") or "")
        if not report_token:
            raise SystemExit(f"Pinterest report request returned no token: {created}")
        deadline = time.monotonic() + 300
        while True:
            status = api_json(
                token,
                f"/ad_accounts/{ad_account_id}/reports",
                params=[("token", report_token)],
            )
            state = str(status.get("report_status") or "")
            if state == "FINISHED":
                url = str(status.get("url") or "")
                if not url:
                    raise SystemExit("Pinterest report finished without a download URL")
                with urllib.request.urlopen(url, timeout=60) as response:
                    all_rows.extend(decode_report(response.read()))
                break
            if state in {"FAILED", "CANCELLED", "EXPIRED", "DOES_NOT_EXIST"}:
                raise SystemExit(f"Pinterest async report ended with status {state}")
            if time.monotonic() >= deadline:
                raise SystemExit("Pinterest async report did not finish within five minutes")
            time.sleep(2)
    return all_rows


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
    sync_boundary = datetime.now(UTC).date() - timedelta(days=89)
    if args.start_date >= sync_boundary and (args.end_date - args.start_date).days < 90:
        data = api_json(
            config["access_token"],
            f"/ad_accounts/{config['ad_account_id']}/analytics",
            [
                ("start_date", args.start_date.isoformat()),
                ("end_date", args.end_date.isoformat()),
                ("columns", "SPEND_IN_MICRO_DOLLAR"),
                ("granularity", "DAY"),
                ("reporting_timezone", "AD_ACCOUNT_TIME_ZONE"),
            ],
        )
    else:
        data = async_rows(
            config["access_token"], config["ad_account_id"], args.start_date, args.end_date
        )
    if not isinstance(data, list):
        raise SystemExit("Pinterest analytics response was not a daily row list")
    daily: dict[str, Decimal] = {}
    for row in data:
        metrics = row.get("metrics") if isinstance(row.get("metrics"), dict) else row
        day = str(row.get("DATE") or metrics.get("DATE") or "")
        if not day:
            raise SystemExit(f"Pinterest report row has no DATE field: {sorted(row)}")
        daily[day] = daily.get(day, Decimal("0")) + Decimal(
            str(metrics.get("SPEND_IN_MICRO_DOLLAR", 0))
        )
    rows = [
        {
            "date": day,
            "cost": float(micros / Decimal(1_000_000)),
        }
        for day, micros in sorted(daily.items())
    ]
    payload = {
        "schema_version": 1,
        "channel": "Pinterest Ads",
        "currency": "USD",
        "timezone": "America/Los_Angeles",
        "start_date": args.start_date.isoformat(),
        "end_date": args.end_date.isoformat(),
        "retrieved_at": datetime.now(UTC).isoformat(),
        "rows": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(rows)} Pinterest Ads daily cost row(s) to {args.output}")


if __name__ == "__main__":
    main()
