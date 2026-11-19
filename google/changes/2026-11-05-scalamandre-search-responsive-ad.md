# Scalamandre Search responsive-ad replacement

Date: 2026-11-05

Status: applied and API-verified

## Reason

The campaign's original responsive search ad contained copy that did not meet
the documented Silk Resource claim and tone guardrails, including `authentic`,
`wholesale prices`, `huge discounts`, `sale today`, `fraction of retail`, and
`below-MSRP prices` claims.

## Approved replacement

The canonical 15 headlines, four descriptions, final URL, and claim guardrails
are recorded in:

`../../creative-assets/copy/scalamandre-search.md`

The replacement is intentionally unpinned. The existing campaign-level
callouts, sitelinks, and structured snippets provide the supporting benefits
and destinations.

## Deployment controls

`../scripts/replace_scalamandre_search_ad.py`:

- guards customer `5626118344`, campaign `24338924341`, ad group
  `202466435242`, and superseded ad `827350792767`;
- requires the campaign to remain paused and the ad group enabled;
- validates all copy limits and the Silk Resource final URL;
- runs Google Ads validation-only before mutation;
- creates the replacement as enabled and pauses, rather than removes, the old
  ad in the same request;
- verifies both ad states and confirms the campaign remains paused.

Pausing the old ad preserves an explicit rollback path without allowing the
superseded copy to serve at launch.

## Result

The guarded replacement completed successfully on 2026-11-05:

- Google Ads validation-only passed before mutation.
- New responsive search ad `830597632266` was created and enabled with all 15
  approved headlines and four approved descriptions, with no pinning.
- Superseded ad `827350792767` was paused and retained for rollback.
- The replacement entered Google's normal policy review with initial approval
  status `UNKNOWN`.
- The final URL remained
  `https://silkresource.com/collections/scalamandre`.
- Campaign `24338924341` remained paused and was not launched.

A subsequent idempotency check verified the new/old ad states without
proposing another mutation.
