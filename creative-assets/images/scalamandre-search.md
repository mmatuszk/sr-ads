# Scalamandre Search image candidates

Status: eight image associations enabled; campaign now enabled at $30/day

Reviewed: 2026-11-05

Image associations rechecked on 2026-11-19. Deployment guardrails and inventory
counts below are historical, not current inventory assertions. Current campaign
state: `google/changes/2026-11-19-scalamandre-search-current-setup.md`.

## Scope

Replace the incorrectly associated Silk Resource logo image in Search campaign
`Scalamandre Search` (`24338924341`) with product-relevant image assets.

The shortlist reuses catalog photography and approved crops prepared for the
Designs That Inspire campaign. Live Shopify verification on 2026-11-05
confirmed that all four products are active, in stock, and members of both the
`scalamandre` and `scalamandre-fabric` collections.

## Recommended set

| Product | Shopify ID | Inventory | Visual role | Landscape asset | Square asset |
| --- | ---: | ---: | --- | ---: | ---: |
| [Midnight Blue Strie Amboise Velvet](https://silkresource.com/products/scalamandre-strie-amboise-midnight-blue-thick-lush-msrp124-yd) | `10412859064625` | 21 | Deep-blue texture and material depth | `406627814684` | `406627814690` |
| [Manon Tropical Floral](https://silkresource.com/products/bty-scalamandre-manon-multi-yellow-green-red-pink-blue-wild-tropical-floral-msrp244-y-copy) | `10412867649841` | 65 | Bright, energetic multicolor floral | `406802498226` | `406627814696` |
| [Sultanabad Fonthill Turkish Print](https://silkresource.com/products/scalamandre-sultanabad-fonthill-black-turkish-print-blue-old-world-weavers-msrp204-y) | `10412862669105` | 47 | Historical pattern with saturated color | `406802498223` | `406802520435` |
| [Sikandra Hand Crewel Sheer](https://silkresource.com/products/scalamandre-sikandra-crewel-sheer-ivory-multi-wool-hand-crewel-old-world-weavers-msrp770-y) | `10412856213809` | 15 | Light neutral embroidery and tactile contrast | `406726208416` | `406726208428` |

Each existing landscape asset is 1200×628 and each square asset is 1200×1200.
The photography contains no added text, pricing, borders, or logo overlays.

## Selection rationale

Together the four products provide a balanced small-placement set:

- one dark solid texture;
- one bright floral;
- one intricate historical print;
- one light neutral embroidered textile.

The crops keep the fabric centered and remain readable at Search-ad sizes.
Using both aspect ratios for each product gives Google eight eligible image
assets while preserving four distinct visual concepts.

## Alternate

[Paradise Horizon Blue Jacobean Print](https://silkresource.com/products/scalamandre-paradise-horizon-blue-white-large-jacobean-print-fr)
has strong reviewed crops, but live Shopify verification found it outside the
`scalamandre` and `scalamandre-fabric` collections. Do not use it for this
campaign until its collection assignment is reviewed.

## Deployment guardrails

- Remove only campaign image association `428682719748`; retain business-logo
  association `277161384261`.
- Reuse the eight asset IDs above rather than uploading duplicate files.
- Validate the campaign remains paused before and after mutation.
- Verify all eight associations and preserve the `$50` daily budget.
- Do not change Max-2 or the Designs That Inspire asset-group associations.

## Deployment result

The guarded deployment completed on 2026-11-05. All eight product image assets
above are enabled as campaign-level `AD_IMAGE` associations. Incorrect logo
image association `428682719748` was removed, while business-logo association
`277161384261` was retained. The campaign remained paused at `$50/day`.
