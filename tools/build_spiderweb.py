#!/usr/bin/env python3
"""Build the shop's Cedwyn Spiderweb provenance snapshot and quotes section.

The API key comes from env CEDWYN_SPIDERWEB_KEY only; it is never written to a
file, printed, committed or sent to the browser.

Outputs: public/data/shop-spiderweb.json, public/data/shop-spiderweb-graph.json,
and the block between <!-- spiderweb:start --> / <!-- spiderweb:end --> in
public/quotes/index.html. Labels stay as the API gives them: witnessed,
suspected or unproved. Suspected is not alleged.
"""
import argparse, datetime, html, json, os, pathlib, sys, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://cedwyn-spiderweb-dev.righteous.workers.dev"
CAT = "https://bucklerfamily.estate/catalogue/?id="
QUOTES = ROOT / "public" / "quotes" / "index.html"
OUT = ROOT / "public" / "data" / "shop-spiderweb.json"
OUT_GRAPH = ROOT / "public" / "data" / "shop-spiderweb-graph.json"
SLICE = ROOT / "public" / "data" / "shop-slice.json"
PRODUCTS = ROOT / "data" / "products.json"
START = "<!-- spiderweb:start -->"
END = "<!-- spiderweb:end -->"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

# Shop slice subgraph: Tŷ Mawr / Great House, Llandough, Leckwith, WGR chain, cited records.
SEEDS = {
    "great-house", "llandough", "leckwith", "leckwith-common", "cardiff",
    "parcel-a", "parcel-b", "parcel-a1", "parcel-c", "mary-williams",
    "john-williams-1", "john-williams-3", "daniel-thomas", "bute-estate",
    "cardiff-corp", "wgr-00342092", "wgr-09760885", "mountjoy-co",
    "bp-properties", "ideal-homes", "ev1939", "ev1955", "ev1987", "ev1988",
    "ev1877", "ev1916", "ev1928", "ev-0035", "ev-0038", "ev-0287",
}
SETTLING_IDS = ["ev1916", "ev1928", "ev1877", "ev1939", "ev1987"]
GAP_IDS = ["parcel-a", "parcel-a1", "mary-williams", "john-williams-3"]
PATH_PAIRS = [("ev-0035", "great-house"), ("parcel-a", "inst-hmlr"), ("ev1939", "ev1987")]
THEME_TERMS = ["Lavernock", "Marconi", "Driscoll", "Wireless", "Peerless", "limeworks"]


