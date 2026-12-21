# shop.bucklerfamily.estate

The canonical shop path is `https://bucklerfamily.estate/shop/`; this repository remains the source for its Cloudflare Pages project. No new shop subdomain is required.

## Current production state

The production branch still contains the earlier static Cedwyn merchandise storefront and legacy Printify Pop-Up purchase links. The new NFT merchandise configurator is being developed separately in draft PR #22 and is preview-only. It must not be described as a live checkout or merged as a completed store.

## NFT merchandise work in progress

The preview at `/shop/nft-merch/` reads the authoritative Flower Gallery catalogue and supports the 134 current `NFA-####` artwork IDs. Visitors can choose an artwork and one of six intended product families:

- Mugs and drinkware
- T-shirts
- Wall photographs and fine-art prints
- Placemats
- Stationery, notebooks and cards
- Cushions and pillow covers

The proposed print-on-demand provider is Prodigi (Print API v5). The intended payment flow is Stripe-hosted Checkout, followed by verified webhook processing and idempotent Prodigi fulfilment. No supplier SKU, mockup, price, tax, shipping rate or availability is invented in the preview. All product families remain draft and checkout is disabled.

See `SHOP-STRIPE-PRODIGI.md` for architecture, secrets, testing and launch gates.

## Infrastructure

- Cloudflare Pages project: `bucklerfamily-shop`.
- Production order storage: `cedwyn-shop-orders` KV namespace.
- Preview order storage: `cedwyn-shop-orders-preview` KV namespace, isolated from production.
- Preview builds are generated from feature branches; production deploys only from `main`.
- Never commit Stripe/Prodigi credentials, customer addresses, payment details or order records.

## Release conditions

Do not enable paid checkout or live fulfilment until Stripe and Prodigi accounts are authorised, supplier variants and mockups are verified, prices and delivered costs are configured, commercial merchandise rights are documented, the legal seller/merchant of record is confirmed, terms and privacy notices are accurate, and sandbox/security tests pass.

## Rights and licence

© Williams–Buckler family. All rights reserved. Licence terms apply.

The content and original code in this repository are not open source. You may read it, link to it and quote it fairly with credit. Any other copying, adaptation or commercial use (books, film, TV, documentary, podcasts, paid articles, AI training) needs a written licence first. Full terms: https://bucklerfamily.estate/licence/ · Apply: https://bucklerfamily.estate/enquire/ · See `LICENSE` and `NOTICE`. Third-party components keep their own licences.
