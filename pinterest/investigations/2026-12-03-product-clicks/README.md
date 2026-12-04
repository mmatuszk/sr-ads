# Pinterest 90-day high-spend catalog review

Period: September 4–December 2, 2026, inclusive (90 complete UTC days).
Reviewed December 3, 2026. No products, advertising settings, or exclusions changed.

## Verified result

The workbook reviews 23 visible catalog items with at least $100 of combined
prospecting and retargeting spend in the Catalog sales campaign `626757012436`.
Source groups: `4260609542466` (prospecting) and `4260609542467` (retargeting).
Separate experimental campaigns are outside this catalog-campaign report.

| Group | Items | Ad spend | Attributed checkout value |
| --- | ---: | ---: | ---: |
| No attributed purchases | 4 | $600.17 | $0.00 |
| Purchases, but value below ad cost | 13 | $3,075.62 | $734.75 |
| Value covers ad cost | 6 | $1,264.67 | $14,137.33 |
| Total review cohort | 23 | $4,940.46 | $14,872.08 |

The 17 below-cost items together spent $3,675.79 for $734.75 of attributed value
(0.20x). Covering ad cost is not a margin or profitability test. Positive-return
items remain in the workbook rather than silently dropping successful high
spenders from the comparison.

## Source and scope

The authoritative figures for this workbook were captured from visible Pinterest
Campaign Manager product tables, using 30-day click / 30-day view attribution,
conversion-event dates and UTC reporting. These are platform-attributed
checkouts and value, including samples, not reconciled Shopify sales, units sold,
incremental revenue, or profit.

Inspected all 100 highest-spend visible items separately for each catalog ad group.
Every $100+ review item appeared in both lists, so both spend and outcome sides
are observed. The prospecting list ended at $18.75; the retargeting list ended at
$3.53, and the maximum retargeting spend was $25.67. No item absent from the
prospecting top 100 could reach $100 even with the maximum retargeting spend.
Among prospecting items without a retargeting top-100 match, none could reach
$100 with an additional $3.53. This establishes the threshold cohort within the
visible item reports, not a full historical export of every catalog item.

`verified-ui-cohort.json` retains the observed per-group figures. Independent sums
from the browser capture matched the prepared workbook's 23 items, $4,940.46
spend, $14,872.08 value and 46 reported checkouts. Source values have Pinterest's
displayed cents precision. Product URLs were matched by exact Pinterest item ID
to returned catalog metadata; all 23 storefront URLs are distinct.

The optional earlier columns cover September 4–November 2, prospecting only,
also on conversion-event dates. They are not a mature ad-click cohort or a
combined-ad-group comparison. `n.a.` means an item was not in that earlier
top-100 capture, not that its earlier spend or sales were zero.

## API reporting issue — do not use incomplete extracts

The API's PRODUCT_ITEM reports limit each request to fewer than 31 days, so three
30-day chunks were requested. The October 4–November 2 TOTAL-granularity extract
did not reconcile: it returned $743.21 of item spend versus $4,202.45 in the
catalog campaign and $6,005.50 for the account. Retargeting item spend reconciled
to its group ($556.39), but prospecting item spend was only $186.82 versus its
$3,646.05 group total. For the same named items, Campaign Manager showed higher
spend than the API extract. This is not explained by conversion date settings,
which do not change spend.

The first historical chunk and a diagnostic DAY-granularity request each exceeded
the ten-minute client wait; two TOTAL chunks downloaded. Root cause is unresolved.
`chunk2.json` and `chunk3.json` are retained as diagnostic evidence and for product
URL metadata only. Their performance metrics were not used in the workbook.
No unobserved ad cost was allocated proportionally to products.

## Before any exclusion

Review the named products and match all relevant Shopify purchases, including
later full-product orders and sample-to-purchase paths. The Pinterest-only flags
are review prompts, not exclusion approvals. Recent purchases and long-tail
orders outside this reporting or attribution window may change the decision.

## Shopify follow-up — December 3

Read-only reconciliation of the 17 below-cost items against Pine's completed
commerce snapshot `commerce-20261203T164636Z-8e8cb487` and catalog snapshot
`catalog-20261203T083349Z-4bd7ec52`. Exact Pinterest variant IDs resolved to 17
distinct Shopify parents; every current handle matched the reported URL. Native
`sample.source_product` and exact legacy sample attributes linked sample lines.
The orders-core and refund-supplement SHA-256 hashes matched their manifest.

September 4–December 2 UTC: $1,427.48 full-product merchandise revenue and
$140.73 sample revenue, compared with $3,675.79 Pinterest spend. Three products
had full-product sales: Maison d'Hermine ($279.56, four orders), Etruscan Blue
lampas ($337.98, one order), and Fasianella plaid ($809.94, one order). Lampas
had an observed same-customer, same-product sample-to-purchase interval of 16
days. Retain Lampas and Fasianella under the generous all-channel purchase
criterion; Maison requires judgment because demand exists but all sales remain
below ad cost. This is not Pinterest-attributed ROAS or a profitability result.

Six products had full-product sales somewhere in 2026; 11 had none. Among the
14 without full-product sales in the review window, Le Chantily, Rubans Fleury,
and Moulin Persimmons had earlier-2026 full-product purchases. Earlier revenue
is context only, not credited against this window's advertising. No matched
purchases occurred after December 2 through the backup start at December 3,
16:46 UTC. This is less than one day of follow-up, not a mature 60-day tail.

Excludes native test orders, exact case-insensitive `test-order` tags, cancelled
and unpaid orders. Refund quantities and merchandise subtotals are removed;
line net revenue is reconciled to each current order subtotal. Shipping/tax are
excluded. Seven custom sample lines storewide could not be mapped reliably,
including unspecified samples, so complete sample coverage cannot be claimed.
Customer/order-level evidence stays under ignored `.local-sensitive-backup/`;
only product aggregates are embedded in the HTML. No account changes or exclusions.

Reproducer: `pinterest/scripts/reconcile_review_shopify.py` (read-only SSH reads;
cached inputs on repeat runs). Aggregate output:
`outputs/pinterest-product-review-2026-12-03/shopify-reconciliation.json`.
The existing linked HTML report now contains both the original Pinterest review
and Shopify follow-up; the earlier XLSX remains the original Pinterest snapshot.

## Workbook and checks

Output: `sr-ads/outputs/pinterest-product-review-2026-12-03/pinterest-product-spend-review.xlsx`.
The builder uses the bundled Artifact Tool runtime; two sheets contain the ranked
review and the 46 observed per-ad-group input rows. ROAS and review flags are
formulas. Recalculated, inspected, scanned for formula errors (none found), and
rendered the main, detail and input views. Exported ID cells retain their full
text values. No native Excel application interaction or deployment was performed.
