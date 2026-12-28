/* Gift Shop dashboard + filters. Counts are computed from this webapp's
   slice (data/shop-slice.json), cached on the visitor's device and labelled
   with the date drawn; baked-in numbers are only the first-paint fallback.
   Supports ?kind=Mug and ?artwork=NFA-0000 deep links: an artwork with no
   matching product shows a clear empty state, never unrelated items. */
(function () {
  "use strict";
  var KEY = "cedwyn-shop-slice-v1";
  var strip = document.getElementById("shop-dashboard");
  var grid = document.getElementById("shop-grid");
  function render(counts, drawn) {
    if (!strip) return;
    var tiles = [
      [counts.products, "items in the collection"],
      [counts.products_with_checkout_link, "with a checkout link"],
      [counts.products_coming_soon, "coming soon"],
      [counts.catalogue_records, "catalogue records cited"]
    ];
    strip.innerHTML = tiles.map(function (t) {
      return '<button type="button" class="sh-tile" data-detail="' + t[1] + '"><strong>' +
        t[0] + "</strong><span>" + t[1] + "</span></button>";
    }).join("") + '<p class="sh-fine">Shop position as at 27 December 2026' +
      (drawn ? " · records drawn " + drawn.slice(0, 10) : "") +
      ". Prices in pounds; delivery and final total are shown at checkout before you pay.</p>";
    strip.querySelectorAll(".sh-tile").forEach(function (b) {
      b.addEventListener("click", function () {
        var d = document.getElementById("shop-detail");
        if (!d) return;
        d.querySelector("p").textContent = b.querySelector("strong").textContent + " " +
          b.getAttribute("data-detail") + ". Half the collection is still marked coming soon: " +
          "first-party checkout is not yet open, so those items have no buy link and none is invented.";
        if (d.showModal) d.showModal();
      });
    });
  }
  var baked = { products: 16, products_with_checkout_link: 8, products_coming_soon: 8, catalogue_records: 3 };
  try {
    var cached = JSON.parse(localStorage.getItem(KEY) || "null");
    if (cached && cached.counts) render(cached.counts, cached.drawn_utc); else render(baked, null);
  } catch (e) { render(baked, null); }
  var base = location.pathname.indexOf("/shop/") >= 0 ? "/shop/" : "./";
  fetch(base + "data/shop-slice.json").then(function (r) { return r.json(); }).then(function (s) {
    render(s.counts, s.drawn_utc);
    try { localStorage.setItem(KEY, JSON.stringify({ counts: s.counts, drawn_utc: s.drawn_utc })); } catch (e) {}
  }).catch(function () { /* cached or baked numbers stay, labelled as at 27 Dec 2026 */ });

  if (!grid) return;
  var params = new URLSearchParams(location.search);
  var kind = params.get("kind"), artwork = params.get("artwork");
  if (!kind && !artwork) return;
  var shown = 0;
  grid.querySelectorAll(".sh-card").forEach(function (card) {
    var k = card.querySelector(".sh-kind");
    var okKind = !kind || (k && k.textContent.trim().toLowerCase() === kind.toLowerCase());
    var okArt = !artwork || card.getAttribute("data-artwork") === artwork;
    card.style.display = okKind && okArt ? "" : "none";
    if (okKind && okArt) shown++;
  });
  var note = document.createElement("p");
  note.className = "sh-note";
  note.textContent = shown
    ? "Showing " + shown + " item(s) matching your link. Clear the filter to see the whole collection."
    : "Nothing in the shop matches that link yet. No unrelated items are shown in its place.";
  var clear = document.createElement("a");
  clear.href = location.pathname; clear.textContent = " See the whole collection";
  note.appendChild(clear);
  grid.parentNode.insertBefore(note, grid);
})();
