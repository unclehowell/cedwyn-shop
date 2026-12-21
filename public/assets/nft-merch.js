(function () {
  "use strict";
  var GALLERY_URL = "https://bucklerfamily.estate/_cedwyn/flower-gallery/artworks.json";
  var CONFIG_URL = "../data/nft-merch-products.json";
  var grid = document.getElementById("nm-grid");
  var search = document.getElementById("nm-search");
  var product = document.getElementById("nm-product");
  var count = document.getElementById("nm-count");
  var selected = document.getElementById("nm-selected");
  var selectedImage = document.getElementById("nm-selected-image");
  var selectedId = document.getElementById("nm-selected-id");
  var selectedTitle = document.getElementById("nm-selected-title");
  var selectedCaption = document.getElementById("nm-selected-caption");
  var selectedProduct = document.getElementById("nm-selected-product");
  var clear = document.getElementById("nm-clear");
  var artworks = [], families = [];
  var params = new URLSearchParams(window.location.search);
  var requestedArtwork = params.get("artwork");
  var requestedProduct = params.get("product");
  var selectedArtwork = null;

  function node(tag, className, text) {
    var el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined && text !== null) el.textContent = text;
    return el;
  }
  function familyById(id) { return families.find(function (item) { return item.id === id; }) || families[0]; }
  function imageUrl(path) {
    if (typeof path !== "string" || !path.startsWith("/nft-art/art/") || !/\.webp$/i.test(path)) return "";
    return "https://bucklerfamily.estate" + path;
  }
  function updateUrl(artworkId) {
    var next = new URLSearchParams(window.location.search);
    if (artworkId) next.set("artwork", artworkId); else next.delete("artwork");
    if (product.value) next.set("product", product.value);
    var query = next.toString();
    window.history.replaceState({}, "", window.location.pathname + (query ? "?" + query : "") + window.location.hash);
  }
  function choose(artwork) {
    selectedArtwork = artwork; requestedArtwork = artwork.id; selected.hidden = false;
    selectedImage.src = imageUrl(artwork.image || artwork.thumb);
    selectedImage.alt = artwork.alt || artwork.title || artwork.id;
    selectedId.textContent = artwork.id; selectedTitle.textContent = artwork.title || artwork.id;
    selectedCaption.textContent = artwork.caption || "";
    selectedProduct.textContent = "Selected product: " + familyById(product.value).label;
    updateUrl(artwork.id); render();
    selected.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function render() {
    var query = (search.value || "").trim().toLocaleLowerCase("en-GB");
    var list = artworks.filter(function (artwork) {
      if (requestedArtwork && artwork.id !== requestedArtwork) return false;
      return !query || [artwork.id, artwork.title, artwork.caption].join(" ").toLocaleLowerCase("en-GB").includes(query);
    });
    grid.replaceChildren();
    if (!list.length) {
      grid.append(node("p", "nm-empty", requestedArtwork
        ? "No Gallery artwork matches " + requestedArtwork + ". Check the ID or browse the full collection."
        : "No artwork matches that search."));
    } else {
      list.forEach(function (artwork) {
        var card = node("article", "nm-card"), media = node("div", "nm-card-image");
        var img = document.createElement("img");
        img.src = imageUrl(artwork.thumb || artwork.image); img.alt = artwork.alt || artwork.title || artwork.id;
        img.loading = "lazy"; img.decoding = "async"; media.append(img);
        var copy = node("div", "nm-card-copy");
        copy.append(node("p", "nm-id", artwork.id), node("h2", "", artwork.title || artwork.id));
        if (artwork.caption) copy.append(node("p", "", artwork.caption));
        var button = node("button", "", "Choose for " + familyById(product.value).label.toLowerCase());
        button.type = "button"; button.addEventListener("click", function () { choose(artwork); });
        copy.append(button); card.append(media, copy); grid.append(card);
      });
    }
    count.textContent = list.length + " of " + artworks.length + " Gallery artworks";
  }
  function clearFilter() {
    requestedArtwork = null; selectedArtwork = null; selected.hidden = true; search.value = "";
    updateUrl(null); render();
    document.getElementById("artworks").scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function setFamily() {
    if (selectedArtwork) selectedProduct.textContent = "Selected product: " + familyById(product.value).label;
    updateUrl(selectedArtwork ? selectedArtwork.id : null); render();
  }
  clear.addEventListener("click", clearFilter);
  search.addEventListener("input", render);
  product.addEventListener("change", setFamily);

  Promise.all([
    fetch(GALLERY_URL, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error("The Gallery catalogue could not be loaded."); return r.json(); }),
    fetch(CONFIG_URL, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error("The merchandise catalogue could not be loaded."); return r.json(); })
  ]).then(function (results) {
    var gallery = results[0], config = results[1];
    artworks = Array.isArray(gallery.artworks) ? gallery.artworks.filter(function (item) {
      return item && /^NFA-\d{4}$/.test(item.id) && imageUrl(item.image || item.thumb);
    }) : [];
    families = Array.isArray(config.families) ? config.families : [];
    if (!artworks.length || !families.length) throw new Error("The artwork or product catalogue is empty.");
    families.forEach(function (family) {
      var option = document.createElement("option"); option.value = family.id; option.textContent = family.label; product.append(option);
    });
    product.value = families.some(function (item) { return item.id === requestedProduct; }) ? requestedProduct : families[0].id;
    if (requestedArtwork) {
      var match = artworks.find(function (item) { return item.id === requestedArtwork; });
      if (match) {
        selectedArtwork = match; selected.hidden = false;
        selectedImage.src = imageUrl(match.image || match.thumb); selectedImage.alt = match.alt || match.title || match.id;
        selectedId.textContent = match.id; selectedTitle.textContent = match.title || match.id;
        selectedCaption.textContent = match.caption || "";
        selectedProduct.textContent = "Selected product: " + familyById(product.value).label;
      }
    }
    render();
  }).catch(function (error) {
    grid.replaceChildren(node("p", "nm-empty", error.message || "The Gallery is temporarily unavailable."));
    count.textContent = "Gallery unavailable";
  });
})();
