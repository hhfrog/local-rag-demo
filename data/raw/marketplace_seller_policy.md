# Marketplace Seller Policy

**Policy ID:** MKT-001

**Version:** 1.0

**Last Updated:** 2026-12-01

**Category:** Marketplace

**Applies To:** Orders where the seller of record is an independent seller, not the platform warehouse. The seller id starts with SEL-. Example: SEL-441290.

**Region:** Global. The 14-calendar-day seller window does not become 30 calendar days because the customer's country has a storefront return policy.

## 1. Who Answers

The platform is not the seller of a marketplace order. The seller sets the item condition and packs the goods. The platform provides checkout, the case inbox, and the dispute path in Section 4.

A customer question about a storefront order must not be answered with this policy. Storefront returns use the Return Policy. The similar phrase "14 calendar days" appears in both places for different reasons.

## 2. Seller Return Window

- The customer may ask the seller for a return within 14 calendar days after the delivery scan.
- This window is not the storefront default of 30 calendar days.
- It is not extended by the holiday rule in Return Policy Section 7.
- It is not the ENT-NET30 window of 60 calendar days. Enterprise account codes do not apply to a marketplace seller order.
- The item must be unused and complete unless the seller's own listing promised a different condition, or the case is damage, a missing piece, or the wrong item.
- The seller tells the customer how to send the unit back. A platform RMA code is not issued for an ordinary seller return.

## 3. Money

- An approved seller refund is sent by the seller through the original payment method recorded at checkout.
- The platform service fee, code FEE-SVC, is not refunded as part of an ordinary seller refund.
- FEE-SVC is refunded only when dispute code DSP-PLATFORM-REFUND is approved under Section 4.
- A seller must not charge the 10 percent or 15 percent restocking fees defined in Refund Policy Section 7. Those percentages belong to storefront orders. A seller who deducts a fee must have written that fee in the listing before purchase. If the listing is silent, the seller refunds the item price without a restocking deduction.
- Outbound shipping charged by the seller is refunded when the seller is responsible for the issue. It is not refunded for a change of mind unless the listing said it would be.

## 4. When the Platform Steps In

The platform does not issue a marketplace refund on the first message.

- The seller has 5 business days after the case is opened to reply with a decision.
- If the seller does not reply within those 5 business days, or the reply contradicts this policy, the customer may ask the platform to open DSP-PLATFORM-REFUND.
- DSP-PLATFORM-REFUND, once approved, refunds the item price and FEE-SVC. It does not refund a duty the customer paid directly to customs. Duty deposits the platform collected use DUTY-REF-90 only when Shipping Policy Section 10 also fits.
- DSP-PLATFORM-REFUND is not chargeback code CB-HOLD. A bank dispute still pauses the platform refund so the customer is not paid twice.

## 5. Lost Marketplace Parcels

A marketplace parcel that may be lost still uses the trace rule in Shipping Policy Section 5: the carrier confirms the loss, or tracking is unchanged for more than 15 consecutive business days and the carrier cannot give a reliable update.

The refund decision after that confirmation belongs to the seller under this policy. The platform pays only through an approved DSP-PLATFORM-REFUND. Do not quote the storefront Refund Policy as if the platform warehouse had shipped the goods.

## 6. Damage and the Wrong Item

Damaged, missing, or incorrect marketplace goods are reported within 48 hours after delivery, with the same evidence codes as the damage policy: EV-PHOTO-PACK, EV-PHOTO-ALL, EV-LABEL, or EV-SEAL.

The 48-hour report goes to the seller first. DMG-CONCEAL-7D may be accepted by the seller on the same facts required in the damage policy. If the seller refuses a case that meets those facts, the customer may request DSP-PLATFORM-REFUND after the 5-business-day seller reply period. The platform then reviews the photos. It does not invent a longer report window.
