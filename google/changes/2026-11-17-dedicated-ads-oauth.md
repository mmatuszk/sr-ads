# Dedicated Google Ads OAuth

Date: 2026-11-17

## Result

- Created an independent offline grant with only the `adwords` scope.
- Stored credentials outside Git at `~/.config/sr-ads/google_ads_oauth.json`
  with mode 600. No credentials are included in this record.
- Shared ADC was not modified by the authorization helper.
- Explicit refresh and read-only account access succeeded before saving.
- The normal verifier succeeded through the dedicated credential loader.
- Google Auth Platform > Audience was visually verified as **Internal** for
  `sr-gem-knowledge-publisher`; the external/Testing seven-day limit does not
  apply. No audience or organization session-policy settings were changed.
- Four mocked credential-routing tests passed; all Google scripts compiled.

## Implementation

`google_ads_auth.py` loads explicit user OAuth refresh credentials rather than
Cloud ADC. Google scripts with direct client factories now use that loader,
including the SR Analytics daily ad-cost exporter. It fails closed when the
dedicated file is missing, overly broad, incomplete, or not private. The existing
desktop client, developer token, manager account and operating account are
unchanged.

`authorize_google_ads.py` uses a loopback callback, PKCE and Ads-only offline
consent. It verifies refresh and account access before atomically saving.

No campaigns were changed. No Pine code or credentials were deployed. Changes
remain local and uncommitted. Future user revocation or other Google security
policies can still require consent; this is not a permanent-token guarantee.
