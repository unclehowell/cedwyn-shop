# AGENTS — cedwyn-shop

- Clock in with `seen - Freebuff-shop` on the owning issue. Read the site rules at https://watch.bucklerfamily.estate/agents.md before work.
- Locked partitions: common header, footer agent sign-in/guest book/semver, collapsed change log. Do not amend them without explicit owner confirmation.
- Never Tab: do not add "Sion's Tab agent" attribution to pages, docs, tools, workflows, notices or licence files.
- One pending PR for the current change: update it, never open a parallel PR. Open an issue first and dedupe.
- Preview: the Cloudflare Pages project `bucklerfamily-shop` builds a preview for each PR branch; use the Preview URL in the PR check run and render it externally before relay (no VM link). Do not merge or deploy without owner preview acceptance or 4h idle auto-merge. The timer resets on each update.
- Rerelease: one +0.0.1 semver step per merged change (0.2.0 only if owner-scoped). CHANGELOG, README and AGENTS.md go in the same PR. Rollback is to revert the merge commit.
- Slice: never hand-edit `public/data/shop-slice.json`; rebuild it with `python3 tools/build_slice.py`.
- Top slop: `/shop/` has no hero text. The Garden banner at the top of the apex site is shared apex chrome (`/_cedwyn/garden-banner.js`, loaded by `ghf-boot.js`), outside this repo.
