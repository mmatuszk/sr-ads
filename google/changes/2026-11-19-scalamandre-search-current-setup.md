# Scalamandre Search — consolidated setup and verification

Read-only Google Ads API audit: 2026-11-19 (Pacific).

## Identity and delivery

| Setting | Verified value |
| --- | --- |
| Customer | 5626118344 |
| Campaign | Scalamandre Search, 24338924341 |
| Ad group | Ad group 1, 202466435242, enabled |
| Campaign status | Enabled; bidding strategy learning |
| Average daily budget | USD 30, unshared; not a hard daily cap |
| Bidding | Maximize Conversion Value; no target ROAS |
| Devices | Desktop retained; mobile/tablet excluded with -100% modifiers |
| Networks | Google Search only; partners and Display disabled |
| Geography | United States, presence-only |
| Language | English |
| Biddable goal | Website Purchase only |

Other goal categories, including page views, carts and checkout starts, are not
biddable. This is a goal-configuration check, not an audit of purchase event
values or tracking implementation. Sample purchases remain legitimate sales;
this trial filters sample-seeking acquisition, not the storefront sample flow.

## Keywords

23 enabled positive broad-match keywords; `scalamandre fabric samples` paused.
Campaign-level negative broad keywords: `sample`, `samples`, `swatch`,
`swatches`, `schumacher`, `casamance`. Negative phrase: `jf fabrics`.

## Creative

One enabled RSA: `832192637210`, with 15 headlines and four descriptions.
At audit its policy state was `UNKNOWN / REVIEW_IN_PROGRESS`; enabled does
not establish approval or serving. Superseded RSA `830597632266` was paused.

- Replacement headline: **Shop Fabric for Your Project**.
- Replacement description: **Shop Scalamandré fabric for drapery and upholstery,
  with fair prices and expert guidance.**
- Main landing URL: `https://silkresource.com/collections/scalamandre`.
- Five callouts: Hard-to-Find Fabrics; Fair Prices; Free Shipping Over $499;
  20+ Years of Expertise; Personal Fabric Guidance.
- Fabric Samples Available callout removed from this campaign only.
- Four campaign sitelinks: All Scalamandre; Scalamandre Fabric;
  Scalamandre Wallcovering; Scalamandre Pillows.
- Upholstery and drapery calculator associations removed from this campaign
  only; reusable assets preserved.
- Two snippets: Types (Fabrics, Wallcoverings, Pillows) and Styles
  (Damask, Floral, Toile, Chinoiserie).
- Eight product images, one business name, one business logo enabled.

Full canonical text: `../../creative-assets/copy/scalamandre-search.md`.
Sitelinks: `../../creative-assets/sitelinks/scalamandre-search.md`.
Image mapping: `../../creative-assets/images/scalamandre-search.md`.

## Scope and chronology

- November 5: initial creative/targeting rollout and launch at $50/day.
- November 12: paused by owner request.
- November 17: reactivated at $30/day, desktop-only, sample/competitor filtering.
- November 19: switched to value bidding, removed calculator sitelinks,
  replaced sample ad copy and removed sample callout.

Individual dated change records in this directory contain operation details.
Max-2 and account-level sitelinks were explicitly preserved during the recent
changes. Account-level informational sitelinks can still appear; this is not a
guarantee that all campaign traffic lands on product pages.

## Authentication and implementation

Ads-only user OAuth now lives separately from shared Cloud ADC, outside Git at
`~/.config/sr-ads/google_ads_oauth.json`, mode 600. App audience was verified
Internal on November 17. Refresh, manager-routed and direct account access
passed. No token is guaranteed permanent. See `../README.md` for authorization.

Historical mutation scripts have exact pre-change guards ($50, paused,
Maximize Conversions or prior ad IDs). They are retained as audit/rollback
references, not general reconciliation tools; do not relax guards or blindly
rerun them against the current trial. `trial_scalamandre_desktop.py` and
`replace_scalamandre_sample_copy.py` likewise target their recorded prior state.

## Evaluation

Owner approved this as a trial of Mika's recommendations. No stop date,
automatic pause, or monitoring job was agreed or created. Review delivery and
search-term quality separately from delayed purchases. Evaluate total Shopify
sales and combined campaign results; temporal overlap is not proof that Search
caused subsequent Max-2 purchases. No changes were made during this audit.
