# Shopify collections for Meta catalog ads — 2026-12-17

**December 18 decision:** [Shopify channel publication](2026-12-18-meta-publication-seed.md)
now controls Meta assortment. The pilot and counts below predate the
removals. Use fresh channel membership for any follow-up comparison.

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
  Both sets appeared by the December 18 check below.

## December 18, 2026 — collection sync check

**Do not rely on Eligible for full coverage yet.** Both Shopify-managed sets
linked back to the correct collections in Meta catalog 1490344239131787.
Conversion Drivers matched by count, not by a complete ID comparison.

| Set | Shopify members | Published to Facebook & Instagram | Meta products | Count gap |
| --- | ---: | ---: | ---: | ---: |
| [Eligible](https://business.facebook.com/commerce/1490344239131787/products/?business_id=573991160886888&filterOption=29785485324445753) | 7,486 | 7,484 | 5,976 | 1,508 (20.1%) |
| [Conversion Drivers](https://business.facebook.com/commerce/catalogs/1490344239131787/sets/create/?business_id=573991160886888&entry_source=sets_edit&set_id=40664887173157215) | 77 | 77 | 77 | 0 |

The 87-member Excluded helper remained unpublished on every channel. Neither
Shopify ad collection contained a helper member. All drivers were in Eligible.

### What the gap means

- Shopify reported 691 unavailable products among 7,484 published members.
  Meta marked 695 Shopify-sourced products out of stock, including 507 in
  Eligible. Stock alone cannot explain the gap.
- Meta's Shopify source showed 7,661 products, zero under both Not eligible
  and Not approved, and four delivery-method issues in partner diagnostics.
  The last 24 hours showed 541 additions or updates, one removal and zero
  failed uploads. These are catalog checks, not proof of collection sync.
- The [Eligible rule](https://business.facebook.com/commerce/catalogs/1490344239131787/sets/create/?business_id=573991160886888&entry_source=sets_edit&set_id=29785485324445753)
  listed 5,874 product group IDs, **102 fewer** than the filtered product
  count. This difference is unresolved. The 1,508 gap is a net count
  difference, not a verified list of missing IDs.

Spot checks in the order returned by Shopify, after filtering to published
members (one-based). All five were in Meta's catalog.

| Position | Meta content ID (Shopify variant) | Meta stock | In Eligible set |
| ---: | --- | --- | --- |
| 5,873 | 51896973361457 | In stock | Yes |
| 5,874 | 51896973263153 | In stock | Yes |
| 5,875 | 51896971886897 | In stock | No |
| 5,876 | 51896971821361 | In stock | No |
| 7,484 | 51896339300657 | Out of stock | No |

The three absent products were marked Eligible by Meta. This suggests
incomplete set membership, not a confirmed size limit or a known sync delay.

### Read-only recheck scheduled for December 19, 19:46 Pacific

Recount distinct Shopify products published to 333778944305, then compare
with the filtered Meta Products footer, not the rounded set card or variant
count. Recheck the rule size and the IDs above; collection order can change.
If counts converge, compare membership by ID before declaring a full match.
Do not recreate collections or force a sync. No catalog or ad changes were
made during the investigation.
