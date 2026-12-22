#!/usr/bin/env python3
"""Refresh the stored Pinterest OAuth token without printing credentials."""

from __future__ import annotations

import argparse
import base64
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from authorize_pinterest_api import DEFAULT_CONFIG, TOKEN_URL, load_config, save_config


TOKEN_FIELDS = (
    "access_token",
    "refresh_token",
    "response_type",
    "token_type",
    "expires_in",
    "refresh_token_expires_in",
    "refresh_token_expires_at",
    "scope",
)


def refresh_tokens(config: dict[str, str]) -> dict[str, object]:
    refresh_token = str(config.get("refresh_token", "")).strip()
    if not refresh_token:
        raise SystemExit("Pinterest config does not contain a refresh_token")

    basic = base64.b64encode(
        f"{config['app_id']}:{config['app_secret']}".encode()
    ).decode()
    body = urllib.parse.urlencode(
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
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
        raise SystemExit(f"Pinterest token refresh failed ({exc.code}): {detail}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()

    config_path = args.config.expanduser()
    config = load_config(config_path)
    tokens = refresh_tokens(config)
    if not str(tokens.get("access_token", "")).strip():
        raise SystemExit("Pinterest token refresh response omitted access_token")
    if not str(tokens.get("refresh_token", "")).strip():
        raise SystemExit("Pinterest token refresh response omitted refresh_token")

    for key in TOKEN_FIELDS:
        if key in tokens:
            config[key] = str(tokens[key])
    save_config(config_path, config)
    print(f"Pinterest OAuth tokens refreshed securely in {config_path}")
    print(f"Granted scopes: {config.get('scope', '')}")
    print(f"Access-token lifetime: {config.get('expires_in', 'unknown')} seconds")
    print(
        "Refresh-token lifetime: "
        f"{config.get('refresh_token_expires_in', 'unknown')} seconds"
    )


if __name__ == "__main__":
    main()
