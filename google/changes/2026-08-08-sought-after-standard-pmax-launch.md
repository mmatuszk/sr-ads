# Sought After Standard Performance Max Launch

Date: 2026-08-08

## Scope

Enable the dedicated `Performance Max - Sought After Standard` campaign and
its sole asset group as an explicitly approved feed-backed launch.

## Live changes

| Resource | ID | Before | After |
| --- | ---: | --- | --- |
| Campaign: `Performance Max - Sought After Standard` | `24112621847` | Paused | Enabled |
| Asset group: `Sought After Standard` | `6738095995` | Paused | Enabled |

The configured campaign budget remained `$40/day`; Maximize Conversion Value
with an `80%` target ROAS remained unchanged. The existing five-node listing
filter tree remained in place.

## Launch decision

The asset group had no explicitly linked creative assets or audience signals at
launch. The operator explicitly approved a feed-backed launch after comparing
the configuration with Performance Max-13 and clarifying that Max-13's current
text assets were added after it had already been operating.

## Verification

- Google Ads API validation passed for both status operations before mutation.
- The API accepted both live operations.
- The campaign verified as `ENABLED` at `$40/day`.
- The asset group verified as `ENABLED` and entered
  `PENDING / ASSET_GROUP_UNDER_REVIEW` immediately after launch.
- The campaign's derived primary-status reason initially retained the stale
  `ASSET_GROUPS_PAUSED` reason; this is expected to refresh asynchronously after
  the asset-group review state propagates.
