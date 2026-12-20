# Meta Advantage+ catalog sales: 24-hour check — 2026-12-20

**Silk Resource | Advantage+ Catalog Sales | US** was delivering. Shopify and
GA4 both recorded tagged visits from Facebook and Instagram. Neither showed
a campaign purchase, so we could verify traffic attribution but not purchase
tracking end to end.

The original check ran from the [scheduled launch](2026-12-19-advantage-plus-catalog-sales-launch.md)
at 2:00 PM on December 19 to 1:40 PM on December 20, 2026, Pacific time
(23 hours and 40 minutes). The two follow-up comparisons below use the
same start time and their own December 20 cutoffs.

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

## Facebook and Instagram: clicks and landing page views

At **1:54 PM Pacific**, Meta's publisher breakdown still matched the
$43.43 campaign total. Instagram cost less per link click ($2.04 vs.
$2.97), but **Facebook cost less per landing page view** ($2.97 vs.
$4.08). Meta recorded 9 landing page views for 9 outbound clicks on
Facebook and 4 views for 7 outbound clicks on Instagram.

| Meta Ads metric | Facebook | Instagram | Threads | Total |
| --- | ---: | ---: | ---: | ---: |
| Spend (USD) | $26.71 | $16.33 | $0.39 | $43.43 |
| Share of spend | 61.5% | 37.6% | 0.9% | 100.0% |
| Impressions | 276 | 241 | 43 | 560 |
| Clicks (all) | 12 | 12 | 0 | 24 |
| Cost per click (all) | $2.23 | $1.36 | — | $1.81 |
| Link clicks | 9 | 8 | 0 | 17 |
| Cost per link click | $2.97 | $2.04 | — | $2.55 |
| Outbound clicks | 9 | 7 | 0 | 16 |
| Cost per outbound click | $2.97 | $2.33 | — | $2.71 |
| Landing page views | 9 | 4 | 0 | 13 |
| Cost per landing page view | $2.97 | $4.08 | — | $3.34 |

All clicks include interactions that stayed on Meta. Only outbound
clicks led off the platform. Meta counts landing page views separately
from Shopify and GA4 sessions.

## Cost per click compared with Pinterest and Google

At **1:58 PM Pacific**, Meta's **$2.73 per outbound click** was 1.8×
the cost on Pinterest, 2.7× the Google Ads average and 3.2× the cost
on Google Performance Max-2. Since 1:54 PM, Meta had recorded $0.24
more spend, one more impression and no new clicks.

| Campaign or platform | Spend (USD) | Impressions | Clicks | CPC | Click-through rate | CPM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Meta catalog sales** | **$43.67** | **561** | **16** | **$2.73** | **2.85%** | **$77.84** |
| Facebook | $26.86 | 277 | 9 | $2.98 | 3.25% | $96.97 |
| Instagram | $16.42 | 241 | 7 | $2.35 | 2.90% | $68.13 |
| Threads | $0.39 | 43 | 0 | — | 0.00% | $9.07 |
| Pinterest Catalog Sales | $152.76 | 4,816 | 101 | $1.51 | 2.10% | $31.72 |
| Google Ads overall | $173.47 | 14,190 | 172 | $1.01 | 1.21% | $12.22 |
| Google Performance Max-2 | $141.83 | 14,129 | 165 | $0.86 | 1.17% | $10.04 |

Meta and Pinterest count outbound clicks here. Google Ads reports ad
clicks, which are not necessarily outbound visits. CPC is total spend
divided by the corresponding click count. Meta includes Facebook,
Instagram and Threads. Google Ads includes Max-2 and Scalamandre Search.
The Google Ads and Pinterest APIs supplied hourly data from launch to
the check, including the partial final hour.

Meta had a higher outbound click-through rate than Pinterest (2.85% vs.
2.10%), but that did not offset the higher cost per 1,000 impressions
(CPM): $77.84 vs. $31.72. With just 16 outbound clicks, it is too early
to judge Meta's return on ad spend.

**Decision:** Leave the $30 daily budget and all settings unchanged.
The December 27 review will check spend, purchases, purchase value and
ROAS, repeat the Facebook and Instagram breakdown and compare CPC across
channels for December 20–26, seven complete Pacific days.
