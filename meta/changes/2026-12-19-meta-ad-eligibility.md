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

| Check | Products |
| --- | ---: |
| Shopify available for sale | 2,994 |
| Shopify unavailable for sale | 530 |
| Meta: Eligible + In stock | 2,971 |
| Meta: Eligible + Out of stock | 530 |
| Meta: Not eligible | 0 |
| Meta: Not approved | 0 |

The [Commerce Manager](https://business.facebook.com/commerce/1490344239131787/products?business_id=573991160886888)
stock filters with Shopify as the source accounted for 3,501 products.
The 23-product difference remains unexplained. Do not treat it as 23
rejections or report Shopify's 2,994 as confirmed ad-ready inventory.
Compare content IDs with Shopify variant IDs if an exact count is needed.

## Delivery warnings

The [Shopify source diagnostics](https://business.facebook.com/commerce/1490344239131787/data_sources/29696887003272582/?business_id=573991160886888)
also reported two unsupported delivery methods under **Not showing in Shops
or ads**. Meta did not identify the items. Exactly two published Shopify
products had shipping disabled, making them likely but unconfirmed matches:

- [Clarence House Saarinen Melodic Jacquard](https://admin.shopify.com/store/5zudxd-i1/products/10412827410737)
- [Scalamandre Jean Paul Gaultier Folk Indigo](https://admin.shopify.com/store/5zudxd-i1/products/10413206044977)

Both had zero inventory and were unavailable for sale. Check shipping settings
before restocking. No product, feed or campaign settings changed during this review.
