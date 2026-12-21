export async function onRequestGet() {
  try {
    const upstream = await fetch("https://bucklerfamily.estate/_cedwyn/flower-gallery/artworks.json", {
      headers: { Accept: "application/json" },
      cf: { cacheTtl: 300, cacheEverything: true }
    });
    if (!upstream.ok) {
      return Response.json({ error: "The Gallery source is temporarily unavailable." }, {
        status: 502,
        headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" }
      });
    }
    const source = await upstream.json();
    if (!source || !Array.isArray(source.artworks)) {
      return Response.json({ error: "The Gallery source returned an invalid catalogue." }, {
        status: 502,
        headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" }
      });
    }
    const artworks = source.artworks.filter(item =>
      item &&
      typeof item.id === "string" &&
      /^NFA-\d{4}$/.test(item.id) &&
      typeof (item.image || item.thumb) === "string" &&
      (item.image || item.thumb).startsWith("/nft-art/art/") &&
      /\.webp$/i.test(item.image || item.thumb)
    );
    return new Response(JSON.stringify({ version: source.version || "1.0.0", artworks }), {
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "public, max-age=300, s-maxage=300",
        "X-Content-Type-Options": "nosniff"
      }
    });
  } catch {
    return Response.json({ error: "The Gallery source could not be reached." }, {
      status: 502,
      headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" }
    });
  }
}
