#!/usr/bin/env python3
"""Authorize SR Ads against Pinterest API v5 using a localhost callback."""

from __future__ import annotations

import argparse
import base64
import json
import os
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


DEFAULT_CONFIG = Path("~/.config/sr-ads/pinterest.json").expanduser()
ORGANIC_CONFIG = DEFAULT_CONFIG.with_name("pinterest-organic.json")
PRIVATE_PILOT_CONFIG = DEFAULT_CONFIG.with_name("pinterest-organic-pilot.json")
DEFAULT_PORT = 8765
SCOPES = ("ads:read", "ads:write", "catalogs:read", "catalogs:write")
ORGANIC_SCOPES = ("boards:read", "boards:write", "pins:read", "pins:write")
PRIVATE_PILOT_SCOPES = ORGANIC_SCOPES + (
    "boards:read_secret", "boards:write_secret", "pins:read_secret", "pins:write_secret"
)
AUTHORIZE_URL = "https://www.pinterest.com/oauth/"
TOKEN_URL = "https://api.pinterest.com/v5/oauth/token"


def load_config(path: Path) -> dict[str, str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"Pinterest config not found: {path}") from exc
    required = ("app_id", "app_secret")
    missing = [key for key in required if not str(data.get(key, "")).strip()]
    if missing:
        raise SystemExit(f"Pinterest config is missing: {', '.join(missing)}")
    return {key: str(value) for key, value in data.items()}


def save_config(path: Path, data: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temporary.chmod(0o600)
    os.replace(temporary, path)
    path.chmod(0o600)


def exchange_code(
    app_id: str, app_secret: str, code: str, redirect_uri: str
) -> dict[str, object]:
    basic = base64.b64encode(f"{app_id}:{app_secret}".encode()).decode()
    body = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri,
            "continuous_refresh": "true",
        }
    ).encode()
    request = urllib.request.Request(
        TOKEN_URL,
        data=body,
        headers={
            "Authorization": f"Basic {basic}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Pinterest token exchange failed ({exc.code}): {detail}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--no-browser", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--organic", action="store_true", help="Store a separate grant for boards and Pins.")
    mode.add_argument("--private-pilot", action="store_true", help="Store a separate grant that can access secret boards and Pins.")
    args = parser.parse_args()

    config_path = args.config.expanduser()
    config = load_config(config_path)
    scopes = SCOPES
    if args.organic or args.private_pilot:
        config = {key: config[key] for key in ("app_id", "app_secret")}
        config_path = PRIVATE_PILOT_CONFIG if args.private_pilot else ORGANIC_CONFIG
        scopes = PRIVATE_PILOT_SCOPES if args.private_pilot else ORGANIC_SCOPES
    redirect_uri = f"http://localhost:{args.port}/pinterest/oauth/callback"
    state = secrets.token_urlsafe(32)
    result: dict[str, str] = {}
    completed = threading.Event()

    class CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            query = urllib.parse.parse_qs(parsed.query)
            if parsed.path != "/pinterest/oauth/callback":
                self.send_error(404)
                return
            if query.get("state", [""])[0] != state:
                self.send_error(400, "OAuth state did not match")
                return
            if query.get("error"):
                result["error"] = query["error"][0]
            elif query.get("code"):
                result["code"] = query["code"][0]
            else:
                result["error"] = "Pinterest did not return an authorization code"
            message = (
                "Pinterest authorization received. You may close this tab and return "
                "to Codex."
            )
            payload = message.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            completed.set()

        def log_message(self, format: str, *values: object) -> None:
            return

    params = urllib.parse.urlencode(
        {
            "client_id": config["app_id"],
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": ",".join(scopes),
            "state": state,
        }
    )
    authorization_url = f"{AUTHORIZE_URL}?{params}"
    server = HTTPServer(("127.0.0.1", args.port), CallbackHandler)
    print(f"Redirect URI: {redirect_uri}", flush=True)
    print(f"Authorization URL: {authorization_url}", flush=True)
    if not args.no_browser:
        webbrowser.open(authorization_url)

    server.timeout = 1
    deadline = time.monotonic() + 900
    while not completed.is_set() and time.monotonic() < deadline:
        server.handle_request()
    server.server_close()
    if not completed.is_set():
        raise SystemExit("Pinterest authorization timed out.")
    if result.get("error"):
        raise SystemExit(f"Pinterest authorization failed: {result['error']}")

    tokens = exchange_code(
        config["app_id"], config["app_secret"], result["code"], redirect_uri
    )
    if args.organic or args.private_pilot:
        granted = set(str(tokens.get("scope", "")).replace(",", " ").split())
        if not set(scopes) <= granted:
            raise SystemExit("Pinterest did not grant the requested scopes.")
        if not tokens.get("access_token") or not tokens.get("refresh_token"):
            raise SystemExit("Pinterest omitted the access token or refresh token.")
    for key in (
        "access_token",
        "refresh_token",
        "token_type",
        "expires_in",
        "refresh_token_expires_in",
        "scope",
    ):
        if key in tokens:
            config[key] = str(tokens[key])
    config["redirect_uri"] = redirect_uri
    save_config(config_path, config)
    print(f"Pinterest OAuth tokens stored securely in {config_path}")
    print(f"Granted scopes: {config.get('scope', '')}")


if __name__ == "__main__":
    main()
