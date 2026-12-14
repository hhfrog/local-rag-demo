# Cancellation Policy

**Policy ID:** CAN-001

**Version:** 1.0

**Last Updated:** 2026-12-01

**Category:** Cancellation

**Applies To:** One-time storefront orders that have not been accepted by the carrier. Recurring plans follow the Subscription Policy. This document uses "void" and "terminate" for the pre-scan case on purpose. Staff must still apply it when a customer says "cancel."

**Region:** Global. The cutoff is the first carrier acceptance scan, not the customer's local midnight.

## 1. Void before the Carrier Acceptance Scan

A customer may terminate an unshipped order by asking for a void. The void is on time only when the warehouse has not yet handed the parcel to the carrier and no carrier acceptance scan exists.

- The request code is VOID-PRESCAN.
- If payment has not been captured, the void stops the capture. No refund is issued because no funds were taken.
- If payment has been captured and the parcel has no acceptance scan, the seller refunds the captured item price and the captured outbound shipping. The path is Refund Policy Section 3. The seller initiates that refund within 2 business days after the void is approved. Review still follows Refund Policy Section 4.
- A customer message that says "cancel my order" is the same request as VOID-PRESCAN when the scan does not yet exist. Do not reject it for failing to use the word "void."

After the first carrier acceptance scan, VOID-PRESCAN is refused. The customer waits for delivery and then uses the Return Policy if that policy still applies. A shipped order is not voided because tracking is slow.

## 2. Operations Hold CAN-HOLD-24

During a stated promotional event, the warehouse may apply hold code CAN-HOLD-24 for 24 hours after payment capture.

- A VOID-PRESCAN request that arrives during CAN-HOLD-24 is on time if the carrier has still not accepted the parcel.
- CAN-HOLD-24 does not add 24 hours after an acceptance scan.
- CAN-HOLD-24 is not remote-area code EX-4021, and it is not chargeback code CB-HOLD.

## 3. Split Orders

If an order is split, each parcel is judged by its own acceptance scan.

- Units with no acceptance scan may be terminated under Section 1.
- Units that already have an acceptance scan stay in transit. They are not included in the void refund.
- The refund amount covers only the terminated units and the outbound shipping charged for those units. It does not refund shipping for a parcel that is already in transit.

## 4. What This Policy Does Not Do

- It does not shorten or extend a return window.
- It does not cancel a marketplace seller order. Those requests go to the seller under MKT-001. The platform voids a marketplace order only when the seller has not confirmed it and the platform's own payment capture can still be stopped.
- It does not terminate a subscription renewal. Plan codes SUB-MONTHLY-STD and SUB-ANNUAL-ENT are handled only in the Subscription Policy.
- It does not issue a price difference. That is PRICE-MATCH-7D.
