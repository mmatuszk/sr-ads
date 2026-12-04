# Historical Pinterest ROAS without the 15 removed products

September 4–December 2, 2026, inclusive: 90 UTC days, full Pinterest ad account.

| Scenario | Ad spend | Pinterest-attributed checkout revenue | ROAS |
| --- | ---: | ---: | ---: |
| Actual account totals | $15,820.35 | $51,639.60 | 3.26× |
| The 15 removed products | $3,403.55 | $667.87 | 0.20× |
| Historical totals without those 15 | $12,416.80 | $50,971.73 | 4.11× |

The removed cohort represented **21.5% of account spend** and **1.3% of
attributed revenue**. Subtracting its recorded spend and value increases the
calculated historical ROAS by **25.8%**. Within the catalog campaign alone,
the cohort consumed 26.9% of $12,638.19 spend; that narrower denominator is not
used for the account comparison above.

This is **historical subtraction**, not measured post-change performance,
causal lift, profit, or a forecast. It holds remaining results constant and
assumes the removed spend and attributed value disappear. Budget reallocation,
overlapping buyer journeys, auction effects, attribution and delayed purchases
can change actual outcomes. Shopify all-channel revenue is not used here.

## Evidence and calculation

Account totals use the retained December 3 campaign-day export:
`pinterest/investigations/2026-12-03-lifetime-roas/TIME_OF_CONVERSION.json`.
All 90 dates are present, with unique campaign/date keys across three campaigns.
Spend also matches the ad-action-date series exactly. Reporting uses conversion
event dates, UTC, 30-day click / 30-day view / 30-day engagement attribution.

The cohort is the fifteen successful subjects in the private
`channel-unpublish-applied.json` audit. Their spend and value come from the
verified Campaign Manager cohort, not the incomplete API item extracts.
Product figures have displayed-cent precision. Account source spend is
$15,820.353596; checkout value is $51,639.60. Ratios use unrounded inputs.

```text
Remaining spend = 15,820.353596 − 3,403.55 = 12,416.803596
Remaining value = 51,639.60 − 667.87 = 50,971.73
Actual ROAS = 51,639.60 / 15,820.353596 = 3.26412426
Reconstructed ROAS = 50,971.73 / 12,416.803596 = 4.10506050
Relative change = (4.10506050 / 3.26412426 − 1) × 100 = 25.763%
```

Reproducer: `pinterest/scripts/update_review_roas_comparison.py`. It reads the
original evidence and application audit, writes ignored aggregate JSON, and
updates the existing local report snapshot. No external reads or writes.
The authored HTML body in `pinterest/review-report/` includes the comparison
and reflects the applied fifteen removals and two retained products.

See [the publication change record](../../changes/2026-12-03-reviewed-product-channel-unpublish.md).
The January 2, 2027 recheck will assess actual future performance; this
historical calculation does not replace it.
