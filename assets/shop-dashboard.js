/* Gift Shop deep-link filters (?kind=, ?artwork=). */
(function () {
  "use strict";
  var grid = document.getElementById("shop-grid");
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
