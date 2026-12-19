# Meta Ads MCP: silkads — 2026-12-19

Use **`silkads`** for Silk Resource advertising in Codex. It connects directly
from the Mac to Meta's hosted server at `https://mcp.facebook.com/ads`.
The previous `meta-ads` connection used personal OAuth. Meta rejected the
localhost callback for the live app, and the old connection still reported
OAuth during testing. A distinct server name keeps the new credential
independent of that login. No Pine callback or tunnel is required.

## Identity and access

Created a dedicated **Employee** system user in the `silkresource` business
portfolio (`573991160886888`). [Meta's Ads MCP setup guide](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started)
requires the Employee role for system tokens, not Admin. Leave
`silkpublisher` and the Conversions API System User separate and unchanged.

| Resource | Verified assignment |
| --- | --- |
| [System users](https://business.facebook.com/settings/system-users?business_id=573991160886888) | `silkads` · Business Settings ID `61597774441266` |
| [SR Ads Automation](https://developers.facebook.com/apps/1182597478011398/dashboard/) · `1182597478011398` | Test app only |
| Ad account `2423177708427938` | Manage campaigns (ads), including View performance and Manage Creative Hub mockups |

These were the only two assigned assets. No full ad account control,
finance, Page, Instagram, pixel or catalog access was assigned to this user.
The token requested `ads_mcp_management` and `ads_management`. Meta returned
both plus the default `public_profile`. No separate `ads_read` grant was needed.

## Local credential and operating rules

- In `~/.codex/config.toml`, `[mcp_servers.silkads]` uses `http_headers_helper`
  with the absolute path to `~/.config/sr-ads/meta-ads-headers` (mode `0700`).
  The helper reads `~/.config/sr-ads/meta-ads.json` (mode `0600`) in a private
  directory. The token has no scheduled expiration but can be revoked.
  Keep both files outside Git. Never paste the token into chat, logs, shell
  arguments or the Codex configuration.
- If Meta presents an identity, email or security check, **stop and let the
  operator complete it**. Do not retrieve codes or retry automatically.
- For an authorized replacement, select `silkads` and SR Ads Automation in
  Business Settings. Verify the identity, scopes and account below before
  switching credentials. Never substitute the organic publishing token.

## What Codex can do

The local allowlist exposed 50 tools. Only four were write tools, each
configured with `approval_mode = "prompt"`: `ads_create_campaign`,
`ads_create_ad_set`, `ads_create_ad` and `ads_creative_upload_media`.
Require explicit operator approval before any write. No write was used as
a permission test.

Keep `ads_activate_entity`, `ads_boost_ig_post` and `ads_update_entity`
disabled. The general update tool can discard drafts or delete certain
entities even in draft mode. That also rules out ordinary budget edits
through this connection. No dedicated deletion tools are allowlisted.
These restrictions apply to the Codex connection, not to every possible
use of the underlying Meta token.

## Read-only verification

1. Graph API checks of `/app`, `/me`, `/me/permissions` and `/me/adaccounts`
   confirmed the app, `silkads`, the grants above and exactly one ad account.
   The app-scoped user ID can differ from the Business Settings ID.
2. MCP `ads_get_ad_accounts` returned only `2423177708427938`, active,
   queryable and MCP-enabled. A fresh Codex session loaded all 50 allowed
   tools with no extras. Tool discovery alone does not prove access to
   individual assets or that a write will succeed.
3. `ads_get_ad_entities` with `object_state=draft` returned no drafts for
   this system user. [Ads Manager](https://adsmanager.facebook.com/adsmanager/manage/campaigns?act=2423177708427938&business_id=573991160886888)
   showed **Silk Resource | Advantage+ Catalog Sales | US** (`52713893965778`)
   **In draft** at **$50/day**. No campaign was edited or launched.

An empty MCP result is not evidence that a draft is missing. Check Ads
Manager before creating anything to avoid duplicating a user's draft.
