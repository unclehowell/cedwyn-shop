# Gift Shop flywheel (weekly, own cycle)

1. Check the print partner store against data/products.json: every price,
   "from" flag and checkout link still true; coming-soon items still
   honestly marked. Never invent a price, seller or buy link.
2. Check issues #19/#20/#21 gates: artwork-ID mapping verified per product,
   Stripe/Prodigi authorisation, seller identity. Only verified changes
   enter products.json, dated.
3. Redraw the slice from the centre (tools/build_slice.py); missing cited
   records are named, not dropped. Run --check-rebuild with sibling slices
   when available.
4. Rebuild pages + mirror from the same source; publish main and mirror
   together in the one approval bundle; verify both rendered; refresh the
   as-of date only when the position was actually re-checked.
5. Lodge the cycle in unclehowell/cedwyn-shop; record counts before/after.
