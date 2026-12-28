#!/usr/bin/env python3
"""Build the github.io fallback mirror from public/ into mirror/.

The main address can be down (Cloudflare plan limit, 27 Dec 2026) and a down
address cannot redirect anyone, so the mirror must work standalone at
https://unclehowell.github.io/cedwyn-shop/ : root-relative paths become
relative, scripts that only work on the main site are dropped, and a plain
"Fallback copy" banner says where the main shop lives. Checkout links go to
the print partner and keep working from the mirror.
"""
import pathlib, re, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "public", ROOT / "mirror"
BANNER = ('<p style="padding:.6em 1em;background:#332200;color:#ffd98a;font-family:sans-serif">'
          'Fallback copy of the Gift Shop. Main address: '
          '<a style="color:#ffd98a" href="https://bucklerfamily.estate/shop/">bucklerfamily.estate/shop/</a>'
          ' · Catalogue fallback: <a style="color:#ffd98a" '
          'href="https://unclehowell.github.io/cedwyn-catalogue/">cedwyn-catalogue mirror</a></p>')
APEX_SCRIPTS = re.compile(r'<script[^>]+src="https://(?:bucklerfamily\.estate|research\.bucklerfamily\.estate)/[^"]*"[^>]*></script>')
if DST.exists():
    shutil.rmtree(DST)
shutil.copytree(SRC, DST)
for page in DST.rglob("*.html"):
    depth = len(page.relative_to(DST).parts) - 1
    prefix = "../" * depth
    t = page.read_text(encoding="utf-8")
    t = APEX_SCRIPTS.sub("", t)
    t = re.sub(r'(href|src)="/(?!/)', r'\1="' + prefix, t)          # /img/x -> img/x or ../img/x
    t = t.replace('href="' + prefix + '"', 'href="' + (prefix or "./") + '"')
    t = t.replace("<body", BANNER + "<body", 1) if "<body" in t else BANNER + t
    page.write_text(t, encoding="utf-8")
print("mirror built at", DST)
