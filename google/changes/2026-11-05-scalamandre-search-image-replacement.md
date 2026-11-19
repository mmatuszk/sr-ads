# Scalamandre Search image replacement

Date: 2026-11-05

Status: applied and API-verified

## Requested change

- Campaign: `Scalamandre Search` (`24338924341`)
- Remove campaign `AD_IMAGE` association `428682719748`, which is a Silk
  Resource logo incorrectly used as a regular Search image.
- Retain business-logo association `277161384261`.
- Reuse the eight approved product image assets recorded in
  `../../creative-assets/images/scalamandre-search.md`.
- Keep the campaign paused at `$50/day`.
- Do not change Max-2 or the existing Designs That Inspire associations.

## Safety controls

`../scripts/replace_scalamandre_search_images.py` guards the customer,
campaign identity, paused Search status, unshared `$50` budget, exact bad image
association, business-logo association, and all eight reusable image IDs,
names, dimensions, and types. It validates the nine-operation mutation before
apply and verifies the complete resulting image set afterward.

## Result

The guarded replacement completed successfully on 2026-11-05:

- Google Ads validation-only passed before mutation.
- Nine operations were applied atomically: one association removal and eight
  product-image associations.
- Incorrect `AD_IMAGE` association `428682719748` was removed.
- All eight approved square and landscape product images were verified as
  enabled campaign-level associations.
- Business-logo association `277161384261` remained enabled.
- The source assets remained available to Designs That Inspire; no source
  asset or asset-group association was modified.
- Campaign `24338924341` remained paused at `$50/day`.

A subsequent idempotency check verified the final state without proposing
another mutation.
