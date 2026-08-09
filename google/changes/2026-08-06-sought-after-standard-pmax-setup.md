# Sought After Standard Performance Max Setup

Date: 2026-08-06

## Scope

Create a dedicated, paused Performance Max campaign for products labeled
`custom_label_0 = sought_after_standard`, preserve the global Google ad-control
exclusion, and shift `$40/day` of configured budget from Max-2.

## Live changes

| Setting | Before | After |
| --- | ---: | ---: |
| Performance Max-2 daily budget | `$265` | `$225` |
| New campaign daily budget | — | `$40` |
| Total configured daily budget across these two allocations | `$265` | `$265` |

New resources:

- campaign: `Performance Max - Sought After Standard` (`24112621847`)
- campaign status: paused
- campaign budget: `15770146706`, `$40/day`, not shared
- bidding: Maximize Conversion Value with target ROAS `0.8` (`80%`)
- Merchant Center account: `524184721`
- asset group: `Sought After Standard` (`6738095995`), paused
- final URL: `https://silkresource.com/store/`
- targeting: United States and English

## Product selection

The five-node retail listing-group tree implements:

1. include `custom_label_0 = sought_after_standard`;
2. within that branch, exclude `custom_label_1 = exclude`;
3. exclude every other `custom_label_0` value, including blank.

The labeled products remain eligible in Max-2 and Max-13. This campaign is not
an exclusive experiment.

## Deferred launch work

The campaign and asset group remain paused. Before launch:

1. copy and review creative assets;
2. copy and review audience signals;
3. confirm the final eligible product count in Google Ads;
4. enable the asset group and campaign only after review.

## Verification

The complete 11-operation request passed Google Ads API validation before
submission. After submission, live reads confirmed:

- Max-2 budget is `$225/day`;
- the new campaign is paused at `$40/day` and `80%` target ROAS;
- the new budget is not shared;
- the Merchant Center ID is correct;
- the asset group is paused with the expected final URL;
- U.S. and English criteria exist;
- all five listing-group nodes exist with the expected label branches.
