# Reviewed product removal from Pinterest channel

User approved retaining Etruscan Blue silk lampas and Scalamandre Fasianella
plaid silk, unpublishing the other 15 reviewed products from Shopify's Pinterest
channel, and a performance recheck in 30 days. No budget/campaign changes approved.

## Applied and verified

- Pinterest publication: `gid://shopify/Publication/284533653809`.
- Fifteen products were published before; all fifteen returned successful
  `publishableUnpublish` results and verified unpublished afterward.
- Retained products `10412741755185` (Lampas) and `10582027764017` (Fasianella)
  remained published to Pinterest. Their local feedback changed to Keep;
  the other fifteen remain Remove. Original analysis evidence was preserved.
- Google & YouTube, Online Store, Point of Sale and Shop publication states,
  product lifecycle status and legacy Pinterest publication metadata were
  unchanged for all 17. No legacy `publishing.pinterest=true` conflicted with
  the approved removals. No products, SKUs, inventory or prices were deleted.
- This changes the Shopify source channel publication; it is not confirmation
  that Pinterest's downstream catalog has already finished synchronizing.

Reproducer: `pinterest/scripts/apply_review_channel_unpublish.py`, default dry
run; explicit `--apply` required. It validates the exact reviewed cohort,
product handles, publication identity and legacy republishing conflicts, records
each outcome independently, then verifies the result and untouched channels.

Private audit and rollback inputs (original publication states) are in
`~/sr-ads-runtime/reviews/pinterest-2026-12-03/channel-unpublish-applied.json`.
Republishing any removed item would require a separately approved change.

## Follow-up

The [historical ROAS comparison](../investigations/2026-12-03-product-clicks/exclusion-roas-comparison.md)
records the 90-day account-level subtraction: actual 3.26× versus 4.11× without
the removed cohort (25.8% higher historical ratio). The cohort consumed 21.5%
of spend and contributed 1.3% of attributed revenue. This is not observed
post-removal performance or a forecast of budget reallocation. The linked HTML
report now includes the comparison and its qualifications.

One-time Codex heartbeat `recheck-two-retained-pinterest-products` scheduled for
January 2, 2027 at 09:00 America/Los_Angeles. It will review the latest 30 complete
reporting days for the two retained products, compare the original baseline,
and separately assess Shopify samples and later purchases. Read-only: no
automatic exclusions, publication changes, budgets or credential changes.
