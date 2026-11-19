# Scalamandre Search network and location targeting

Date: 2026-11-05

Status: applied and API-verified

## Requested change

For `Scalamandre Search` (`24338924341`):

- serve on Google Search only;
- disable Google Search Partners;
- disable Display Network expansion;
- keep the select partner-search network disabled;
- change positive US targeting from `PRESENCE_OR_INTEREST` to `PRESENCE`;
- preserve the sole positive United States location criterion (`2840`);
- keep the campaign paused at `$50/day`;
- do not change keywords, ads, assets, bidding, or conversion goals.

## Safety controls

`../scripts/tighten_scalamandre_search_targeting.py` guards the customer,
campaign identity, paused Search status, `$50` budget, and exact United States
location criterion. It runs validation-only before mutation and verifies the
network flags, location behavior, campaign status, budget, and location after
apply.

## Result

The guarded update completed successfully on 2026-11-05:

- Google Ads validation-only passed before mutation.
- Google Search remained enabled.
- Google Search Partners changed from enabled to disabled.
- Display Network expansion changed from enabled to disabled.
- The select partner-search network remained disabled.
- Positive US location behavior changed from `PRESENCE_OR_INTEREST` to
  `PRESENCE`.
- Negative location behavior remained `PRESENCE`.
- The sole positive location criterion remained United States (`2840`).
- Campaign `24338924341` remained paused at `$50/day`.
- Keywords, ads, assets, bidding, and conversion goals were not changed.

A subsequent idempotency check verified the desired state without proposing
another mutation.
