# Pinterest tablecloth removal — December 4, 2026

The user authorized removing all tablecloths from Pinterest. Applied through
Shopify's Pinterest publication only (`gid://shopify/Publication/284533653809`),
using `publishableUnpublish`. No product deletion, ad-status label, campaign,
budget, inventory, price, or other-channel publication changes were requested.

Live search covered product type Tablecloths and tablecloth/table cloth/table-cloth
title variants. Candidates were checked against those title terms or exact
Shopify/SR tablecloth classification. The 46 matched products included samples
already unpublished and one mixed pillows-and-tablecloth bundle, which was
included because it explicitly contains a tablecloth. Napkins, aprons and
kitchen towels were not removed merely because they share a collection.

Result: **21 newly unpublished**, **25 already unpublished**, zero failures.
Readback confirmed every matched product is off the Pinterest publication and
all other observed publication values, product lifecycle status, title, handle,
product type and legacy Pinterest metafield stayed unchanged. No legacy
`publishing.pinterest=true` republishing conflict was found among the published
targets. Pinterest-side catalog processing may lag the Shopify channel update.

Verification completed December 4 at 20:30:26 Pacific
(`2026-12-05T04:30:26.906141Z`). Private before/after and per-product results:
`~/sr-ads-runtime/changes/pinterest-tablecloths-2026-12-04/applied.json`.

Reproducer: `pinterest/scripts/unpublish_tablecloths.py` is read-only by default;
`--apply` writes only the resolved Pinterest publication and then verifies all
observed channels. A future run must not be treated as standing authorization
to unpublish newly added products.

Newly unpublished Shopify product IDs:

```text
10880413303089
10894514389297
10903331602737
10917492064561
10989138706737
10996453900593
11010222063921
11010222096689
11010222162225
11010222227761
11010222260529
11010222358833
11010222391601
11010222457137
11010222489905
11010222555441
11010222588209
11010222620977
11010222653745
11010222752049
11010222883121
```
