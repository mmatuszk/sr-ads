# Meta Advantage+ catalog sales: 24-hour check — 2026-12-20

**Silk Resource | Advantage+ Catalog Sales | US** was delivering. Shopify and
GA4 both recorded tagged visits from Facebook and Instagram. Neither showed
a campaign purchase, so we could verify traffic attribution but not purchase
tracking end to end.

The reporting window ran from the [scheduled launch](2026-12-19-advantage-plus-catalog-sales-launch.md)
at 2:00 PM on December 19 to 1:40 PM on December 20, 2026, Pacific time
(23 hours and 40 minutes). These are the results available at that cutoff.

## Meta delivery and spend

Meta Ads MCP reported [campaign `52713893965778`](https://adsmanager.facebook.com/adsmanager/manage/ads?act=2423177708427938&business_id=573991160886888&selected_campaign_ids=52713893965778&selected_adset_ids=52713893965978),
ad set `52713893965978` and ad `52713893966178` all **Active**, with no
delivery-blocking errors. All three levels reported the same totals.

| Pacific date | Spend (USD) | Impressions | Link clicks | Outbound clicks | Landing page views |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec 19, from 2:00 PM | $12.45 | 332 | 7 | 6 | 3 |
| Dec 20, through 1:40 PM | $30.98 | 228 | 10 | 10 | 10 |
| **Total** | **$43.43** | **560** | **17** | **16** | **13** |

The $43.43 spans two partial calendar days. December 20 spend was $0.98
above the $30 daily average, below the $52.50 single-day maximum shown at
launch. Meta reported no attributed purchases; the purchase count and value
fields were blank, so we did not treat ROAS as a confirmed zero.

## Shopify and GA4 verification

We filtered both sources to `utm_campaign=advantage_plus_catalog_sales_us`
and `utm_medium=paid_social`. These are separate measurements of the same
traffic, not sessions to add together.

| Source | Shopify sessions | Shopify completed checkouts | GA4 sessions | GA4 purchases |
| --- | ---: | ---: | ---: | ---: |
| Facebook (`fb`) | 8 | 0 | 8 | 0 |
| Instagram (`ig`) | 8 | 0 | 7 | 0 |
| **Total** | **16** | **0** | **15** | **0** |

- **Shopify:** All 16 landing URLs contained each of the seven expected
  parameters exactly once. Neither of the two web orders in the window
  had a matching campaign visit in its customer journey.
- **GA4 (property `400439021`):** We excluded seven Facebook Right Column
  sessions that started before 2:00 PM on December 19. The remaining 15
  sessions had the expected manual campaign fields. GA4 recorded no adds
  to cart, checkout starts or purchases for them.
- **Tag values:** Both sources showed `utm_id=52713893965778`,
  `utm_term=52713893965978`, `utm_source_platform=meta` and `utm_content`
  starting with `52713893966178_` followed by the placement. Placements
  included Facebook mobile Feed and Reels, and Instagram Feed, Stories
  and Reels.

Shopify recorded two Instagram Feed sessions and GA4 recorded one. The
latest event visible across GA4 was at 10:47 AM Pacific. Reporting lag
could explain the difference, but the cause was not confirmed.

**Decision:** Leave the $30 daily budget and all settings unchanged.
The December 27 review will check spend, purchases, purchase value and ROAS.
