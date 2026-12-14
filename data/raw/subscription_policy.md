# Subscription Policy

**Policy ID:** SUB-001

**Version:** 1.0

**Last Updated:** 2026-12-01

**Category:** Subscription

**Applies To:** Recurring plans billed by the platform. One-time goods use Cancellation Policy CAN-001. Account code ENT-NET30 is a wholesale return window, not a subscription plan.

**Region:** Global. Plan length is set by the plan code, not by the shipping country.

## 1. Plan Codes

Only these plan codes are sold.

- SUB-MONTHLY-STD: one calendar month, renewing until the customer stops it.
- SUB-ANNUAL-ENT: one year, paid in advance. The letters ENT in this code do not mean account code ENT-NET30.

No other code receives a subscription refund.

## 2. Stopping a Monthly Renewal

The customer may stop SUB-MONTHLY-STD by asking at least 24 hours before the next renewal timestamp shown in the account.

- A request that arrives inside those 24 hours does not stop the charge that is about to run.
- The current month is not refunded in part. Service continues until the paid month ends.
- A message that says "cancel my membership" is valid for this section. The customer does not need the word "terminate."
- VOID-PRESCAN is not used here. That code belongs to an unshipped one-time order.

## 3. Annual Plan Refunds

SUB-ANNUAL-ENT has two stages. Count calendar days from the initial purchase or from the latest renewal charge, whichever event the customer is disputing.

- Within 60 calendar days: the customer may terminate the plan for a full refund of that annual charge. This is not the ENT-NET30 return window, and no 15 percent restocking fee is taken.
- After day 60: the customer may still terminate future access, but the refund is prorated. Unused whole months are the months that have not started. The formula is: refund = annual fee × (unused whole months / 12) − (annual fee / 12). The subtracted term is a one-month termination charge. It is not a restocking fee.
- If the formula result is zero or negative, the refund is zero. The seller does not bill an extra amount beyond the fee already paid.
- Example: an annual fee of 120 USD, terminated when 5 whole months are unused. Refund = 120 × (5 / 12) − (120 / 12) = 50 − 10 = 40 USD. Do not quote this example for a different fee or a different number of months.
- The money is sent under Refund Policy Section 3 and Section 4. This policy only decides the amount.

## 4. Failed Renewal Retries SUB-RETRY-3

If a renewal charge fails, the platform retries it up to 3 times across 7 calendar days. Code SUB-RETRY-3 marks that interval.

- During SUB-RETRY-3 the plan stays active.
- A termination request received during SUB-RETRY-3 stops further retries.
- SUB-RETRY-3 does not refund the last charge that succeeded.
- The 7 calendar days in this code are not DMG-CONCEAL-7D and are not PRICE-MATCH-7D.

## 5. Goods Shipped because of a Plan

Some plans include a physical welcome unit.

- The welcome unit, once delivered, follows the Return Policy for its category. Terminating the plan does not by itself create a return right.
- An unshipped welcome unit with no carrier acceptance scan may be included in a VOID-PRESCAN under Cancellation Policy CAN-001.
- A welcome unit is not covered by EU-GUAR-24 or STD-WTY-12 unless the warranty policy's own conditions are met.
