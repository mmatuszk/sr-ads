# Scalamandre Search desktop trial

Date: 2026-11-17

User approved Mika's November 16 proposal as a bounded trial, including
reactivation. Source: Gmail message `1a1e7303a397df2b`.

## Applied and API-verified

- Customer `5626118344`; campaign `Scalamandre Search` (`24338924341`).
- Daily budget reduced from $50 to $30, retaining the existing unshared budget.
- Campaign-level MOBILE and TABLET bid modifiers set to 0 (-100% exclusions).
- Desktop retained; Maximize Conversions bidding unchanged.
- Positive keyword `scalamandre fabric samples` paused.
- Campaign-level negative broad keywords: `sample`, `samples`, `swatch`,
  `swatches`, `schumacher`, `casamance`.
- Campaign-level negative phrase keyword: `jf fabrics`.
- Campaign reactivated: PAUSED -> ENABLED.

Plural negatives are explicit because negative keywords do not automatically
cover all close variants. Samples remain available on the storefront; this
changes paid search acquisition, not Shopify products or samples workflows.

## Controls

`../scripts/trial_scalamandre_desktop.py` defaults to validation-only. It checks
the exact account/campaign, paused status, bidding, nonshared budget and its
campaign usage, Google Search-only networks, US location and purchase goals,
ad group/ad readiness, device criteria, and the sample keyword. Configuration
is applied atomically without partial failures while paused, then read back.
Only after those checks does a separately validated status mutation enable the
campaign. Final status and $30 budget were API-verified.

No other campaign was changed. Existing ads, assets, remaining positive
keywords, bidding and targeting were retained. Authentication used the new
dedicated Ads-only OAuth path.

## Interpretation and operating limits

This trial does not establish Search-to-Max-2 causal attribution. Evaluate
traffic/device quality, combined Search/Max-2 results, and total Shopify orders,
regular-product revenue and sample activity. Forty-eight hours can assess
delivery but is too short to judge the full purchase cycle. No automatic stop
or monitoring job was created, and no duration was agreed.

$30 is an average daily budget, not a $30 hard daily cap; normal Google
overdelivery can reach $60 on a day. No promise of immediate conversions.