def api(key, path):
    req = urllib.request.Request(API + path, headers={
        "Authorization": "Bearer " + key, "Accept": "application/json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def esc(v):
    return html.escape("" if v is None else str(v), quote=True)


def edge(x):
    d = {k: x.get(k, "") for k in ("source_id", "target_id", "relation", "evidence")}
    if x.get("source"):
        d["source"] = x["source"]
    return d


def short_edge(x, labels):
    return "%s → %s → %s (%s)" % (labels.get(x["source_id"], x["source_id"]),
                                  x.get("relation", ""), labels.get(x["target_id"], x["target_id"]),
                                  x.get("evidence", ""))


def build(key):
    stats = api(key, "/api/stats")
    graph = api(key, "/api/graph")
    qs = api(key, "/api/questions")
    pats = api(key, "/api/patterns")
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = graph["edges"]
    qmap = {q["node"]: q for q in qs}
    drawn = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    entries = json.loads(SLICE.read_text(encoding="utf-8"))["entries"]
    quoted = []
    for e in entries:
        if e.get("origin") != "central-catalogue":
            continue
        rid = e["id"]
        nid = rid.lower()
        n = nodes.get(nid)
        r = {"id": rid, "catalogue_url": CAT + urllib.parse.quote(rid),
             "evidence_url": e["payload"].get("page"), "in_graph": bool(n)}
        if n:
            r["node"] = {k: n.get(k) for k in ("id", "type", "label", "detail", "evidence", "source")}
            r["edges"] = [edge(x) for x in edges if x["source_id"] == nid or x["target_id"] == nid]
        quoted.append(r)

    paths = []
    for a, b in PATH_PAIRS:
        raw = api(key, "/api/path?from=%s&to=%s" % (urllib.parse.quote(a), urllib.parse.quote(b)))
        steps = []
        for st in (raw if isinstance(raw, list) else []):
            v = st.get("via") or {}
            steps.append({"id": st["node"]["id"], "via": {
                "relation": v.get("relation"), "evidence": v.get("evidence"),
                "source": v.get("source")} if v else None})
        paths.append({"from": a, "to": b, "steps": steps})

    settling = []
    for sid in SETTLING_IDS:
        n = nodes.get(sid)
        if n:
            settling.append({"id": sid, "label": n["label"], "detail": n.get("detail"),
                             "evidence": n.get("evidence"), "source": n.get("source"),
                             "edges": [edge(x) for x in edges if x["source_id"] == sid or x["target_id"] == sid]})

    gaps = []
    for gid in GAP_IDS:
        n = nodes.get(gid)
        if n:
            q = qmap.get(gid, {})
            gaps.append({"id": gid, "label": n["label"], "evidence": n.get("evidence"),
                         "question": q.get("question"), "source": q.get("source") or n.get("source")})

    themes = {}
    for term in THEME_TERMS:
        res = api(key, "/api/search?q=" + urllib.parse.quote(term))
        themes[term] = len(res) if isinstance(res, list) else 0

    products = json.loads(PRODUCTS.read_text(encoding="utf-8"))["products"]
    anomalies = []
    gh = nodes.get("great-house")
    demo = next((x for x in edges if x["source_id"] == "ev1988" and x["target_id"] == "great-house"), None)
    if demo and gh and demo.get("evidence") != gh.get("evidence"):
        anomalies.append("Great House node evidence is %s; the 1988 demolition edge evidence is %s." % (
            gh.get("evidence"), demo.get("evidence")))
    if gh and "15342" in (gh.get("source") or "") and "20182" in (gh.get("detail") or ""):
        anomalies.append("The Great House node source links Coflein site 15342 while the node text cites "
                         "NPRN 20182; shown as recorded, not resolved.")

    keep = set(SEEDS) | {s["id"] for p in paths for s in p["steps"]}
    keep |= {q["node"]["id"] for q in quoted if q["in_graph"]} | set(SETTLING_IDS) | set(GAP_IDS)
    n_out = [{k: n.get(k) for k in ("id", "type", "label", "evidence", "source")}
             for n in graph["nodes"] if n["id"] in keep]
    e_out = [edge(x) for x in edges if x["source_id"] in keep and x["target_id"] in keep]
    ver = graph.get("version") or stats.get("version")
    gen = graph.get("generated") or stats.get("generated")

    doc = {
        "webapp": "shop", "source": API + "/", "api_version": ver, "generated": gen,
        "drawn_utc": drawn, "discipline": graph.get("discipline") or stats.get("discipline"),
        "graph_file": "shop-spiderweb-graph.json",
        "counts": {"nodes_total": len(nodes), "edges_total": len(edges),
                   "nodes_kept": len(n_out), "edges_kept": len(e_out),
                   "quoted_records": len(quoted),
                   "quoted_records_in_graph": sum(1 for q in quoted if q["in_graph"]),
                   "settling_records": len(settling), "open_gaps": len(gaps)},
        "quoted_records": quoted, "paths": paths, "settling_records": settling, "gaps": gaps,
        "theme_checks": themes,
        "product_links": {"products": len(products),
                          "with_catalogue_ids": sum(1 for p in products if p.get("catalogue_ids"))},
        "coverage_gaps": {"records_missing_from_graph": [q["id"] for q in quoted if not q["in_graph"]]},
        "anomalies": anomalies,
        "patterns": {"checked": len(pats), "relevant_to_shop": 0,
                     "note": "Cross-institution response patterns only; none tied to the shop slice, "
                             "so not shown on the shop page."},
    }
    gdoc = {"webapp": "shop", "source": API + "/", "api_version": ver, "generated": gen,
            "drawn_utc": drawn, "counts": {"nodes": len(n_out), "edges": len(e_out)},
            "nodes": n_out, "edges": e_out}
    return doc, gdoc


def render(doc, gdoc):
    labels = {n["id"]: n["label"] for n in gdoc["nodes"]}
    c = doc["counts"]
    h = ['<section class="sh-sw" id="spiderweb" aria-labelledby="spiderweb-h">',
         '<h2 id="spiderweb-h">Spiderweb check: sources, gaps and settling records</h2>',
         '<p>Snapshot drawn %s from the Cedwyn Spiderweb graph v%s (%d nodes, %d edges). '
         'Evidence labels are shown as the graph records them: witnessed, suspected or unproved. '
         'Suspected is not alleged.</p>' % (esc(doc["drawn_utc"][:10]), esc(doc["api_version"]),
                                             c["nodes_total"], c["edges_total"]),
         '<div class="sh-sw-grid">']
    for r in doc["quoted_records"]:
        h.append('<article class="sh-sw-card"><h3>%s · %s</h3>' % (
            esc(r["id"]), "in the graph" if r["in_graph"] else "not in the graph"))
        if r["in_graph"]:
            lines = [short_edge(x, labels) for x in r.get("edges", [])]
            h.append('<p>%s</p>' % esc("; ".join(lines) if lines else "No edges recorded."))
        else:
            h.append('<p>No graph node matched this record on %s. '
                     'The quote remains sourced from the catalogue slice.</p>' % esc(doc["generated"]))
        h.append('<p><a href="%s">%s catalogue record</a></p></article>' % (
            esc(r["catalogue_url"]), esc(r["id"])))
    h.append('</div><h3>Settling records</h3><ul>')
    for s in doc["settling_records"]:
        et = "; ".join(short_edge(x, labels) for x in s.get("edges", []))
        h.append('<li><strong>%s</strong> <span class="ev">%s</span> %s</li>' % (
            esc(s["id"]), esc(s["evidence"]),
            esc("%s — %s Edge: %s. Source: %s." % (s["label"], s["detail"], et, s.get("source") or "not stated"))))
    h.append('</ul><h3>Open gaps</h3><ul>')
    for g in doc["gaps"]:
        h.append('<li><strong>%s</strong> <span class="ev">%s</span> %s</li>' % (
            esc(g["label"]), esc(g["evidence"]),
            esc("%s Source: %s." % (g.get("question") or g["label"], g.get("source") or "not stated"))))
    h.append('</ul><h3>Paths checked</h3><ul>')
    for p in doc["paths"]:
        if not p["steps"]:
            h.append('<li>%s → %s: no path returned.</li>' % (esc(p["from"]), esc(p["to"])))
            continue
        chain = " → ".join(labels.get(s["id"], s["id"]) for s in p["steps"])
        et = "; ".join("%s (%s)" % (s["via"]["relation"], s["via"]["evidence"])
                       for s in p["steps"] if s.get("via"))
        h.append('<li>%s. Edges: %s.</li>' % (esc(chain), esc(et)))
    h.append('</ul>')
    notes = []
    if doc["coverage_gaps"]["records_missing_from_graph"]:
        notes.append("Records cited here but absent from the graph: %s." % ", ".join(
            doc["coverage_gaps"]["records_missing_from_graph"]))
    pl = doc["product_links"]
    notes.append("Product record links: %d of %d products carry a catalogue_ids link." % (
        pl["with_catalogue_ids"], pl["products"]))
    zero = [t for t, v in doc["theme_checks"].items() if v == 0]
    if zero:
        notes.append("No graph node matched: %s." % ", ".join(zero))
    h.append('<p class="sh-fine">%s</p>' % esc(" ".join(notes)))
    if doc["anomalies"]:
        h.append('<p class="sh-fine">Graph notes shown as recorded, not resolved: %s</p>' % esc(
            " ".join(doc["anomalies"])))
    h.append('<p class="sh-fine">Snapshot data: <a href="/data/shop-spiderweb.json">shop-spiderweb.json</a>'
             ' · graph: <a href="/data/shop-spiderweb-graph.json">shop-spiderweb-graph.json</a>'
             ' · source graph %s.</p>' % esc(doc["source"]))
    h.append('</section>')
    return "\n".join(h)


def inject(section):
    text = QUOTES.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("quotes markers missing; snapshot written but page not updated")
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    QUOTES.write_text(before + START + "\n" + section + "\n" + END + after, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-render", action="store_true")
    args = ap.parse_args()
    key = os.environ.get("CEDWYN_SPIDERWEB_KEY", "").strip()
    if not key:
        sys.exit("CEDWYN_SPIDERWEB_KEY is not set; the key stays in the environment, never in files")
    doc, gdoc = build(key)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    OUT_GRAPH.write_text(json.dumps(gdoc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    if not args.skip_render:
        inject(render(doc, gdoc))
    print("spiderweb snapshot written:", doc["counts"], "missing records",
          doc["coverage_gaps"]["records_missing_from_graph"])


if __name__ == "__main__":
    main()
