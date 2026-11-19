# Scalamandre Search calculator sitelinks removed

Date: 2026-11-19

User authorized removal of only the calculator sitelinks from Scalamandre
Search, explicitly preserving Max-2 and account-level sitelinks.

## Applied

Customer `5626118344`, campaign `24338924341` (`Scalamandre Search`):

- Removed campaign association for `405399167922`, Upholstery Fabric Tool,
  `/pages/upholstery-yardage-calculator`.
- Removed campaign association for `405399172287`, Drapery Fabric Calculator,
  `/pages/drapery-yardage-calculator`.

The underlying reusable assets were not deleted. Validation-only passed before
two CampaignAsset association removals were applied through the Ads API.

## Verification

Before/after comparisons verified that:

- Only the two intended campaign associations were removed.
- Four product-collection sitelinks remain enabled: Scalamandre Wallcovering,
  Scalamandre Pillows, Scalamandre Fabric, and All Scalamandre.
- Max-2's campaign-level sitelink associations and statuses are unchanged.
- Account-level sitelink associations and statuses are unchanged.
- Scalamandre Search campaign status is unchanged.

No budget, bidding, keywords, ads, or other campaign settings were mutated.
