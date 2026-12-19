# Meta catalog ad eligibility and sold-out products — 2026-12-19

**Keep sold-out products published to Facebook & Instagram.** After Shopify
syncs availability as `out of stock`, Meta stops showing the item in catalog
ads. The record can still say **Eligible** in Commerce Manager. Once the item
syncs back in stock, it can serve again if it meets the other ad requirements.
Eligibility does not guarantee impressions.

Use Shopify publication for deliberate channel exclusions only. Unpublishing
also affects organic shopping. No supplemental feed or Pine webhook is needed
for routine stock changes. If a sold-out product still appears in catalog ads,
check the variant's availability in Meta and the latest Shopify sync first.
Review ads with manually selected creative and fixed product links separately:
the catalog stock rule does not pause those ads.

Sources: [Meta catalog availability guidance](https://business-auth.facebook.com/business/tools/shops/catalog-data?locale=en_GB)
and [Shopify's Meta ad troubleshooting guide](https://help.shopify.com/en/manual/promoting-marketing/autopilot/meta-ads).

## What the account showed

The [ID reconciliation](2026-12-19-meta-catalog-reconciliation.md) matched
all 3,524 published Shopify products to Meta. Each had one variant. The
69 hidden records with missing attributes were previously unpublished and
are outside this group.

Catalog membership and ad eligibility are separate from whether a purchase
event matches a catalog item. See the [sample purchase ID investigation](2026-12-19-meta-purchase-match.md).

| Check | Products |
| --- | ---: |
| Shopify available for sale | 2,994 |
| Shopify unavailable for sale | 530 |
| Meta: Eligible + In stock (displayed total) | 2,971 |
| Shopify available products matched by ID in those results | 2,994 |
| Meta: Eligible + Out of stock | 530 |
| Meta: Not eligible | 0 |
| Meta: Not approved | 0 |

## Why the displayed count was 23 short

**No available Shopify products were missing.** With Shopify selected as
the data source and **Eligible + In stock** applied, [Commerce Manager](https://business.facebook.com/commerce/1490344239131787/products?business_id=573991160886888)
displayed 2,971 results but returned 2,998 distinct content IDs across
30 pages (29 × 100 plus 98 on the last page). The footer understated the
row count by 27. Four of those rows were previously unpublished, hidden
records from the group of 69 above:

| Product | Meta content ID |
| --- | --- |
| Barbara Wornum Watercolor | `51897437749553` |
| Jean Paul Gaultier Cabaret | `51897443778865` |
| Scalamandre Le Treillage | `51897453248817` |
| Scalamandre Stan Hwet | `51897453478193` |

After excluding those four rows, the remaining 2,994 IDs matched Shopify's
published, available-for-sale variant IDs exactly. The apparent gap was a
reporting discrepancy, not 23 rejections. No feed changes were needed.

For future checks, read through the last row, deduplicate content IDs and
compare both directions against Shopify. Check unexpected IDs against the
removal log before taking action. This verifies inclusion in the filtered
results, not actual ad delivery.

## Delivery warnings

The [Shopify source diagnostics](https://business.facebook.com/commerce/1490344239131787/data_sources/29696887003272582/?business_id=573991160886888)
also reported two unsupported delivery methods under **Not showing in Shops
or ads**. Meta did not identify the items. Exactly two published Shopify
products had shipping disabled, making them likely but unconfirmed matches:

- [Clarence House Saarinen Melodic Jacquard](https://admin.shopify.com/store/5zudxd-i1/products/10412827410737)
- [Scalamandre Jean Paul Gaultier Folk Indigo](https://admin.shopify.com/store/5zudxd-i1/products/10413206044977)

### Shopify shipping correction

After the review, we enabled **Requires shipping** on the two variants above:
Clarence House `51896651940145` and Scalamandre `51897501188401`. The only
field submitted for each variant was `inventoryItem.requiresShipping`
(`false` → `true`).

Shopify returned no errors. A separate read confirmed both settings were
enabled. Both variants remained sold out with zero inventory. SKUs, prices,
inventory tracking and policy, product status and Facebook & Instagram
publication were unchanged. No feed or campaign settings were edited.

We have not verified whether Meta cleared the two warnings after sync.
