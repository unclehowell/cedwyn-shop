# cedwyn-shop

Gift Shop & Marketplace webapp (split from unclehowell/cedwyn merch).

## Layout and build

- Public static files are in `public/`. Main page: `public/index.html`.
- Catalogue slice: `public/data/shop-slice.json`, built by `python3 tools/build_slice.py` from the central catalogue mirror. Never hand-edit it.
- Spiderweb provenance: `public/data/shop-spiderweb.json`, `public/data/shop-spiderweb-graph.json` and the `/quotes/` provenance section are built by `CEDWYN_SPIDERWEB_KEY=... python3 tools/build_spiderweb.py`. The key comes from the environment only; never commit it or put it in client code. Never hand-edit the generated data or the block between the `spiderweb` markers in `public/quotes/index.html`.
- Mirror builder: `tools/build_mirror.py` (for `https://unclehowell.github.io/cedwyn-shop/`).
- Legacy: `build.py` reads `../products.json`, `../designs.json` and `../shop.json` outside this repo and writes an older page. Do not run it on `main`.

## Deploy and preview

- Production is composed by `unclehowell/bucklerfamily-estate` and served at `https://bucklerfamily.estate/shop/`.
- The Cloudflare Pages project `bucklerfamily-shop` builds a preview for each PR branch. The Preview URL and Branch Preview URL are in the PR's Cloudflare Pages check run.
- Render the preview externally before relay (no VM link). Verify rendered apex and mirror after deploy.
- Rollback for a merged change: revert the merge commit.

## Version and rules

- `.version` holds the SemVer version; `CHANGELOG.md` records each release.
- Agent rules and release steps are in `AGENTS.md`.
