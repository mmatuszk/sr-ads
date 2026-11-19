# Scalamandre Search launch

Date: 2026-11-05

Status: launched and API-verified

## Launch configuration

- Campaign: `Scalamandre Search` (`24338924341`)
- Daily budget: `$50`, unshared
- Bidding: Maximize Conversions, no target CPA
- Biddable conversion goal: Purchase / Website only
- Network: Google Search only
- Location: United States, presence only
- Ad group: enabled Search Standard ad group `202466435242`
- Responsive search ad: replacement `830597632266` enabled; superseded ad
  `827350792767` paused
- Campaign assets: eight images, six sitelinks, six callouts, two structured
  snippets, one business name, and one business logo
- Keywords: the existing 25 enabled broad-match keywords remain unchanged by
  owner decision

At preflight, replacement ad `830597632266` was in Google's normal review
process with policy state `UNKNOWN/REVIEW_IN_PROGRESS`; no disapproval or
limited approval was present.

## Safety controls

`../scripts/launch_scalamandre_search.py` performs a complete read-only audit
of the configuration above, rejects blocking ad or asset policy status, runs a
validation-only campaign-status mutation, requires exact customer, campaign,
budget, and replacement-ad confirmations, enables only the campaign status,
and repeats the full audit afterward.

## Result

The guarded launch completed successfully on 2026-11-05:

- The full preflight audit passed.
- Google Ads validation-only passed before mutation.
- One campaign-status update was applied.
- Campaign `24338924341` was verified `ENABLED` with primary status
  `ELIGIBLE` at `$50/day`.
- Google Search-only and United States presence-only targeting remained intact.
- Purchase / Website remained the sole biddable conversion goal.
- All approved ads and campaign assets remained in their guarded states.
- Replacement ad `830597632266` remained in normal Google policy review with
  state `UNKNOWN/REVIEW_IN_PROGRESS`; no disapproval was present.

A subsequent idempotency audit verified the enabled campaign without
proposing another mutation.
