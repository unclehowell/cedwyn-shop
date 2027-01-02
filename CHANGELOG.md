# Changelog — Cedwyn Estate shop

## [0.1.4] - 2027-01-02

### Added
- `tools/build_spiderweb.py` builds `public/data/shop-spiderweb.json`, `public/data/shop-spiderweb-graph.json` (filtered sourced nodes and edges) and the quotes-page provenance section from the Cedwyn Spiderweb API (v13.0.0, 2 Jan 2027: 149 nodes, 187 edges). The key comes from the environment only; it is never committed or sent to the browser.
- `/quotes/` now shows a Spiderweb check: sourced nodes and edges for the three cited records, settling records (`ev1916`, `ev1928`, `ev1877`, `ev1939`, `ev1987`), open gaps, paths checked, and evidence labels kept as witnessed, suspected or unproved. Suspected is not alleged.

### Changed
- Surfaced coverage gaps: `EV-0227` and `EV-0291` have no graph node; 0 of 16 products carry a `catalogue_ids` link; no graph node matched Lavernock, Marconi, Driscoll, Wireless, Peerless or limeworks. No product claim or link was changed.
- Recorded graph anomalies without resolving them: the Great House node evidence is `witnessed` while the 1988 demolition edge is `unproved`; its source link cites Coflein 15342 while its text cites NPRN 20182.
- Checked patterns: 11 cross-institution response patterns; none tied to the shop slice, so none shown on the shop page. Slice rebuild check against the live mirror showed no changes; `shop-slice.json` is unchanged.

## [0.1.3] - 2027-01-01

### Fixed
- Rebuilt `public/data/shop-slice.json` from the 21 Dec 2026 catalogue mirror. The three cited catalogue records now carry full payloads (`db`, `date`, `holder`, `summary`, `body`). Counts unchanged: 19 entries, 3 catalogue records, 16 products, 8 checkout links, 8 coming soon. No missing records, no tombstones, rebuild conflict check clean.
- Removed the "Sion's Tab agent" attribution from pages, docs, tools, workflow, notice and licence text.

### Changed
- Added `AGENTS.md` with the shop release rules. Updated `README.md` and `APP-README.md` to describe the current static layout and mark `build.py` as legacy.
- No change to the `/shop/` page content: the top Garden banner on the apex site is shared apex chrome, outside this repo, and the mirror fallback banner stays.

## [0.1.2] - 2026-11-09

### Fixed
- Every merch price on the shop now shows in pounds sterling (£, GBP); the fine print no longer refers to US dollars.

### Improved
- A soft glow sits behind each cut-out product image, so the edges read cleanly on the night and day themes.

## [0.1.1] - 2026-10-31

### Fixed
- Books section prices now match checkout: first editions free, updated editions £4.99, all four £19.96 (was £9.99 / £31.99). Version labels dropped from the shop copy.

## [0.1.0] - 2026-10-24

### Improved
- Add visible keyboard-focus styling for navigation and interactive controls, using the existing gold palette against the dark storefront.

### Validated
- The page continues to distinguish `Coming soon` merchandise from live external links. The store's checkout-ready state was not changed and no buy links were fabricated.
