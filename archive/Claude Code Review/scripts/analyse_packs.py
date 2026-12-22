#!/usr/bin/env python3
"""Pack-size arbitrage analysis for the Instamart Bulk Buy stress test.

Reads raw search_products results (read-only MCP pulls) and asks one question
per product family: is the largest in-stock pack cheaper per gram/ml/piece than
the smallest in-stock pack, using live offer prices?

Usage: python3 -I analyse_packs.py <raw_dir> <out_dir>
Outputs: pack_ladders.csv (one row per comparable product), pack_summary.json
Standard library only. No network.
"""
import csv, json, re, statistics, sys
from pathlib import Path

UNIT = {"g": ("g", 1), "gm": ("g", 1), "kg": ("g", 1000), "ml": ("ml", 1),
        "l": ("ml", 1000), "ltr": ("ml", 1000), "litre": ("ml", 1000),
        "pc": ("pc", 1), "pcs": ("pc", 1), "piece": ("pc", 1), "pieces": ("pc", 1),
        "unit": ("pc", 1), "units": ("pc", 1), "n": ("pc", 1), "sheets": ("pc", 1),
        "pulls": ("pc", 1), "rolls": ("pc", 1), "roll": ("pc", 1), "pack": ("pc", 1),
        "bags": ("pc", 1), "tea bags": ("pc", 1), "refills": ("pc", 1), "refill": ("pc", 1)}

def parse_qty(desc):
    """'420 g x 2' -> ('g', 840); '6 pcs' -> ('pc', 6); '2 x 75 g' -> ('g',150). None if unparseable."""
    if not desc:
        return None
    d = desc.lower().replace("×", "x").replace("(", " ").replace(")", " ")
    d = re.sub(r"\s+", " ", d).strip()
    mult = 1
    m = re.search(r"\bx\s*(\d+)\b", d) or re.search(r"\b(\d+)\s*x\b", d)
    if m:
        mult = int(m.group(1))
    q = re.search(r"(\d+(?:\.\d+)?)\s*(kg|gm|g|ml|ltr|litre|l|pcs|pc|pieces|piece|units|unit|sheets|pulls|rolls|roll|tea bags|bags|refills|refill|n)\b", d)
    if not q:
        return None
    base, factor = UNIT[q.group(2)]
    return base, float(q.group(1)) * factor * mult

def load(raw_dir):
    rows = []
    for f in sorted(Path(raw_dir).glob("*.json")):
        try:
            data = json.loads(f.read_text())
        except Exception:
            continue
        for p in data.get("products", []):
            for v in p.get("variations", []):
                if not v.get("isInStockAndAvailable"):
                    continue
                pq = parse_qty(v.get("quantityDescription"))
                price = (v.get("price") or {})
                if not pq or not price.get("offerPrice"):
                    continue
                rows.append({"query": data.get("query", f.stem), "productId": p.get("productId"),
                             "product": p.get("displayName"), "brand": p.get("brand"),
                             "variant": v.get("quantityDescription"), "base": pq[0], "qty": pq[1],
                             "mrp": price.get("mrp"), "offer": price.get("offerPrice"),
                             "maxQty": v.get("maxQuantity"), "promoted": p.get("isPromoted")})
    return rows

def ladders(rows):
    by = {}
    for r in rows:
        by.setdefault((r["productId"], r["base"]), []).append(r)
    out = []
    for (pid, base), vs in by.items():
        vs = sorted({(v["qty"], v["offer"]): v for v in vs}.values(), key=lambda v: v["qty"])
        if len(vs) < 2 or vs[0]["qty"] == vs[-1]["qty"]:
            continue
        small, big = vs[0], vs[-1]
        u_s, u_b = small["offer"] / small["qty"], big["offer"] / big["qty"]
        ratio = big["qty"] / small["qty"]
        # Cost of covering the big pack's quantity with small packs, rounded up to whole packs.
        n_small = -(-big["qty"] // small["qty"])
        singles_cost = n_small * small["offer"]
        exact = abs(n_small * small["qty"] - big["qty"]) < 1e-6
        out.append({"query": small["query"], "product": small["product"], "brand": small["brand"],
                    "small_variant": small["variant"], "small_price": small["offer"],
                    "big_variant": big["variant"], "big_price": big["offer"], "size_ratio": round(ratio, 2),
                    "unit_saving_pct": round(100 * (1 - u_b / u_s), 1),
                    "smalls_needed": int(n_small), "smalls_cost": singles_cost,
                    "rupee_saving_same_qty": round(singles_cost - big["offer"], 1) if exact else "",
                    "exact_multiple": exact, "big_max_per_order": big["maxQty"], "base_unit": base})
    return out

def main(raw_dir, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    rows = load(raw_dir)
    lad = ladders(rows)
    with open(out / "pack_ladders.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lad[0].keys()) if lad else ["none"]); w.writeheader(); w.writerows(lad)
    s = [x["unit_saving_pct"] for x in lad]
    exact = [x for x in lad if x["exact_multiple"]]
    rupees = [x["rupee_saving_same_qty"] for x in exact]
    weights = [x["smalls_cost"] for x in exact]
    summary = {
        "in_stock_variants_parsed": len(rows),
        "product_families": len({r["productId"] for r in rows}),
        "comparable_ladders": len(lad),
        "ladders_with_saving_gt_0": sum(1 for v in s if v > 0),
        "ladders_with_saving_ge_10pct": sum(1 for v in s if v >= 10),
        "ladders_with_big_pack_dearer_per_unit": sum(1 for v in s if v < 0),
        "median_unit_saving_pct": round(statistics.median(s), 1) if s else None,
        "mean_unit_saving_pct": round(statistics.mean(s), 1) if s else None,
        "exact_multiple_ladders": len(exact),
        "median_rupee_saving_exact": round(statistics.median(rupees), 1) if rupees else None,
        "spend_weighted_saving_pct_exact": round(100 * sum(rupees) / sum(weights), 1) if weights else None,
    }
    (out / "pack_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
