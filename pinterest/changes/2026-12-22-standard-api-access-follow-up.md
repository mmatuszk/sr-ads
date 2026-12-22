# Pinterest Standard API access request and follow-up — December 22, 2026

**Trial access active; Standard upgrade pending.** On December 22,
[Pinterest Developers → My apps](https://developers.pinterest.com/apps/)
showed both statuses for [Silk Resource Ads Automation](https://developers.pinterest.com/apps/1599227/)
(app ID `1599227`). Pinterest has not confirmed approval or a decision date.

## Why we requested Standard access

The team wants to publish approved product video Pins to Silk Resource's
own boards, each linking to the corresponding Shopify product. In the
Butterfly Lovers Silk Lampas pilot (SKU `1811`), Pinterest processed the
video but blocked Pin creation on the secret test board with an HTTP 403
access-tier error. A successful upload or Trial API call does not establish
permission to publish.

## Request history

All dates are in 2026, Pacific time.

| Date | Event |
| --- | --- |
| Aug 9 | Pinterest approved Trial access. |
| Nov 28 | We submitted the first Standard access request and demo. |
| Dec 3 | We asked Pinterest account manager Manica Serafin to check the review status. |
| Dec 4 | Pinterest declined the first request. Its notice listed a missing integration demo or incomplete OAuth flow as common reasons, without identifying a specific defect in our submission. |
| Dec 7 | Manica sent a screenshot in the follow-up thread. |
| Dec 13 | We resubmitted with a live demo showing Pinterest OAuth consent, the callback and a successful read-only board check (`GET /v5/boards`) under Trial access. Pinterest acknowledged the new request as under review. |
| Dec 14 | Manica agreed to check with the developer review team. |
| Dec 22 | After confirming the upgrade was still pending, we replied in the same email thread to ask when to expect a decision and whether the team needed anything else. |

## Next check

A one-time, read-only check is scheduled for **December 29 at 10:16 AM Pacific**:

1. Verify the current access tier and upgrade status in My apps.
2. Check Gmail for Pinterest's decision and any reply from Manica since
   December 22. Check “Follow-up on Silk Resource’s Pinterest Standard API
   access request” and any separate replies.
3. Report the status, any requested action and any timeline. If a source
   requires verification, stop there and flag what remains unverified.

The check does not authorize sending another email, resubmitting the
application, publishing a Pin or changing any account settings.
