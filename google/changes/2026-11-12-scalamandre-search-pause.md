# Scalamandre Search pause

Date: 2026-11-12

Status: paused and API-verified

## Change

- Customer: `5626118344`
- Campaign: `Scalamandre Search` (`24338924341`)
- Channel: Search
- Daily budget retained: `$50`
- Campaign status: `ENABLED` -> `PAUSED`

No budget, bidding, targeting, ad, asset, keyword, or conversion-goal settings
were changed.

## Safety and verification

- Exact customer, campaign ID, campaign name, and Search-channel guards passed.
- Google Ads validation-only mutation passed before the live update.
- One campaign-status update was applied.
- A post-update API read verified campaign status `PAUSED` at `$50/day`.

The older full launch-audit script could not be reused as the pause guard because
its approved-keyword-count check no longer matches the live campaign. This did
not affect the narrower campaign-status mutation and should be reviewed before
the launch audit is used again.
