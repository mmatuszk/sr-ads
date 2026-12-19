# Meta purchase match rate and Shopify samples — 2026-12-19

**Separate sample variant IDs are the strongest explanation for the low
purchase match rate.** Every unmatched purchase ID in Meta's diagnostic
examples was a managed sample. This is a catalog matching issue: Meta
received those events but could not match their IDs to catalog items.
It does not mean the pixel recorded only 31.8% of orders.

## What Meta reported

[Commerce Manager event diagnostics](https://business.facebook.com/commerce/1490344239131787/events/sources/1167478672359756/?business_id=573991160886888)
for catalog `1490344239131787` and pixel `1167478672359756` showed these
28-day match rates for November 19–December 16, 2026:

| Interaction | Catalog match rate |
| --- | ---: |
| Overall | 92.6% |
| Product views | 94.5% |
| Adds to cart | 54.9% |
| Purchases | 31.8% |

Meta flagged lower purchase matching than views and adds to cart, plus
unmatched content IDs. It reported no critical issues.

## Why a fabric view can match but a sample purchase does not

1. A shopper views a published fabric. Its Shopify variant ID is a Meta
   catalog content ID.
2. The theme's sample form submits the separate sample variant ID, not the
   fabric variant ID. See `sr-theme/sections/main-product.liquid` and
   `sr-theme/snippets/native-sample-option.liquid`.
3. The sample is a separate Shopify product tagged `sr_sample_product`.
   Its `sample.source_product` reference identifies the parent in Shopify,
   but the ID sent at checkout still belongs to the sample. Publishing the
   parent alone does not make that ID match.

Standalone vendor requests (SKUs starting with `ANYVENDORSAMPLE-`) are
different. They have their own listings and are not managed sample children.
See the Any Vendor Sample section of `sr-theme/SR-README.md`.

## Evidence and limits

In the December 19 issues export, filter to **Unmatched events** and
**Sample Type = CONTENT_ID**. Look up each Sample Value as a Shopify
ProductVariant. All 22 distinct purchase IDs and all 38 add-to-cart examples
were managed samples. All 22 purchase variants were unlisted and unpublished
on Meta; their parent products were published in the December 18 snapshot
before the [publication changes](2026-12-18-meta-publication-seed.md).

The export contains examples, not a complete event log. Of the 22 purchase
IDs, 13 appeared in Shopify web orders during the dashboard period; the
other nine appeared only in the December 17–19 follow-up data. Do not use
the export as the denominator for the 28-day rate.

### Independent Shopify check

For November 19–December 16 inclusive (Pacific time), Shopify returned 132
orders. Excluding six draft-order-source orders left 126 non-test,
uncancelled web orders (121 paid, five partially refunded). Count each
line once regardless of quantity. Join its Shopify product ID to the
Facebook & Instagram publication flag in the pre-removal snapshot.

| Order line type | Published | Not published |
| --- | ---: | ---: |
| Managed samples | 0 | 149 |
| Standalone vendor sample requests | 11 | 0 |
| Regular products | 55 | 0 |
| Total | 66 | 149 |

Published products accounted for **66 of 215 lines (30.7%)**, close to
Meta's 31.8%. This supports the explanation but does not reproduce Meta's
metric. Order lines are not pixel events, and the December 18 snapshot
approximates publication during the earlier window. The window ended before
the December 18 removals.

Private inputs remain outside Git: `issue_report_catalog1490344239131787_pixel1167478672359756.csv`
and `~/sr-ads-runtime/changes/meta-pinterest-seed-2026-12-18/before.json`.

## Operating guidance

Keep managed samples out of the advertising catalog. Do not publish them
just to raise the match rate. For future checks, separate managed samples,
vendor requests and regular purchases. Investigate unmatched regular product
IDs separately. If evaluating parent-product attribution, preserve the actual
sample transaction value and distinguish samples from full purchases without
duplicating purchase events. No tracking, publication or campaign changes
were made in this investigation.
