# Max-2 product-spend review

## Scope

Campaign `20647427212`, September 4–December 2, 2026, inclusive, using account
reporting dates in America/Los_Angeles. The review includes all 30 products
with at least $50 of Shopping-product spend and attributed purchase value below
ad cost. Campaign spend was $17,030.27; Shopping-product rows cover $16,483.53
(96.79%). The selected cohort spent $2,243.60 for $281.84 of Google purchase
credit. Purchase credit is not a reconciliation of sales of the advertised item.

No exclusions have been applied by this workflow. `keep` and `remove` mean
retain or propose removal from **Max-2 only**. They do not authorize Shopify
unpublishing, Pinterest changes, or an account-wide Google exclusion label.
Any apply pathway must be selected and explicitly authorized separately, with
appropriate live-state and evidence checks.

## Shopify evidence

All-channel purchases are separate from Google attribution. Revenue is USD
merchandise after discounts/refunds, excluding shipping/tax, cancelled, test,
and unpaid orders. Exact variant/parent IDs, native sample source references,
and unique exact legacy sample attributes are used; no fuzzy joins.

- Earlier history: January 1–September 3, 2026 Pacific.
- Review purchases: September 4–December 2, 2026 Pacific.
- Later purchases: December 3 through 18:35 Pacific (commerce snapshot start).
- Commerce snapshot: `commerce-20261204T023518Z-4d89b15f`; orders and refund-file
  checksums matched the manifest. This is less than one day of post-period
  follow-up, not a mature two-month window.
- Seven custom sample lines storewide lack a reliable source-product mapping.
- One product had review-period full-product sales; seven others had only
  earlier-2026 full-product sales; 13 had only sample sales in 2026; nine had no
  matched 2026 purchases. Earlier sales are context, not recent-ad revenue.
- Fairy Tale Garden had $178.99 full-product revenue plus $5.99 samples and a
  same-customer sample-to-full purchase interval of six days. Remaining stock
  was two selling units at $178.99, or $357.98 gross inventory value.

Current-stock gross value sums positive variant quantities times current prices;
it assumes all stock sells without future discounts/returns and is neither
expected revenue nor profit. Standard-stock values assume no replenishment.
Special-order inventory is not a ceiling on future sales. Selling units may
represent yards, pieces or other variant units; do not infer yards from a count.

## Review runtime

Prepare using the Ads virtual environment, from sr-ads:

```sh
.venv/bin/python google/scripts/prepare_max2_spend_review.py
.venv/bin/python google/scripts/serve_max2_spend_review.py
```

Default route: `http://127.0.0.1:8850/`.
Private runtime: `~/sr-ads-runtime/reviews/max2-2026-12-03/`.
Scope: `max2-product-spend-20260904-20261202-v1`.

The preparer requires the private aggregate source at
`outputs/max-2-product-review-2026-12-03/shopify-reconciliation-with-stock.json`.
It uses the shared `sr_automation.shopify_bulk_backup` adapter against pinned
catalog snapshot `catalog-20261203T083349Z-4bd7ec52`, after Pine backup health
and `sr-backup verify-shopify-export` checks. It records the snapshot run ID,
completion timestamp, API version, products SHA-256, host and source path.
Photos/catalog values are labeled current in that pinned backup; inventory and
title are separately read live at preparation time and timestamped.

Immutable original evidence is stored in `evidence.json` and the SQLite evidence
table. Re-running preparation reuses the original evidence and only fetches
missing photos; it does not overwrite evidence or delete feedback. Cosmetic
server rendering changes do not change the scope. A future intentional evidence
refresh must retain the initial at-analysis values and preserve decisions.

Feedback is in `feedback.sqlite3` through `ReviewFeedbackStore`, separate from
evidence. Stable product GIDs identify records. Fixed vocabulary: `none`, `keep`,
`remove`. Decision buttons toggle back to `none`; notes autosave. Shortcuts:
`1` Keep, `2` Remove, `S` Save, `U` Undo, `[`/`]` pages. Undo is a scope-namespaced,
session-persisted full LIFO stack, including previous notes and cleared states.
Search and decision-state filters operate across all 30 products; server-side
pages are bounded to 10/25/50. Pending pages refill after a decision.

`api/export` returns the evidence hash, provenance, products, and feedback.
There is no apply endpoint or external mutation capability in the server.
All snapshots, photos, databases, exports and QA artifacts stay outside Git.

## Verification

- All 30 photos cached; default response 10 cards / 10 images, 41,148 bytes,
  measured time to first byte approximately 0.002 seconds on the Mac.
- Desktop photo/evidence layout visually inspected.
- Browser tests run against a separate QA database, not the reviewer's queue:
  notes autosave, three reversible decisions across two products, full Undo
  across reload, exact prior notes/decisions, empty-stack state, injected failed
  restore retaining history, full-population search, automatic filters/refill,
  and pagination/page size.
- No production feedback created by the tests; no external changes performed.
