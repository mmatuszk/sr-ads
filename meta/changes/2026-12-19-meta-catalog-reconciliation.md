# Meta catalog reconciliation — 2026-12-19

All 3,524 products published to Facebook & Instagram after the
[December 18 removals](2026-12-18-meta-publication-seed.md) were present in
Meta. The only additional records were 69 hidden items from those removals.
No catalog or publication changes were needed.

## Why the totals differed

[Commerce Manager](https://business.facebook.com/commerce/catalogs/1490344239131787/products/?business_id=573991160886888)
displayed 3,551 products, suggesting 27 extras. Its actual rows contained
3,593 unique content IDs: 35 pages of 100 and 93 on the final page.
The displayed total understated the row count by 42. We did not establish
why Meta reported a different total.

| ID comparison | Count |
| --- | ---: |
| Present in both Shopify publication and Meta | 3,524 |
| Published in Shopify but absent from Meta | 0 |
| Meta only, hidden and previously unpublished | 69 |
| Other Meta-only IDs | 0 |

## How we verified the match

1. Read Shopify publication `333778944305` and compared product IDs with
   the post-removal snapshot. Membership was unchanged. Each published
   product had one variant, so we matched Shopify variant IDs to Meta
   content IDs, not product titles or parent IDs.
2. Collected unique IDs across all 36 pages of **All products** and compared
   both directions. For future checks, read to the end of the final page
   even if the displayed total suggests fewer rows.
3. Matched the 69 Meta-only IDs exactly to the hidden records under
   **Data source: Shopify → Title missing**. Adding condition, availability,
   price and currency mismatch issues to the filter still returned 69.
   Shopify showed valid titles and prices. All 69 parent products matched
   successful removals for `not_on_pinterest` and remained unpublished on
   Facebook & Instagram.

The private product list is outside Git at
`~/sr-ads-runtime/changes/meta-pinterest-seed-2026-12-18/meta-missing-attributes-2026-12-19.md`.
This read-only check verified catalog membership, not ad eligibility or delivery.
See the [ad eligibility and stock check](2026-12-19-meta-ad-eligibility.md)
for the distinction between catalog approval and ad delivery.
