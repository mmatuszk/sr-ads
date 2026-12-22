"""Read Silk Resource public-board analytics. Keep only a complete, dated cache."""

import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

OWNER = "SilkResourceFabrics"
PT = ZoneInfo("America/Los_Angeles")
CONFIG = Path.home() / ".config/sr-ads/pinterest-organic.json"
METRICS = ("IMPRESSION", "PIN_CLICK", "SAVE", "OUTBOUND_CLICK")


class Incomplete(Exception):
    pass


def organic_config(renew):
    """Use the current grant. Only the daily tracker allows routine token rotation."""
    if CONFIG.stat().st_mode & 0o077:
        raise Incomplete("Check organic credential permissions.")
    config = json.loads(CONFIG.read_bytes())
    expiry = CONFIG.stat().st_mtime + int(config["expires_in"])
    if renew and expiry <= time.time() + 2 * 86400:
        # Use the existing SR OAuth refresh flow, never authorization or new scopes.
        helper = Path(__file__).with_name("refresh_pinterest_api_token.py")
        result = subprocess.run(
            [sys.executable, str(helper), "--config", str(CONFIG)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=45,
            check=False,
        )
        if result.returncode:
            raise Incomplete("Check Pinterest organic token renewal.")
        updated = json.loads(CONFIG.read_bytes())
        if set(updated["scope"].replace(",", " ").split()) != set(
            config["scope"].replace(",", " ").split()
        ):
            raise Incomplete("Check Pinterest organic token scopes.")
        config = updated
    return config


def reader(renew=False):
    config = organic_config(renew)
    session = requests.Session()
    session.headers["Authorization"] = "Bearer " + config["access_token"]
    resume = 0

    def get(path, **params):
        nonlocal resume
        for attempt in range(4):
            time.sleep(max(0, resume - time.monotonic()))
            try:
                r = session.get(
                    "https://api.pinterest.com/v5/" + path,
                    params=params,
                    timeout=25,
                    allow_redirects=False,
                )
            except requests.RequestException:
                time.sleep(2**attempt)
                continue
            if (
                r.status_code == 429
                or int(r.headers.get("X-RateLimit-Remaining", 2)) <= 1
            ):
                reset = int(r.headers.get("X-RateLimit-Reset", 60))
                resume = time.monotonic() + max(1, min(120, reset)) + 2
            if r.status_code == 200:
                return r.json()
            if r.status_code in (401, 403):
                raise Incomplete(
                    "Check Pinterest organic token and board/Pin read access."
                )
            if r.status_code != 429 and r.status_code < 500:
                raise Incomplete(f"Pinterest returned HTTP {r.status_code} for {path}.")
            time.sleep(2**attempt)
        raise Incomplete(f"Pinterest temporarily unavailable for {path}.")

    return get


def pages(get, path):
    params = {"page_size": 100}
    seen = set()
    while True:
        page = get(path, **params)
        yield from page["items"]
        cursor = page.get("bookmark")
        if not cursor:
            return
        if cursor in seen:
            raise Incomplete("Repeated Pinterest cursor.")
        seen.add(cursor)
        params["bookmark"] = cursor


def inventory(get):
    boards = {
        b["id"]: b
        for b in pages(get, "boards")
        if b["privacy"] == "PUBLIC"
        and not b["is_ads_only"]
        and b["owner"]["username"].casefold() == OWNER.casefold()
    }
    owned = {}
    saved = 0
    for bid, b in boards.items():
        if not bid.isdecimal():
            raise Incomplete("Invalid board ID.")
        pins = {p["id"]: p for p in pages(get, f"boards/{bid}/pins")}
        if len(pins) != b["pin_count"]:
            raise Incomplete(f"Public board {bid} inventory incomplete.")
        for pid, p in pins.items():
            if (
                not pid.isdecimal()
                or p["board_id"] != bid
                or p["board_owner"]["username"].casefold() != OWNER.casefold()
            ):
                raise Incomplete("Unexpected Pin ownership.")
            if not p["is_owner"]:
                saved += 1
                continue
            owned[pid] = {
                "id": pid,
                "parent": p.get("parent_pin_id"),
                "board": b["name"],
                "title": p.get("title")
                or (p.get("description") or "")[:90]
                or "Untitled",
                "type": p["creative_type"],
                "created": p["created_at"][:10],
                "destination": p.get("link") or "",
            }
    if not owned:
        raise Incomplete("No owned Pins found. Check organic account access.")
    originals = [p for p in owned.values() if p["parent"] not in owned]
    return {
        "boards": len(boards),
        "other_accounts": saved,
        "copies": len(owned) - len(originals),
    }, originals


def collect(get, target):
    counts, pins = inventory(get)
    days = [(target - timedelta(days=i)).isoformat() for i in reversed(range(65))]
    unavailable = set()
    for pin in pins:
        result = get(
            f"pins/{pin['id']}/analytics",
            start_date=days[0],
            end_date=days[-1],
            split_field="NO_SPLIT",
            metric_types=",".join(METRICS),
        )["all"]
        daily = {}
        for row in result["daily_metrics"]:
            day = row["date"]
            if day in daily:
                raise Incomplete("Duplicate Pin date.")
            if row["data_status"] == "BEFORE_PIN_CREATED":
                daily[day] = [0] * len(METRICS)
            elif row["data_status"] == "READY":
                values = [row["metrics"][m] for m in METRICS]
                if any(
                    not isinstance(x, (int, float)) or x < 0 or int(x) != x
                    for x in values
                ):
                    raise Incomplete("Invalid Pin metrics.")
                daily[day] = list(map(int, values))
        unavailable.update(set(days) - daily.keys())
        pin["daily"] = daily
    for end in range(len(days), 59, -1):
        window = days[end - 60 : end]
        if unavailable.isdisjoint(window):
            break
    else:
        raise Incomplete("No common 60-day window of complete organic Pin data.")
    for p in pins:
        p["daily"] = [p["daily"][day] for day in window]
    return {
        "account": OWNER,
        "target": target.isoformat(),
        "dates": window,
        "metrics": METRICS,
        "counts": counts,
        "pins": pins,
        "checked": datetime.now(PT).isoformat(),
    }


def refresh(path, renew=False):
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        target = datetime.now(PT).date() - timedelta(days=2)
        if path.exists():
            try:
                old = json.loads(path.read_bytes())
                if old["dates"][-1] == target.isoformat() and old["account"] == OWNER:
                    return
            except (KeyError, IndexError, ValueError, TypeError):
                pass
        data = collect(reader(renew), target)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False))
        tmp.replace(path)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument(
        "--renew",
        action="store_true",
        help="Allow same-grant OAuth renewal near expiry",
    )
    args = parser.parse_args()
    try:
        refresh(args.cache, args.renew)
    except Incomplete as exc:
        raise SystemExit(str(exc))
