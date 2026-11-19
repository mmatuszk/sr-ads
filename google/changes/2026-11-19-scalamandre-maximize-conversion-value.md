# Scalamandre Search: Maximize Conversion Value

Date: 2026-11-19

User authorized changing Search bidding to Maximize Conversion Value.

- Customer: `5626118344`.
- Campaign: `Scalamandre Search` (`24338924341`), Search channel.
- Before: `MAXIMIZE_CONVERSIONS`.
- After: `MAXIMIZE_CONVERSION_VALUE`, no target ROAS.
- Status retained: `ENABLED`.
- Average daily budget retained: $30.

Exact customer, campaign name, ID and channel were guarded before mutation.
Google Ads validation-only passed. One campaign update was applied with only
`maximize_conversion_value.target_roas` in its update mask (zero means no target
ROAS). A subsequent API read verified the bidding strategy, absent target,
unchanged enabled status and unchanged budget.

No device exclusions, keywords, sitelinks, ads, goals or other campaign settings
were mutated. Max-2 and other campaigns were not changed.
