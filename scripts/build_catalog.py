#!/usr/bin/env python3
"""Build data/sealed.json: every sealed Pokémon TCG product on TCGplayer with its current market price.

Data comes from TCGCSV (https://tcgcsv.com), a free daily mirror of TCGplayer's catalog and prices.
Run once a day (the GitHub Action does this). Uses only the Python standard library.

Output format (kept small for phones):
{
  "updated": "<TCGCSV last-updated timestamp>",
  "built":   "<UTC time this file was built>",
  "groups":  [["Set name", "YYYY-MM-DD"], ...],
  "p":       [[productId, "Product name", groupIndex, marketPrice|null, lowPrice|null], ...]
}
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

BASE = os.environ.get("TCGCSV_BASE", "https://tcgcsv.com").rstrip("/")
CATEGORY = os.environ.get("TCGCSV_CATEGORY", "3")  # 3 = Pokémon (English)
OUT = os.environ.get("CATALOG_OUT", os.path.join(os.path.dirname(__file__), "..", "data", "sealed.json"))
UA = "poke-stock-personal-inventory/1.0 (daily catalog sync via GitHub Actions)"
PAUSE = float(os.environ.get("TCGCSV_PAUSE", "0.15"))


def get(path, as_json=True):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
            time.sleep(PAUSE)
            return json.loads(body) if as_json else body.decode("utf-8").strip()
        except Exception as e:  # network blips: back off and retry
            if attempt == 3:
                raise
            print(f"  retry {path}: {e}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))


def is_sealed(product):
    names = {(d.get("name") or "") for d in product.get("extendedData") or []}
    return "Rarity" not in names and "Number" not in names


def main():
    updated = get("/last-updated.txt", as_json=False)
    try:
        with open(OUT, encoding="utf-8") as f:
            if json.load(f).get("updated") == updated and "--force" not in sys.argv:
                print(f"TCGCSV unchanged since {updated}; nothing to do.")
                return
    except (FileNotFoundError, ValueError):
        pass

    groups = get(f"/tcgplayer/{CATEGORY}/groups")["results"]
    groups.sort(key=lambda g: g.get("publishedOn") or "", reverse=True)
    out_groups, rows = [], []
    for g in groups:
        gid = g["groupId"]
        products = [p for p in get(f"/tcgplayer/{CATEGORY}/{gid}/products")["results"] if is_sealed(p)]
        if not products:
            continue
        prices = {}
        for pr in get(f"/tcgplayer/{CATEGORY}/{gid}/prices")["results"]:
            # sealed products normally have one "Normal" price row; keep the first non-empty one
            cur = prices.get(pr["productId"])
            if cur is None or (cur.get("marketPrice") is None and pr.get("marketPrice") is not None):
                prices[pr["productId"]] = pr
        gi = len(out_groups)
        out_groups.append([g.get("name", ""), (g.get("publishedOn") or "")[:10]])
        for p in products:
            pr = prices.get(p["productId"], {})
            mk, lo = pr.get("marketPrice"), pr.get("lowPrice")
            rows.append([p["productId"], p.get("name", ""), gi,
                         round(mk, 2) if mk is not None else None,
                         round(lo, 2) if lo is not None else None])
        print(f"{g.get('name')}: {len(products)} sealed")

    data = {"updated": updated, "built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "groups": out_groups, "p": rows}
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, OUT)
    print(f"Wrote {len(rows)} sealed products from {len(out_groups)} sets to {OUT}")


if __name__ == "__main__":
    main()
