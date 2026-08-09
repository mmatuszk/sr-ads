# Sought After Standard Text Asset Rollout

Date: 2026-08-08

Status: applied and verified; Google policy review in progress

## Target

- customer: `5626118344`
- campaign: `Performance Max - Sought After Standard` (`24112621847`)
- asset group: `Sought After Standard` (`6738095995`)
- Final URL: `https://silkresource.com/`

## Applied creative

- 15 enabled headlines
- 5 enabled long headlines
- 5 enabled descriptions
- 1 temporary landscape image: `121751361619` (`P1530131_1.91.JPG`)
- 1 temporary square image: `121751359759` (`P1530131_1.JPG`)
- 1 enabled campaign-level square SR logo: `121485470878`
- 1 enabled campaign-level business name: `121510180563` (`Silkresource`)

The image pair was established advertiser-supplied creative already used by
Performance Max-2 and was included only to satisfy the initial minimum. Both
links were superseded and removed after the approved product-image rollout;
see `2026-08-08-sought-after-standard-product-images.md`. The brand assets
remain enabled.

## Text asset IDs

### Headlines

- `313352367277`: Silk Resource
- `405402626379`: Sought After Designs
- `405231059702`: Hard-to-Find Fabrics
- `405332358856`: Exceptional Designer Fabrics
- `405402564237`: Hand-Picked Designer Textiles
- `405402626382`: 20+ Years of Expertise
- `405231043937`: Premium Fabrics, Fair Prices
- `326664798912`: Statement Patterns
- `405231058052`: Ready-to-Ship Fabrics
- `405402564240`: Expert Fabric Guidance
- `405231058055`: Responsive, Personal Service
- `405402620922`: Designer Drapery Fabrics
- `121752543880`: Designer Upholstery Fabric
- `405231043940`: Know Yardage, Stock & Cost
- `405402626388`: Save Project Geometry

### Long headlines

- `405402624528`: Discover hand-picked designer fabrics, rare patterns, and fine textiles at fair prices
- `405231059705`: Find hard-to-find fabrics with responsive guidance from people who understand your project
- `405402564243`: Shop ready-to-ship designer fabrics with quick fulfillment and careful packaging
- `405332358862`: Plan projects with tools that understand fabric width, repeat, available stock, and cost
- `405231058058`: Save your window or furniture geometry, compare fabrics, and reopen the project later

### Descriptions

- `405231058061`: Exceptional fabrics, fair prices, and responsive help.
- `405402564246`: Explore hand-picked designer textiles and hard-to-find patterns for memorable interiors.
- `405231043943`: Get personal, responsive guidance backed by more than 20 years of fabric expertise.
- `405402620925`: Estimate yardage, inventory, pattern repeat, and cost based on your selected fabric.
- `405231058064`: Save project geometry, compare fabrics, and reuse the downloaded file at a future date.

## Verification

The post-mutation API audit returned:

- asset group status: `ENABLED`
- asset group primary status: `PENDING`
- primary status reason: `ASSET_GROUP_UNDER_REVIEW`
- 27 enabled asset-group links: 25 text and 2 images
- 2 enabled campaign brand links: logo and business name
- all 29 new links with primary status `PENDING`

The campaign currently reports `NOT_ELIGIBLE` while its only asset group is
under review. No copy or policy rejection was reported.

## Implementation note

Google requires a feed-only retail Performance Max asset group to move directly
from zero linked creative to a complete valid asset set. The approved text
assets were therefore created in the account asset library first, then all text,
image, logo, and business-name links were applied in one non-partial bulk
mutation. The group was restored to `ENABLED` immediately after the operation.

The guarded, idempotent implementation is
`../scripts/apply_sought_after_text_assets.py`. It now accepts any verified
landscape and square support and cannot restore the superseded Max-2 pair.
