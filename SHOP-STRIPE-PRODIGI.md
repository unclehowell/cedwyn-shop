# Cedwyn NFT merchandise — Stripe + Prodigi

Owner instruction: 21 December 2026. Repository: `unclehowell/cedwyn-shop`. Canonical route: `https://bucklerfamily.estate/shop/`.

## Current implementation

- Existing Cloudflare Pages project: `bucklerfamily-shop`. Production retains the existing `cedwyn-shop-orders` KV namespace; preview now has its own `cedwyn-shop-orders-preview` namespace so test orders cannot mix with production.
- Existing open PR #16 is a separate request-to-order implementation. Its branch is not modified.
- The authoritative Flower Gallery catalogue contains 134 artwork records with stable `NFA-####` IDs. The merchandise preview reads that source directly; it does not duplicate the Gallery data.
- The new preview supports six intended families: mugs, T-shirts, wall prints, placemats, stationery/notebooks and cushions.
- Product families remain drafts: no supplier SKU, mockup, price, checkout or fulfilment promise is fabricated.

## Provider choice

Prodigi is the proposed single print partner because its published catalogue covers the requested combination of drinkware, apparel, wall art, kitchen/dining placemats, stationery and cushions. Its Print API supports catalogue lookups, artwork upload/import and validation, product mockups, delivered-cost quotes, order creation and tracking.

Use Prodigi API v5. Sandbox keys begin with `sandbox_`; live keys begin with `live_`. Both use `https://api.prodigi.com/v5`. Prodigi supports draft-first order creation and idempotency. Its API v5 does not currently offer webhook subscriptions; order status must use callbacks where configured and/or scheduled polling.

Official references:
- https://www.prodigi.com/print-api/
- https://www.prodigi.com/print-api/docs/
- https://www.prodigi.com/faq/print-api/
- https://www.prodigi.com/products/home-and-living/kitchen-and-dining/
- https://www.prodigi.com/products/home-and-living/cushions-and-pillows/
- https://www.prodigi.com/products/home-and-living/drinkware/
- https://www.prodigi.com/products/mens-clothing/
- https://www.prodigi.com/products/cards-and-stationery/

## Intended order flow

1. Browser sends only stable product IDs, variants, quantities, destination and selected artwork IDs.
2. Server resolves product IDs and SKUs from the private catalogue; it never trusts browser-supplied prices, taxes or shipping.
3. Server obtains a current Prodigi quote for products, destination, shipping and tax.
4. Server creates a Stripe Checkout Session with the quoted total, order reference and metadata.
5. A Stripe webhook verifies the raw request body, signature, event ID, amount, currency and order reference, then records the event idempotently.
6. Only after verified payment does the fulfilment worker create a Prodigi draft, attach the exact artwork assets, validate it and submit it once with a stable idempotency key.
7. Supplier failures enter a protected manual-review state; they must not silently lose a paid order or create duplicate fulfilment.
8. Order records track Stripe payment state, Prodigi order ID/status, shipment tracking, refunds, disputes and audit events.

## Secret configuration — never commit values

Cloudflare Pages production secrets:
- `STRIPE_SECRET_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `PRODIGI_API_KEY` (live_ key only for production)
- `SHOP_LIVE_ENABLED` (false until all release gates pass)

Preview uses Stripe test credentials and a Prodigi sandbox_ key. Keep preview order storage isolated from production. Never put API keys, customer addresses or payment data in GitHub, public JSON, source maps or logs.

## Release gates

Paid checkout and live fulfilment stay disabled until:
1. Stripe account is connected and the legal account holder/merchant details are confirmed.
2. Prodigi account and sandbox key are available; SKUs, variants, print areas, artwork resolution and mockups are validated.
3. Each artwork has documented commercial reproduction authority. NFT ownership or Gallery display alone is not treated as a merchandise licence.
4. Seller identity, contact details, VAT/tax responsibilities, privacy notice, delivery, cancellation and returns terms are accurate.
5. Supplier quotes, shipping/tax and retail prices are configured. No supplier or retail prices are invented.
6. Stripe test checkout, signature verification, webhook replay, amount mismatch, failed fulfilment, duplicate webhook, refund/dispute and mobile accessibility tests pass.
7. Preview is inspected and production configuration is separately authorised.

## MCP / agent operations

A private MCP adapter is a required part of the finished operation, not a customer-facing feature. It must expose authenticated tools for Gallery lookup, supplier catalogue search, SKU/variant validation, artwork-to-print-area mapping, mockup generation, delivered-cost quotes, draft product creation, controlled publication, paid-order inspection, fulfilment submission, shipment tracking and exception handling. Refunds, live product publication, supplier charges and other irreversible actions must have explicit confirmation gates.

The storefront itself calls provider APIs from server-side Pages Functions. The MCP adapter must use the same server-side service layer and idempotency rules; it must never expose provider credentials or customer/payment data in tool output or logs. Printify's official MCP is currently documented as available through Claude rather than ChatGPT, so this implementation does not depend on it.

No new domain, paid Shopify/Wix subscription, advertising spend, samples or paid hosting are part of this setup.
