# Sought After Standard Final URL

Date: 2026-08-08

## Scope

Update the Google Ads asset-group Final URL for the enabled
`Performance Max - Sought After Standard` campaign.

## Live change

| Resource | ID | Before | After |
| --- | ---: | --- | --- |
| Asset group: `Sought After Standard` | `6738095995` | `https://silkresource.com/store/` | `https://silkresource.com/` |

The campaign status, asset-group status, `$40/day` budget, `80%` target ROAS,
Merchant Center account, and product-listing filters were not changed.

## Verification

- Google Ads API validation passed before mutation.
- The API accepted the single asset-group update.
- A live read verified `final_urls = ["https://silkresource.com/"]`.
- The asset group remained enabled and
  `PENDING / ASSET_GROUP_UNDER_REVIEW` after the update.
- The creation script default was updated to match the live URL.
