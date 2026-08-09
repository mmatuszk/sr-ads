# Sought After Standard Product Image Rollout

Date: 2026-08-08

Status: applied and API-verified; Google policy review in progress

## Target

- customer: `5626118344`
- campaign: `Performance Max - Sought After Standard` (`24112621847`)
- asset group: `Sought After Standard` (`6738095995`)
- Final URL: `https://silkresource.com/`

## Applied creative

- 6 enabled landscape product images
- 6 enabled square product images
- 5 enabled portrait product images

The set covers Clarence House Les Oiseaux, Scalamandre Tropical Toile, Bali
Breeze Ocean Blue, Jewelled Paisley Tourmaline, Coraggio Gold Velvet, and Old
World Weavers Kamala Taupe. The portrait set omits Jewelled Paisley because its
source resolution was less suitable. Clarence House uses a genuine room and
drapery photograph for its portrait.

The complete product-to-asset mapping is retained in
`../../creative-assets/images/sought-after-standard.md`.

## Replacement sequence

1. Validated all 17 local JPEGs for file size, minimum dimensions, and required
   aspect ratio.
2. Uploaded all 17 as uniquely named Google Ads image assets.
3. Linked all 17 to the asset group and verified every new enabled association.
4. Removed temporary landscape asset `121751361619` and temporary square asset
   `121751359759` only after the new set was live.
5. Verified that no temporary link remained.

## Post-change audit

- 42 enabled asset-group links total
- 25 text links
- 6 landscape image links
- 6 square image links
- 5 portrait image links
- temporary Max-2 links remaining: 0
- asset group status: `ENABLED`
- asset group primary status: `PENDING`
- primary status reason: `ASSET_GROUP_UNDER_REVIEW`

Google had not reported an image rejection at the time of the audit. The
campaign-level primary status can lag while the newly changed asset group is
under review.

## Implementation

The guarded and resumable API implementation is
`../scripts/apply_sought_after_product_images.py`. It uploads or links only
missing approved assets, verifies the new set before removal, and limits
removal to the two explicitly identified temporary asset IDs.
