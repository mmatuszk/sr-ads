# Nine reviewed product exclusions — December 3, 2026

## Authorization and scope

The user completed the 30-product Max-2 review (21 Keep, nine Remove), then
explicitly authorized setting `custom.ad_status = exclude` for the nine Remove
products and verifying GMC propagation. Leave the 21 Keep products and Pine
webhooks unchanged. A one-time read-only check of the 21 retained products was
also requested for 30 days later.

The existing general advertising control was authorized, not a new Max-2-only
label. `custom.ad_status` maps natively through Shopify Google & YouTube to GMC
`custom_label_1`; campaigns configured to exclude that value honor it. Both
Max-2 asset groups already have the exclusion gates, so no Ads mutation is
needed. Shopify publication, Pinterest, product status, inventory, price,
segments, cohorts, reasons, campaigns, budgets, and bids are outside this write.

## Applied Shopify changes

At December 3, 2026, 23:00:10 Pacific (`2026-12-04T07:00:10.374955Z`), one
`metafieldsSet` batch set only `custom.ad_status` on the nine products below.
All were previously blank. Compare-digest guards protected the writes. The
mutation returned nine `exclude` values and no user errors. Shopify readback
confirmed all nine; the 21 Keep products' ad-control state was unchanged.

| Product | Shopify product ID |
| --- | --- |
| Fairy Tale Garden silk lampas | `10618259210545` |
| Mythical Flora pillow | `10412988465457` |
| Scalamandre Neoclassical brocade | `10413134479665` |
| Schumacher champagne velvet | `10413059506481` |
| Kravet silk dupioni | `10412829344049` |
| Scalamandre Palladio velvet | `10413174948145` |
| Scalamandre Giacomo 1.25-yard piece | `10413143130417` |
| Vintage Tsukesage silk | `10413051773233` |
| Beacon Hill navy mohair velvet | `10412808077617` |

The helper `google/scripts/apply_max2_review_ad_status.py` is read-only by
default. `--apply` requires exactly the reviewed nine-product Remove set and
21 explicit Keeps, binds evidence and feedback hashes, writes only the status
field, and records the mutation before checking GMC. Repeated `--apply` calls
do not repeat a completed write. `--verify` performs read-only checks.

Evidence scope: `max2-product-spend-20260904-20261202-v1`.
Evidence SHA-256: `72075a7ff930e679032c70a07808e1f84da75fba2a2363f0b6bcb360b79b94df`.
Feedback SHA-256: `01537d25609301db3ff8d8d8415685efe23ab8c2321da85262f2c99c8d4dd06b`.
Private mutation/verification ledger:
`~/sr-ads-runtime/reviews/max2-2026-12-03/ad-status-apply.json`.

## Native propagation verification

Native GMC primary source `10580915723` retains its self-only default rule.
No direct Merchant product writes, supplemental feed fetches, forced syncs,
Pine changes or campaign changes are used. Native delivery is asynchronous.
The ledger retains each processed-offer label and timestamp check. Initial
reads retained old labels; completion must be based on a subsequent read, not
on successful Shopify writes alone.

Final GMC verification passed at **December 3, 2026, 23:01:34 Pacific**
(`2026-12-04T07:01:34.415899Z`): all nine Remove offers processed
`custom_label_1 = exclude`, and all 21 Keep offers retained `active`.
All 30 expected values matched; native primary-only ownership remained intact.
The native mapping delivered the nine changes without any extra sync mutation.

Pine `config/automation.yaml` SHA-256 before/after remained
`7ff93a95d6506bc64e5c952ca91bbda14084fb659a52510f919967b887d0d007`.
Legacy TSV rollback writer/dispatch and the native-label stabilization process
were left unchanged. No metafield definition or controlled choice changed.

## Fixed Keep cohort for January 2 follow-up

These are the approved 21 Keep Shopify product IDs; do not substitute a later
edited review selection:

```text
10628605706545
10413120586033
10413119144241
10412870959409
10589363044657
10412773245233
10412974637361
10413103350065
10413090406705
10580255342897
10413196247345
10413172719921
10617681150257
10638224130353
10412818596145
10412871418161
10412783927601
10412868534577
10412870795569
10617619874097
10412870598961
```

One-time thread follow-up **Recheck retained Max-2 products**, automation ID
`recheck-retained-max-2-products`, scheduled for **January 2, 2027 at 09:00
America/Los_Angeles** (30 days after December 3). It compares December 3–January
1 with the original September 4–December 2 baseline; checks ad performance,
Shopify full/sample sales and later purchases, earlier demand separately, and
remaining inventory value. It is read-only and makes no exclusion changes.
The schedule has one occurrence; the task also instructs stopping after that run.
