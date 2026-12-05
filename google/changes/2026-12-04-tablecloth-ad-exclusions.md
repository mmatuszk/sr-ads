# Tablecloth Google Ads exclusions — December 4, 2026

The user authorized excluding the same tablecloth cohort from Google Ads,
explicitly **without removing products from the Google channel**.

## Applied scope

Used the 46-product cohort resolved for the preceding Pinterest tablecloth
removal, including already unpublished samples and one explicit tablecloth/
pillows bundle. Product IDs and source qualification are retained in the
private Pinterest ledger and
`pinterest/changes/2026-12-04-tablecloth-channel-unpublish.md`.

- Set only `custom.ad_status = exclude` through Shopify `metafieldsSet` with
  compare-digest guards, in batches of no more than 25.
- **39 product values changed; seven were already excluded.**
- All 46 resulting Shopify statuses verified as `exclude`.
- **29 products remain published to Google & YouTube**, exactly as before;
  the other 17 were not Google-published and were not published by this task.
- Every observed publication value, product lifecycle status, title, handle,
  variant list, ad segment, cohort membership, and exclusion reason remained
  unchanged. No `publishableUnpublish` or Merchant destination exclusion was
  used. No attempt was made to suppress free listings.
- Pine webhooks, mappings, campaigns, budgets and bids were not changed.

## Delivery and verification

The native Shopify Google & YouTube mapping translates the SR status to
`custom_label_1 = exclude`. Both enabled Max-2 asset groups were read back and
already have all included branches guarded against that value. No listing-tree
change was needed.

Native processing is asynchronous. Initial GMC readback found seven already
excluded offers and 22 still labeled active. Subsequent readback verified
**all 29 Google-published offers carry `custom_label_1 = exclude`**, with no
pending offers. All 29 remain Google-channel published and all observed
other-channel publication values are unchanged. The private ledger records
the exact final verification timestamp.

Private per-batch mutation response, before/after publication snapshots, and
processed GMC offer checks are recorded in
`~/sr-ads-runtime/changes/google-tablecloths-2026-12-04/apply.json`.
The script `google/scripts/exclude_tablecloths_google_ads.py` is read-only by
default; `--apply` changes only the status metafield, while `--verify` checks
Shopify publication preservation and processed GMC labels. Reusing this script
does not authorize exclusion of a new or expanded cohort.
