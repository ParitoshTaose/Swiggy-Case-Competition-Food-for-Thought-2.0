#!/usr/bin/env python3
"""Second pass: cross-product pack families (e.g. Good Day 200 g vs 827 g family pack).

Groups in-stock variants by (brand, first four words of product name, base unit) across
all products and queries, then compares the cheapest-per-unit option with the smallest pack.
Also asks whether the cheapest-per-unit pack costs <= SOLO_LIMIT rupees, i.e. whether one
student could capture the saving alone, without any group.

Usage: python3 -I analyse_families.py <raw_dir> <out_dir>
"""
import csv, json, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from analyse_packs import load  # noqa: E402

SOLO_LIMIT = 200  # rupees: a pack one student could plausibly buy alone (assumption)

def key(r):
    words = re.sub(r"[^a-z0-9 ]", " ", (r["product"] or "").lower()).split()[:4]
    return ((r["brand"] or "").lower(), " ".join(words), r["base"])

def main(raw_dir, out_dir):
    rows = load(raw_dir)
    fam = {}
    for r in rows:
        fam.setdefault(key(r), {})[(r["variant"], r["offer"], r["productId"])] = r
    out = []
    for k, d in fam.items():
        vs = list(d.values())
        if len({v["qty"] for v in vs}) < 2:
            continue
        small = min(vs, key=lambda v: (v["qty"], v["offer"]))
        best = min(vs, key=lambda v: v["offer"] / v["qty"])
        sav = 100 * (1 - (best["offer"] / best["qty"]) / (small["offer"] / small["qty"]))
        out.append({"brand": k[0], "family": k[1], "unit": k[2],
                    "smallest": small["variant"], "smallest_price": small["offer"],
                    "best_value": best["variant"], "best_value_price": best["offer"],
                    "best_is_multipack_of_same_sku": bool(re.search(r"x\s*\d", (best["variant"] or "").lower())),
                    "unit_saving_pct": round(sav, 1),
                    "solo_affordable": best["offer"] <= SOLO_LIMIT})
    with open(Path(out_dir) / "pack_families.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    s = [o["unit_saving_pct"] for o in out]
    ge10 = [o for o in out if o["unit_saving_pct"] >= 10]
    summary = {"families": len(out), "median_saving_pct": statistics.median(s),
               "mean_saving_pct": round(statistics.mean(s), 1),
               "share_ge_10pct": round(len(ge10) / len(out), 3),
               "ge10_count": len(ge10),
               "ge10_solo_affordable": sum(o["solo_affordable"] for o in ge10),
               "ge10_needing_group_spend_over_200": sum(not o["solo_affordable"] for o in ge10),
               "best_value_is_multipack_of_same_sku": sum(o["best_is_multipack_of_same_sku"] for o in out)}
    (Path(out_dir) / "pack_families_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    for o in sorted(ge10, key=lambda o: -o["unit_saving_pct"]):
        print(o["unit_saving_pct"], o["brand"], "|", o["family"], "|", o["smallest"], o["smallest_price"], "->", o["best_value"], o["best_value_price"], "| solo" if o["solo_affordable"] else "| group")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
