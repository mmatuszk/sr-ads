# Meta publication seeded from Pinterest — 2026-12-18

Silk Resource reduced Shopify's Facebook & Instagram publication from
7,546 to 3,524 products. This was a **one-time selection**, not an ongoing
sync. Manage the two channels independently going forward. We did not
switch campaigns to the [pilot collections](2026-12-17-shopify-meta-ad-collections.md).

## Selection and operation

Starting with products already published to Facebook & Instagram
(`333778944305`), retain only those also published to Pinterest
(`284533653809`) without `custom.ad_status = exclude`. Stock was not a filter.

- Unpublished 3,993 products absent from Pinterest and 29 shared products
  marked `exclude`. The latter remained on Pinterest.
- Added nothing. The only Pinterest-only product,
  [Samuel & Sons 4 samples](https://admin.shopify.com/store/5zudxd-i1/products/10413200933169),
  stayed off Meta.
- Used Shopify `publishableUnpublish` for Facebook & Instagram only. This
  affects organic shopping as well as catalog ads. No products were deleted,
  and no collections, metafields, feeds or campaigns were edited.

## Verification

Shopify returned no user errors for 4,022 distinct products. A readback
across 18,759 Shopify products confirmed that the changed Meta IDs exactly
matched the approved removal list. Every other channel retained its original
product IDs.

| Shopify publication | Before | After |
| --- | ---: | ---: |
| Facebook & Instagram | 7,546 | 3,524 |
| Pinterest | 3,554 | 3,554 |
| Google & YouTube | 3,582 | 3,582 |
| Online Store | 18,005 | 18,005 |
| Shop | 210 | 210 |
| Point of Sale | 7,943 | 7,943 |

These are Shopify publication counts, not confirmation of downstream
[Meta catalog](https://business.facebook.com/commerce/catalogs/1490344239131787/products/?business_id=573991160886888)
sync or ad eligibility. The earlier 7,484 figure counted published members
of the Eligible collection, not all products on the channel.

The [December 19 catalog reconciliation](2026-12-19-meta-catalog-reconciliation.md)
confirmed that all 3,524 published products were present in Meta.

## Audit and recovery

Private records are outside Git in
`~/sr-ads-runtime/changes/meta-pinterest-seed-2026-12-18/`: `before.json`,
`restore-list.json`, `results.jsonl` and `verification-1797654248092062000.json`.
For an approved rollback, review subsequent publication changes first.
Republish only the intended IDs from the restore list to Facebook & Instagram
and verify channel membership by ID. Do not recalculate the rollback list
from current Pinterest membership.
