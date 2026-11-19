# Scalamandre Search assets and budget

Date: 2026-11-05

Status: applied and API-verified

## Requested change

- Campaign: `Scalamandre Search` (`24338924341`)
- Keep campaign paused.
- Set the unshared daily budget to `$50`.
- Add six campaign-level sitelinks, six callouts, and two structured snippets.
- Reuse the two approved calculator sitelinks where their full signatures match.
- Do not change Max-2 or any account-level assets.

Canonical copy is recorded in:

- `../../creative-assets/copy/scalamandre-search.md`
- `../../creative-assets/sitelinks/scalamandre-search.md`

## Safety controls

`../scripts/deploy_scalamandre_search_assets.py` requires the exact customer,
campaign, asset counts, and `$50` budget as explicit apply confirmations. It
guards the campaign identity, paused status, Search channel, and unshared
budget; runs Google Ads validation-only first; applies the assets and budget in
one mutate request; and verifies the resulting associations, budget, and paused
status afterward.

## Result

The guarded deployment completed successfully on 2026-11-05:

- Google Ads validation-only passed before mutation.
- `27` operations were applied atomically.
- The unshared daily budget changed from `$100` to `$50`.
- Six sitelinks, six callouts, and two structured snippets were verified as
  enabled campaign-level associations.
- Calculator assets `405399167922` and `405399172287` were reused and remained
  approved.
- The twelve newly created assets entered Google's normal policy-review state
  with initial approval status `UNSPECIFIED`.
- A second idempotency run verified the complete asset set and `$50` budget
  without proposing another mutation.
- Campaign `24338924341` remained `PAUSED` and was not launched.

No Max-2 or account-level assets were changed.

## Created asset IDs

### Sitelinks

- `436788382575`: All Scalamandré
- `436786405419`: Scalamandré Fabric
- `436601851964`: Scalamandré Wallcovering
- `436602068765`: Scalamandré Pillows

### Callouts

- `436788428775`: Hard-to-Find Fabrics
- `436602068774`: Fair Prices
- `436788382581`: Fabric Samples Available
- `436602068780`: Free Shipping Over $499
- `436602068783`: 20+ Years of Expertise
- `436788382584`: Personal Fabric Guidance

### Structured snippets

- `436602068789`: Types
- `436711561393`: Styles
