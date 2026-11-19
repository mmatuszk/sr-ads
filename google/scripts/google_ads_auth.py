"""Explicit Ads-only OAuth; never fall back to shared Google Cloud ADC."""

from __future__ import annotations

import json
import os
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient

ADS_SCOPE = "https://www.googleapis.com/auth/adwords"
DEFAULT_CREDENTIALS = Path("~/.config/sr-ads/google_ads_oauth.json").expanduser()


def load_ads_client(config, **kwargs):
    path = Path(os.environ.get("SR_GOOGLE_ADS_OAUTH_FILE", str(DEFAULT_CREDENTIALS))).expanduser()
    if not path.is_file():
        raise RuntimeError(
            "Dedicated Google Ads authorization is missing. Run "
            "google/scripts/authorize_google_ads.py; shared ADC is not used."
        )
    if os.name != "nt" and path.stat().st_mode & 0o077:
        raise RuntimeError("Google Ads OAuth file must have permissions 600")
    data = json.loads(path.read_text(encoding="utf-8"))
    if set(data.get("scopes", [])) != {ADS_SCOPE}:
        raise RuntimeError("Dedicated credentials must contain only the adwords scope")
    required = ("client_id", "client_secret", "refresh_token")
    if any(not data.get(key) for key in required):
        raise RuntimeError("Dedicated Google Ads OAuth credentials are incomplete")
    settings = dict(config)
    settings.pop("use_application_default_credentials", None)
    settings.update({key: data[key] for key in required})
    return GoogleAdsClient.load_from_dict(settings, **kwargs)
