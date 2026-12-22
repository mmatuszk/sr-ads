# How much sales credit should Pinterest get? — December 22, 2026

**Decision:** [Reduce the active Pinterest catalog budget by 20%](../../pinterest/changes/2026-12-22-catalog-budget-reduction.md),
from $168.00 to $134.40 per day. The evidence supports spending more cautiously,
not a conclusion that Pinterest generated no sales. Changing only the window
for credit after an ad view reverses Pinterest's ranking against Google.

For campaign decisions, use Pinterest click-through return on ad spend (ROAS)
and Google's standard purchase ROAS. Show view-through credit separately.
For the business, track Shopify net merchandise sales against combined ad spend,
including later fabric orders **once**. Neither platform measures how many of
those orders would have happened without ads.

## Google versus Pinterest, January–September 2026

These are account-wide totals, including campaigns now paused. Each row is an
alternative way to count purchases, not revenue to add to the other rows.
ROAS is credited purchase value divided by spend, in USD.

| Attribution rule | Spend | Purchases credited | Value credited | ROAS |
| --- | ---: | ---: | ---: | ---: |
| Google Ads, all conversions for the purchase action | $95,861.56 | 1,030 | $231,572.77 | 2.42× |
| Google Ads, standard purchases | $95,861.56 | 1,027 | $226,281.67 | 2.36× |
| Pinterest, 30-day click / 30-day view | $38,066.05 | 597 | $114,945.77 | 3.02× |
| Pinterest, 30-day click / 1-day view | $38,066.05 | 438 | $75,213.26 | 1.98× |
| Pinterest, 30-day click only | $38,066.05 | 400 | $64,485.17 | 1.69× |

