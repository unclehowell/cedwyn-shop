#!/usr/bin/env python3
"""Build this webapp's federated slice: public/data/shop-slice.json.

Centre = central catalogue. This slice holds, in full, only what the Gift
Shop pertains to: (a) every catalogue record cited in the shop pages, full
payload as held by the centre, and (b) the shop's own product records from
data/products.json. Each entry carries a SHA-256 fingerprint of its payload.
Generated, never hand-edited; one-way centre -> slice. The union of all
webapp slices must be able to rebuild the centre, so cited records missing
from the centre are named in `missing_from_centre`, never silently dropped,
and records removed since the last slice are kept as tombstones.

Usage:
  python3 tools/build_slice.py --centre <mirror.json|central.json|URL>
Centre formats accepted: catalogue mirror export ({"records":[...]}),
existing public/data/central.json ({"items":{id:{...}}}), or a bare list.
With no --centre it tries the catalogue mirror on github.io, which stays up
when bucklerfamily.estate is down.
"""
import argparse, hashlib, json, pathlib, re, sys, urllib.request, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["public/index.html", "public/quotes/index.html", "public/terms/index.html"]
OUT = ROOT / "public" / "data" / "shop-slice.json"
MIRROR = "https://unclehowell.github.io/cedwyn-catalogue/mirror/mirror.json"

def fingerprint(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def load_centre(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "cedwyn-shop-slice/1.0"})
        doc = json.load(urllib.request.urlopen(req, timeout=60))
    else:
        doc = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    if isinstance(doc, dict) and isinstance(doc.get("records"), list):
        return {r["id"]: r for r in doc["records"] if r.get("id")}, doc.get("built")
    if isinstance(doc, dict) and isinstance(doc.get("items"), dict):
        return doc["items"], doc.get("synced_utc")
    if isinstance(doc, list):
        return {r["id"]: r for r in doc if r.get("id")}, None
    sys.exit("centre format not recognised; slice left as it was")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--centre", default=MIRROR)
    ap.add_argument("--check-rebuild", nargs="*", help="slice files to union-check")
    a = ap.parse_args()
    if a.check_rebuild is not None:
        seen, conflicts = {}, []
        for f in a.check_rebuild:
            for e in json.loads(pathlib.Path(f).read_text())["entries"]:
                if e["id"] in seen and seen[e["id"]] != e["sha256"]:
                    conflicts.append(e["id"])
                seen[e["id"]] = e["sha256"]
        print(f"rebuild check: {len(seen)} unique records, conflicts: {sorted(set(conflicts)) or 'none'}")
        return 1 if conflicts else 0
    centre, centre_built = load_centre(a.centre)
    cited = set()
    for g in PAGES:
        p = ROOT / g
        if p.exists():
            cited |= set(re.findall(r"\b(?:EV|MR|AR)-\d{4}\b", p.read_text(encoding="utf-8")))
    products = json.loads((ROOT / "data" / "products.json").read_text())["products"]
    entries, missing = [], []
    for rid in sorted(cited):
        if rid in centre:
            entries.append({"id": rid, "origin": "central-catalogue", "payload": centre[rid],
                            "sha256": fingerprint(centre[rid])})
        else:
            missing.append(rid)
    for p in products:
        entries.append({"id": "SHOP-" + p["id"], "origin": "cedwyn-shop", "payload": p,
                        "sha256": fingerprint(p)})
    prev_ids = set()
    if OUT.exists():
        try: prev_ids = {e["id"] for e in json.loads(OUT.read_text())["entries"]}
        except Exception: pass
    tombstones = sorted(prev_ids - {e["id"] for e in entries})
    doc = {
        "webapp": "shop", "route": "https://bucklerfamily.estate/shop/",
        "mirror": "https://unclehowell.github.io/cedwyn-shop/",
        "centre": a.centre, "centre_built": centre_built,
        "drawn_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {"entries": len(entries), "catalogue_records": len(entries) - len(products),
                   "products": len(products),
                   "products_with_checkout_link": sum(1 for p in products if p["checkout_url"]),
                   "products_coming_soon": sum(1 for p in products if not p["checkout_url"])},
        "missing_from_centre": missing, "tombstones": tombstones, "entries": entries,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"slice written: {doc['counts']}, missing {missing}, tombstones {tombstones}")

if __name__ == "__main__":
    main()
