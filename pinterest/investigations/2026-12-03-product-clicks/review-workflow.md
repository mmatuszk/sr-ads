# Attended Pinterest exclusion review

The 17 below-cost products are reviewed at `http://127.0.0.1:8848/`.
Keep means retain in Pinterest ads; Remove proposes exclusion from Pinterest ads.
Neither choice changes an external service. Recommendations are not preselected
human feedback. Maison d'Hermine is recommended for removal, not retention.

Prepare with `pinterest/scripts/prepare_spend_review.py`; serve with
`pinterest/scripts/serve_spend_review.py`. Evidence, photos, and SQLite feedback
live outside Git at `~/sr-ads-runtime/reviews/pinterest-2026-12-03/`.
The server binds only to loopback. The `/api/export` endpoint exports feedback,
the reviewed evidence, and pinned catalog provenance for a later apply proposal.
No apply endpoint exists. Explicit authorization is still needed for exclusions.

The existing Shopify financial results and their cutoff are unchanged. Catalog
and photo evidence use the shared `sr_automation.shopify_bulk_backup` adapter,
transmitted to a read-only Python process on Pine because Pine's installed
automation checkout lacks that adapter. No remote source files were modified.
Backup health returned healthy; both exact catalog and commerce snapshots passed
`sr-backup verify-shopify-export`. Catalog provenance includes the run ID,
completion time, API version, original host/path and products SHA-256. Catalog
values are labeled current in pinned backup, not live. Original evidence is
inserted once in SQLite; subsequent serving does not replace it or feedback.

## Verification

- Real queue HTTP 200; default response 32 KB; TTFB approximately 2 ms.
- Default page bounded to ten cards and ten images; server-side filters/search.
- Search found Fasianella outside the first page; status changes immediately
  submitted, and pending decisions replenished ten cards with updated counts.
- In an isolated QA SQLite database: saved Keep on A, changed A to Remove,
  saved Keep on B, reloaded, then undid B, A's second decision and A's first
  decision in LIFO order. Counts restored to 17 pending and Undo(0) disabled.
- Notes were retained through save and undo. Notes-only saves do not re-render
  cards or replace input values. SQLite integrity `ok`.
- Invalid decisions and unknown subjects returned 400. A delayed older revision
  did not overwrite the newer saved decision.
- Stopping the QA server made Undo fail; the undo entry remained available and
  the button stayed enabled. Undo does not push inverse history.
- No test decisions were written to the real review database.

Photos are cached under the private runtime rather than embedded in each HTML
page. Product/admin links retain exact stable product identities. The earlier
read-only HTML report remains separately available on port 8847.
