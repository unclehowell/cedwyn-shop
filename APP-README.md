# Cedwyn Estate shop

The Tŷ Mawr / Great House Farm gift shop: a static storefront in the house style. Each item links to its page in the Printify Pop-Up Store (ty-mawr-gift-shop.printify.me), where the customer pays and Printify prints and ships.

- Current pages: `public/index.html`, `public/quotes/index.html`, `public/terms/index.html`, `public/404.html`.
- Catalogue slice: `public/data/shop-slice.json`, built by `python3 tools/build_slice.py` from the central catalogue mirror. Never hand-edit it.
- Spiderweb provenance: `public/data/shop-spiderweb.json`, `public/data/shop-spiderweb-graph.json` and the `/quotes/` check section, built by `CEDWYN_SPIDERWEB_KEY=... python3 tools/build_spiderweb.py`. Key stays in the environment; never commit it or expose it to the browser.
- Mirror: `tools/build_mirror.py` builds the GitHub Pages fallback.
- Version: `.version`. Release history: `CHANGELOG.md`.
- Legacy build: `build.py` reads `../products.json`, `../designs.json` and `../shop.json` outside this repo and writes an older page. It is kept for history only; do not run it on `main`.

## Rights and licence

© Williams–Buckler family. All rights reserved. Licence terms apply.

The content and original code in this repository are not open source. You may read it, link to it and quote it fairly with credit. Any other copying, adaptation or commercial use (books, film, TV, documentary, podcasts, paid articles, AI training) needs a written licence first. Full terms: https://bucklerfamily.estate/licence/ · Apply: https://bucklerfamily.estate/enquire/ · See `LICENSE` and `NOTICE`. Third-party components keep their own licences.
