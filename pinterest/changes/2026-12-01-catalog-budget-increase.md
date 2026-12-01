# Pinterest Catalog Daily Budget Increase

Date: 2026-12-01

## Authorized change

User approved increasing only the active catalog campaign to $168/day, leaving
everything else unchanged.

- Ad account: `549769668148`
- Campaign: `2025-11-15 04:36 UTC | Catalog sales`
- Campaign ID: `626757012436`
- Previous daily budget: $140
- Saved daily budget: $168
- Increase: $28/day (20%); approximately $840 additional per 30 days.

## Execution and verification

Updated only the Budget amount field through the signed-in Pinterest Campaign
Manager session and saved edits. Reopened campaign settings and verified
`168.00` with budget type Daily. Campaign remained Active, running continuously,
with Conversions / Checkout optimization and dynamic retargeting unchanged.
No other campaign or account settings were edited. API credentials were not
changed; the existing API tokens require reauthorization.

## Decision context

The dedicated Conversions table (UTC, 30-day click / 30-day view, date of ad
event) showed the following catalog campaign results at review time:

| Period | Spend | Attributed checkouts | Attributed order value | ROAS | CPA |
| --- | ---: | ---: | ---: | ---: | ---: |
| October 2026 | $4,341.56 | 80 | $12,803.31 | 2.95 | $54.27 |
| November 2026 | $4,204.34 | 54 | $21,470.66 | 5.11 | $77.86 |

These are platform-attributed results, not incremental revenue, and may overlap
other channels. The Overview Results column disagreed with the dedicated
Conversions table and was not used for the decision. Conversion-event-date and
Pacific-time reporting can produce different monthly totals.

Recommended follow-up: review after two weeks and again after 30 days, allowing
for purchase lag and checking total-store revenue versus combined ad spend.
No follow-up automation was created.
