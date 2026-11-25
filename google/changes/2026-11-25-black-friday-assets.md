# Black Friday 2026 campaign assets

## Current dates — correction verified November 25

The operator corrected Shopify scheduled-8 to end **December 1, 2026 at
01:00 Pacific** (start unchanged, November 26 at 23:55). The existing promotion
and sitelink assets were updated in place to serve **November 27–30 inclusive**.
The promotion redemption end was shortened to November 30 too. This supersedes
the original December 7 dates below. Date-only serving deliberately excludes
the final hour of the Shopify sale.

API validate-only passed; the live atomic update and subsequent read-back
confirmed both asset end dates and promotion redemption end. Budgets remained
unchanged (Max-2 USD 215/day, Scalamandre Search USD 30/day). No campaign
associations were replaced. Evidence: `google/data/black-friday-2026/date-correction.json`;
guarded script: `google/scripts/correct_black_friday_2026_dates.py`.

## Original deployment record

User authorized adding a Black Friday promotion and sitelink to relevant active
Google campaigns, with budgets unchanged. Account 5626118344, Pacific timezone.

Scope: Performance Max-2 (20647427212) and Scalamandre Search (24338924341),
the two enabled campaigns at preflight. No account-level or paused-campaign
associations are changed. Existing assets are retained.

New shared campaign-linked assets:

- Promotion: Black Friday occasion, 10% off Selected items, English, no code.
- Sitelink: Black Friday Sale; "10% off selected items";
  "Sale prices shown. No code needed."
- Destination: https://silkresource.com/collections/sale
- Serving and promotion redemption dates: November 27–December 7, 2026,
  inclusive in account timezone. This is a conservative subset of Shopify's
  November 26 23:55–December 8 01:00 Pacific sale, avoiding advertising before
  launch or after expiry with date-only asset boundaries.

The Shopify sale changes item prices, not checkout discounts. These are Google
Ads assets, not Merchant Center Promotions. The Sale collection includes all
items currently marked on sale, not exclusively the Black Friday cohort.
The promotion specifies selected items, not sitewide or an extra discount.

Preflight: dedicated Ads OAuth succeeded. API validate-only passed for two
asset creations plus four campaign associations. Script defaults to validation
and requires --apply --confirm-customer-id 5626118344 to write. It contains no
budget or campaign-setting mutation operations. Before/after evidence is saved
under google/data/black-friday-2026 (no credentials).

Baseline daily budgets: Max-2 USD 215; Scalamandre Search USD 30.
Applied successfully through one atomic Google Ads mutate request. Promotion
asset 442898669471 and sitelink asset 443073669570 were each attached to both
campaigns. Read-back confirmed all four associations ENABLED, both destination
URLs, 10% value, Black Friday occasion, description copy, and serving dates.
Google reports PENDING / ASSET_UNDER_REVIEW for all four associations; creation
and linkage are verified, not approval or actual serving.

Before/after campaign and budget snapshots were identical: Max-2 remains
USD 215/day and Scalamandre Search remains USD 30/day, both enabled. No bidding,
targeting, existing assets, Shopify data, Merchant Center data, or budgets were
changed. Date-only assets omit the first five minutes and final one hour of
the configured Shopify sale deliberately. Actual sale prices must be live
before the assets serve; no assumption is made that all 1,410 tagged products
pass the sale engine's stock, sample and existing-sale safeguards.