[Pinterest](https://help.pinterest.com/en/business/article/reporting-dashboard-overview)
credited 197 checkouts worth $50,460.60 (43.9% of value) to views in the
30/30 report. Shortening the view window to one day removed $39,732.51 of
credit without changing clicks or spend. This is not lost store revenue.

[Google's standard column](https://support.google.com/google-ads/answer/3419678?hl=en)
excluded $5,291.10 (2.3%) relative to all purchase conversions, including one
$5,253.12 impression-attributed sale. Search and search partners accounted for
$208,110.77 (92%) of standard value. **Standard is not click-only:** Google
classified $226,280.54 as unknown by attribution event type and $1.13 as an
engaged view. The platforms' rules are not identical.

We used conversion dates, not ad interaction dates: Google Ads account
`5626118344` (Pacific), `Google Shopping App Purchase`, standard and all
conversion counts and values by conversion date; Pinterest account
`549769668148` (UTC), `TIME_OF_CONVERSION`, total, click and view checkout
counts and values. Google costs came from a separate campaign query to avoid
duplicating spend across conversion actions. Pinterest costs came from the
account report.

The same pattern held through December 21, the last complete day in the
review. On $52,601.58 in year-to-date Pinterest spend, all campaigns combined
returned $162,624.87 in 30/30 credit (3.09×), $111,270.80 with a one-day
view window (2.12×), and $85,872.00 in click credit alone (1.63×).

## What Shopify could corroborate

Neither ad report supplied shared order IDs. For each platform day, we kept
only a **unique** combination of Shopify orders matching the reported purchase
count and original merchandise subtotal to the cent. We used each platform's
time zone, Google's all-purchase column and Pinterest's 30/30 report. For the
orders of at least $100 in those matches:

- Of 150 likely Google orders, 127 had a Google visit in the prior 30 days.
  Of the 150, 105 had `sag_organic`. The visits do not establish paid clicks.
- Of 67 likely Pinterest orders, 22 had a Pinterest visit and 20 had a
  recognizable paid Pinterest visit. A missing visit does not rule out exposure.
- **31 orders worth $17,028.78 appeared in both sets**: 18 Pinterest click
  matches and 13 view matches. Shifting Pinterest dates by one or seven days in
  either direction produced no such overlaps. This is evidence of possible
  shared credit, not a confirmed duplicate amount to subtract or extrapolate.

## Store performance against the 2025 baseline

Pinterest spending started November 15, 2025. January–September compares the
same months before that launch with 2026. The longer comparison includes
Pinterest's partial rollout. Both exclude other platforms from spend.

| Period | Orders | Net merchandise sales | Google cost | Pinterest cost | Sales / combined cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Jan–Sep 2025 | 1,002 | $348,541.80 | $58,241.27 | $0.00 | 5.98× |
| Jan–Sep 2026 | 1,522 | $361,816.67 | $95,861.56 | $38,066.05 | 2.70× |
| Jan 1–Dec 21, 2025 | 1,275 | $422,559.75 | $79,778.85 | $2,325.81 | 5.15× |
| Jan 1–Dec 21, 2026 | 1,963 | $454,525.32 | $114,638.21 | $52,601.58 | 2.72× |

In January–September, sales rose **$13,274.87** while combined spend rose
**$75,686.34**. Orders under $100 accounted for 452 of the 520 additional
orders; price alone doesn't identify a sample. In July–September, sales fell
$34,273.30, including a $46,239.81 decline in sales from orders of $1,000 or
more. Large orders, higher Google spend and the migration from WooCommerce
make this a business comparison, not a controlled Pinterest test.

For Shopify order analysis we used Pacific processing dates and excluded
cancelled, unpaid and native test orders, and the exact `test-order` tag
after trimming and ignoring case. We kept partial payments and refunds.
Store totals use current subtotals after discounts and returns, excluding
shipping and tax. All 1,002 qualifying Jan–Sep 2025 orders were imported
history. Sales divided by two channels' spend is neither profit nor channel ROAS.

## Why the dashboards differed, January 1–December 22, 2026

These dashboard snapshots include a **partial December 22** (Shopify Pacific,
Pinterest UTC). They show the platforms' sales metrics, not the filtered net
merchandise subtotals above.

**Store sales.** In [Shopify Attribution](https://admin.shopify.com/store/5zudxd-i1/growth/attribution),
switching from Marketing traffic ($367.9K, 1,687 orders) to All traffic
($480.6K, 1,983 orders) restored $92,937.36 of Direct and $19,808.41 of
Unattributed traffic. The $112,745.77 gap was a filter difference. It cannot
be assigned to Pinterest. Paid Pinterest stayed at $26,829.87 (320 orders)
under last non-direct click. Separate Pinterest traffic classified as Unknown
($19,080.56, 20 orders) was not assumed paid.

**Campaign sales.** The Pinterest screenshot covered only catalog campaign
`626757012436`, whereas the Shopify channel included multiple campaigns.
Comparing that campaign alone:

| Report | Checkouts or orders | Credited value |
| --- | ---: | ---: |
| Pinterest, 30-day clicks and views | 751 | $156,080.17 |
| Pinterest, clicks only | 509 | $83,636.82 |
| Shopify, any click | 380 | $52,500.19 |
| Shopify, last non-direct click | 300 | $26,307.35 |

Removing $72,443.35 of Pinterest view credit and allowing earlier Shopify
clicks ($26,192.84 more credit) narrows the $129,772.82 gap by 76%.
The remaining **$31,136.63** is unresolved. Any-click credit can overlap
across channels. This comparison does not match individual checkouts.

**Spend.** Pinterest showed $45,798.54 for the campaign (3.41× total,
1.83× click-only), versus $44,628.70 for that campaign and $51,260.64 for
the whole paid channel in Shopify. Use platform cost reports for spend.
A blank Google Ads cost in Shopify does not mean zero spend. Likewise, the
Shopify Facebook & Instagram shop overview is not a campaign delivery report;
the [Meta launch check](../../meta/changes/2026-12-20-advantage-plus-catalog-sales-24h.md)
verified tagged visits separately in Shopify and GA4.

## Did paid Pinterest sample buyers come back for fabric?

From January 1 through the December 22 pull, 211 customers placed 278
qualifying sample orders. Of 1,983 Shopify orders, 1,967 passed the order
filters above. We identified samples by source-product references, tags,
SKUs and legacy sample attributes, excluding showroom pieces.
We required a Pinterest `paidsocial` tag or a Pinterest visit Shopify marked
as an ad, excluding organic tags, within 30 days before the sample order.
We matched subsequent, separate orders by Shopify customer ID across **all**
channels and counted retained fabric lines after discounts and refunds.
Samples, trim, shipping and tax are excluded from the dollar amounts.

| Time since a qualifying sample | Fabric buyers | Later orders | Fabric sales | Of which, same product as sample |
| --- | ---: | ---: | ---: | ---: |
| 30 days | 7 | 14 | $18,680.28 | $6,496.05 |
| 60 days | 11 | 20 | $22,998.21 | $10,813.98 |
| 90 days | 11 | 21 | $23,610.17 | $11,425.94 |

Windows are cumulative; a repeat sample can restart the clock. Each later
order counts once per window. Using only the first qualifying sample yielded
$20,712.35 within 90 days. Among customers with a full 90 days of follow-up
from that first sample, 9 of 134 (6.72%) bought fabric.

Eleven of the 21 later orders ($9,966.87) had no recorded paid Pinterest
visit on the later order. Three customers accounted for 72% of the fabric
revenue. These purchases show why last-click reporting can miss a prior
sample visit. They may already be in platform totals: **do not add them**
to attributed revenue or treat them as proof of new sales caused by the ads.
