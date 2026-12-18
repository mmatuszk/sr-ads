# Shopify collections for Meta catalog ads — 2026-12-17

Pilot: use Shopify collection membership to screen products for Meta catalog
ads without unpublishing individual products, adding a feed, or changing ads.
No existing campaign was switched to these sets. A campaign using All Products
or Designs That Inspire does **not** inherit the exclusions.

For a future catalog campaign, select the desired SR Ads set and leave
[Include other products from catalog](https://www.facebook.com/business/help/947391254197807)
off wherever offered. That option permits delivery beyond a selected set and
is particularly relevant to the smaller Conversion Drivers set.

## Changes

Enabled only `smartCollectionCondition` (false → true) on the existing product
definitions `custom.ad_status` (240677814577) and `custom.ad_segment`
(240677781809). Admin API read-back confirmed that the choices, access, types,
descriptions and other capabilities stayed unchanged. No product values,
tags, product publications, cohort definition or Pine jobs were changed.

Created the following collections, all initially unpublished. At 18:10:13 PT,
published only the two advertising collections to Facebook & Instagram
(Shopify publication 333778944305). All three stayed off Online Store and
all other channels.

| New collection | Shopify rule | Shopify members | Members already on Meta channel |
| --- | --- | ---: | ---: |
| [SR Ads — Excluded](https://admin.shopify.com/store/5zudxd-i1/collections/544784482609) | Ad Status = exclude; private helper | 87 | 62 |
| [SR Ads — Eligible](https://admin.shopify.com/store/5zudxd-i1/collections/544784613681) | ACTIVE products minus the helper | 7,457 | 7,455 |
| [SR Ads — Conversion Drivers](https://admin.shopify.com/store/5zudxd-i1/collections/544784646449) | ACTIVE and Ad Segment = conversion_driver, minus the helper | 77 | 77 |

Only exclude explicit `exclude` values; a blank ad status remains eligible.
The two sets overlap. Both use [collection exclusions](https://help.shopify.com/en/manual/products/collections/create-collection),
which Shopify limits to five collections per store. Do not remove or repurpose
the helper while the ad collections reference it.

## Verification

- Compared all three complete product ID sets with a separate scan of 18,759
  Shopify products. All matched. Of 7,517 products on the channel, 62 were
  flagged. The other 25 helper members were unlisted. Two active products
  not published to Meta stayed unpublished.
- Verified the new 77-product set equals the existing 80-product Designs That
  Inspire collection (536348098865) minus products 10412786417969,
  10413119373617 and 10413203128625. The original collection was not edited.
- Shopify confirmed both publications, no reported collection feedback and
  no publication for the helper. The first count for Conversion Drivers was
  zero while Shopify indexed the rule; wait for membership before publishing.
- [Commerce Manager product sets](https://business.facebook.com/commerce/catalogs/1490344239131787/sets/?business_id=573991160886888):
  at the 18:20 PT check, the connected Shopify partner source showed “All good”
  and a newer update than the publication. Neither set was visible in search
  or in the newest sets. The partner timestamp is not a collection receipt.
  **Pending:** verify both Shopify collection IDs and membership in Meta before
  selecting either set. Do not recreate the collections to force a sync.
