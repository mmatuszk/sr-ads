# Meta Advantage+ catalog sales launch — 2026-12-19

We published **Silk Resource | Advantage+ Catalog Sales | US** with a
**$30 daily campaign budget** and a **2:00 PM Pacific start on December 19,
2026** (PST, 22:00 UTC). There is no end date.

Before publication, we moved the draft start from 12:05 PM to 2:00 PM and
reduced the budget from $50 to $30 per day for the slower season. The $30
is a daily average. Ads Manager displayed a maximum of $52.50 in a day and
$210 in a week.

## Publication and verification

With explicit approval, we published the existing draft in
[Ads Manager](https://adsmanager.facebook.com/adsmanager/manage/ads?act=2423177708427938&business_id=573991160886888&selected_campaign_ids=52713893965778&selected_adset_ids=52713893965978)
under `silkresource` business `573991160886888`, ad account `2423177708427938`.
The [silkads MCP restrictions](2026-12-19-silkads-mcp.md) stayed in place.
Draft review showed no errors. Meta confirmed publication of one campaign,
one ad set and one ad. After refresh, before the scheduled start:

| Item | Meta ID | Status |
| --- | --- | --- |
| Campaign: Silk Resource \| Advantage+ Catalog Sales \| US | `52713893965778` | Scheduled |
| Ad set: New Sales Ad Set | `52713893965978` | Scheduled |
| Ad: New Sales Ad | `52713893966178` | Processing |

Spend was **$0.00**. Publication did not confirm ad approval or delivery.

## Published settings

- **Sales:** Auction, highest volume, Advantage+ campaign budget. Maximize
  website conversions using **Purchase** on the existing Shopify pixel
  `1167478672359756`. Standard attribution: 7-day click, 1-day view or
  1-day engagement.
- **Pixel access:** We connected the pixel to ad account `2423177708427938`.
  [Connected assets](https://business.facebook.com/latest/settings/events_dataset_and_pixel?business_id=573991160886888&selected_asset_id=1167478672359756&selected_asset_type=pixel&detail_view_tab=CONNECTED_ASSETS)
  showed both accounts after reload. The Instagram ad account
  `346356244359212` remained connected.
- **Audience and placements:** Broad US Advantage+ audience, all genders,
  minimum age 18. Advantage+ placements included WhatsApp Status, with
  unknown ages allowed on WhatsApp.
- **Products:** Shopify Product Catalog `1490344239131787`, dynamic
  **All Products** set `1453355873533936`. Shopify Facebook & Instagram publication
  controls inclusion. No product publication or feed changes were needed.
  See [catalog eligibility and stock](2026-12-19-meta-ad-eligibility.md).
- **Creative:** Silk Resource on Facebook and `@silkresource` on Instagram.
  Carousel with catalog product media, Advantage+ creative, dynamic
  `product.name` headlines and **Shop Now**. Product cards retain their
  catalog links; the final card links to [Silk Resource](https://silkresource.com/).

Primary text:

> Designer fabrics, wallpaper and trims. Handpicked since 2004.

We reviewed Facebook and Instagram feeds, Stories and Reels. Meta could not
preview Facebook Business Explore (mobile), Audience Network native, banner
and interstitial, or Audience Network rewarded videos. These warnings did
not block publication or change placements.

## Shopify and GA4 tracking

Ads Manager's URL builder confirmed these seven parameters:

```text
utm_source={{site_source_name}}&utm_medium=paid_social&utm_campaign=advantage_plus_catalog_sales_us&utm_id={{campaign.id}}&utm_term={{adset.id}}&utm_content={{ad.id}}_{{placement}}&utm_source_platform=meta
```

The [December 20 delivery and tracking check](2026-12-20-advantage-plus-catalog-sales-24h.md)
confirmed delivery and tagged sessions in Shopify and GA4. No attributed
purchase was available to verify purchase tracking.

When reviewing purchases, separate [managed samples](2026-12-19-meta-purchase-match.md)
from regular items. The pre-launch 31.8% purchase match rate measured
catalog ID matching, not the percentage of orders the pixel recorded.
