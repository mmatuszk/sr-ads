# Scalamandre Search sample-copy replacement

Date: 2026-11-19

User requested replacement of the sample headline and description.

- Headline: `Fabric Samples Available` -> `Shop Fabric for Your Project`.
- Description: `Order fabric samples and get personal guidance backed by 20+
  years of textile expertise.` -> `Shop Scalamandré fabric for drapery and
  upholstery, with fair prices and expert guidance.`

The description was shortened to meet Google's 90-character limit; the
headline is within 30 characters. All other 14 headlines, three descriptions,
pinning, paths, final URLs, mobile URLs, and tracking settings were copied.

Customer `5626118344`; campaign `24338924341`; ad group `202466435242`.
Validation-only passed before an atomic new-ad creation and old-ad pause.
New RSA `832192637210` is enabled; prior RSA `830597632266` is paused and
retained for rollback. API readback verified expected text and final URLs,
the single enabled replacement, and paused old ad. New copy is subject to
Google policy review; enabled does not itself mean approved or serving.

No campaign settings, callouts, sitelinks, other campaigns or Shopify records
were changed. Reusable script: `../scripts/replace_scalamandre_sample_copy.py`,
validation-only by default, requires `--apply` to mutate and guards the exact
prior ad. It intentionally refuses to reapply after replacement.
