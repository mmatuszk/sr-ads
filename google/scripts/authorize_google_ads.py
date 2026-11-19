#!/usr/bin/env python3
"""Create and verify an independent Ads-only OAuth grant without modifying ADC."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

from google_ads_auth import ADS_SCOPE, DEFAULT_CREDENTIALS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client-file", type=Path, default=Path("~/.config/sr-automation/google_client_secret.json").expanduser())
    parser.add_argument("--port", type=int, default=8086)
    args = parser.parse_args()
    flow = InstalledAppFlow.from_client_secrets_file(
        str(args.client_file.expanduser()), scopes=[ADS_SCOPE], autogenerate_code_verifier=True
    )
    credentials = flow.run_local_server(
        host="localhost", bind_addr="127.0.0.1", port=args.port,
        open_browser=False, timeout_seconds=600,
        authorization_prompt_message="Open this URL in the marcin@silkresource.com Chrome profile:\n{url}",
        success_message="Google Ads authorization received. You may close this tab.",
        prompt="consent", access_type="offline", include_granted_scopes="false",
        login_hint="marcin@silkresource.com",
    )
    if not credentials.refresh_token:
        raise RuntimeError("Google did not return an offline refresh token; existing file unchanged")
    scopes = set(credentials.granted_scopes or credentials.scopes or [])
    if scopes != {ADS_SCOPE}:
        raise RuntimeError("Google returned unexpected scopes; existing file unchanged")
    credentials.refresh(Request())
    # Verify the expected Ads account before activating the new credential file.
    from google.ads.googleads.client import GoogleAdsClient
    from verify_google_ads_access import DEFAULT_CONFIG, load_config
    config = load_config(DEFAULT_CONFIG)
    client = GoogleAdsClient.load_from_dict({
        "developer_token": config["developer_token"],
        "login_customer_id": config["login_customer_id"],
        "use_proto_plus": True,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "refresh_token": credentials.refresh_token,
    })
    rows = list(client.get_service("GoogleAdsService").search(
        customer_id=config["customer_id"],
        query="SELECT customer.id FROM customer LIMIT 1",
    ))
    if len(rows) != 1 or str(rows[0].customer.id) != config["customer_id"]:
        raise RuntimeError("Ads account verification failed; existing file unchanged")
    path = DEFAULT_CREDENTIALS
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".ads-oauth-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"client_id": credentials.client_id,
                       "client_secret": credentials.client_secret,
                       "refresh_token": credentials.refresh_token,
                       "scopes": [ADS_SCOPE]}, stream)
            stream.write("\n")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print("Dedicated Ads-only credentials saved (600); refresh and account access verified.")
    print("Shared Google Cloud ADC was not modified.")


if __name__ == "__main__":
    main()
