#!/usr/bin/env python3
"""
Reproducible analysis script for the live Swiggy MCP single-campus audit
(Vile Parle West / NMIMS Mumbai area).

Parses instamart_live_audit.json, dineout_live_audit.json, and food_live_audit.json
and outputs summary metrics and CSV tables into Gemini Review/data/.
"""

import csv
import json
import math
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "archive" / "Gemini Review" / "data"


def parse_quantity(qstr: str):
    """
    Parse quantityDescription like:
      '420 g x 2' -> (840.0, 'g', 2, True)
      '125 g (Pack of 4)' -> (500.0, 'g', 4, True)
      '4 x 125 g' -> (500.0, 'g', 4, True)
      '1 L x 2' -> (2000.0, 'ml', 2, True)
      '500 ml' -> (500.0, 'ml', 1, False)
      '6 pcs' -> (6.0, 'pc', 1, False)
      '6 pcs x 2' -> (12.0, 'pc', 2, True)
      '1 pack (12 pcs)' -> (12.0, 'pc', 1, False)
    Returns (total_base_qty, base_unit, pack_count, is_explicit_multipack) or None.
    """
    if not qstr:
        return None
    s = qstr.strip().lower()
    # Normalize unicode multiplication sign
    s = s.replace("×", "x")

    # Pattern 1: "<num> <unit> x <count>" or "<num><unit> x <count>"
    m = re.search(r"(\d+(?:\.\d+)?)\s*(kg|g|gm|gms|l|ltr|litre|ml|pc|pcs|piece|pieces|tab|tabs|units?|pouches?|sachets?|bags?|bars?|cakes?|rolls?|sheets?|packs?)\s*x\s*(\d+)", s)
    if m:
        val, unit, cnt = float(m.group(1)), m.group(2), int(m.group(3))
        total, bu = to_base(val * cnt, unit)
        return (total, bu, cnt, cnt > 1)

    # Pattern 2: "<count> x <num> <unit>"
    m = re.search(r"(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*(kg|g|gm|gms|l|ltr|litre|ml|pc|pcs|piece|pieces|tab|tabs|units?|pouches?|sachets?|bags?|bars?|cakes?|rolls?|sheets?|packs?)", s)
    if m:
        cnt, val, unit = int(m.group(1)), float(m.group(2)), m.group(3)
        total, bu = to_base(val * cnt, unit)
        return (total, bu, cnt, cnt > 1)

    # Pattern 3: "<num> <unit> (pack of <count>)" or "pack of <count> (<num> <unit>)"
    m = re.search(r"(\d+(?:\.\d+)?)\s*(kg|g|gm|gms|l|ltr|litre|ml|pc|pcs|piece|pieces)\s*\(\s*pack\s+of\s+(\d+)\s*\)", s)
    if m:
        val, unit, cnt = float(m.group(1)), m.group(2), int(m.group(3))
        # Note: sometimes "500 g (Pack of 4)" means total 500g = 4x125g; check if unitLevelPrice clarifies
        total, bu = to_base(val, unit)
        return (total, bu, cnt, cnt > 1)

    # Pattern 4: simple "<num> <unit>"
    m = re.search(r"(\d+(?:\.\d+)?)\s*(kg|g|gm|gms|l|ltr|litre|ml|pc|pcs|piece|pieces|packs?|sachets?|pouches?|bags?|bars?|cakes?)", s)
    if m:
        val, unit = float(m.group(1)), m.group(2)
        total, bu = to_base(val, unit)
        # Check if "pack of N" appears elsewhere
        pm = re.search(r"pack\s+of\s+(\d+)", s)
        cnt = int(pm.group(1)) if pm else 1
        return (total, bu, cnt, cnt > 1)

    return None


def to_base(val: float, unit: str):
    if unit in ("kg",):
        return (val * 1000.0, "g")
    if unit in ("g", "gm", "gms"):
        return (val, "g")
    if unit in ("l", "ltr", "litre"):
        return (val * 1000.0, "ml")
    if unit in ("ml",):
        return (val, "ml")
    return (val, "pc")


def parse_unit_price(ulp: str):
    """Parse Swiggy's own unitLevelPrice string like '18.6/100 g', '95/L', '14/pc'."""
    if not ulp:
        return None
    s = ulp.strip().lower().replace("₹", "").replace("rs.", "").replace("rs", "").strip()
    m = re.match(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)?\s*(kg|g|gm|l|ltr|ml|pc|pcs|piece|unit|pack|bar|sachet|pouch|egg)", s)
    if not m:
        return None
    price = float(m.group(1))
    denom = float(m.group(2)) if m.group(2) else 1.0
    unit = m.group(3)
    if unit == "kg":
        return (price / (denom * 10.0), "per_100g")
    if unit in ("g", "gm"):
        return (price * (100.0 / denom), "per_100g")
    if unit in ("l", "ltr"):
        return (price / (denom * 10.0), "per_100ml")
    if unit == "ml":
        return (price * (100.0 / denom), "per_100ml")
    return (price / denom, "per_pc")


def is_distributable_multipack(q_large: str, q_small: str, name: str, category: str):
    """
    Determine whether the larger pack can be hygienically split into sealed individual units
    among roommates without decanting/opening a single shared container.
    """
    ql = (q_large or "").lower()
    qs = (q_small or "").lower()
    nm = (name or "").lower()
    # Explicit "x N" or "pack of N" where N >= 2
    if re.search(r"(x\s*[2-9]|x\s*\d{2}|[2-9]\s*x|pack\s+of\s+[2-9]|pack\s+of\s+\d{2})", ql):
        return True
    # Multi-pack biscuits/noodles/soaps/beverages/bars often say "pack of N" or "N pcs"
    if any(k in ql for k in ["pcs", "pieces", "pouches", "sachets", "bars", "cans", "bottles"]):
        m = re.search(r"(\d+)", ql)
        if m and int(m.group(1)) >= 2:
            return True
    # Maggi 420g is 6x70g individually wrapped noodles; Yippee 4-pack etc.
    if category == "Instant Noodles" and any(k in nm for k in ["noodles", "maggi", "yippee"]):
        return True
    if category == "Bath & Soap" or "soap" in nm or "bathing bar" in nm:
        # Indian multipack soaps (375g=3x125g, 400g=4x100g, 625g=5x125g, 750g=6x125g) are individually wrapped bars
        return True
    return False


def analyze_instamart():
    path = DATA_DIR / "instamart_live_audit.json"
    data = json.loads(path.read_text())

    seen_products = {}
    for qblock in data["queries"]:
        cat = qblock["category"]
        query = qblock["query"]
        for p in qblock.get("products", []):
            name = (p.get("displayName") or "").strip()
            brand = (p.get("brand") or "").strip()
            # Normalize known Instamart cross-SKU multipack naming splits (e.g. "B4G1 Free", "Pack of 4 X 75g")
            norm_name = re.sub(r"\b(b4g1\s*free|pack\s+of\s+\d+\s*(?:x\s*\d+\s*g)?|bathing\s+bar|bar)\b", "", name.lower())
            norm_name = re.sub(r"\s+", " ", norm_name).strip()
            key = (brand.lower(), norm_name if cat == "Bath & Soap" else name.lower())
            if key not in seen_products:
                seen_products[key] = {
                    "category": cat,
                    "query": query,
                    "brand": brand,
                    "displayName": name,
                    "variations": [],
                }
            # Merge unique variations by quantityDescription + offerPrice
            existing_q = {(v.get("quantityDescription"), v.get("offerPrice")) for v in seen_products[key]["variations"]}
            for v in p.get("variations", []):
                sig = (v.get("quantityDescription"), v.get("offerPrice"))
                if sig not in existing_q:
                    seen_products[key]["variations"].append(v)
                    existing_q.add(sig)

    comparable = []
    total_products = len(seen_products)
    multi_variant_in_stock = 0

    for prod in seen_products.values():
        in_stock_vars = [
            v for v in prod["variations"]
            if v.get("inStock") and v.get("offerPrice") and v.get("offerPrice") > 0
        ]
        if len(in_stock_vars) < 2:
            continue
        multi_variant_in_stock += 1

        parsed = []
        for v in in_stock_vars:
            pq = parse_quantity(v.get("quantityDescription", ""))
            ulp = parse_unit_price(v.get("unitLevelPrice", ""))
            if not pq:
                continue
            qty_base, unit_base, pack_cnt, is_mp = pq
            if qty_base <= 0:
                continue
            # Prefer Swiggy's own unitLevelPrice when available and consistent, else compute
            if ulp:
                unit_price, up_label = ulp
                # Infer actual base qty if Swiggy's description had ambiguous "500 g (Pack of 4)"
                if up_label == "per_100g" and unit_base == "g":
                    inferred_qty = (v["offerPrice"] / unit_price) * 100.0
                    # If inferred qty is close to qty_base * pack_cnt, fix qty_base
                    if pack_cnt > 1 and abs(inferred_qty - qty_base * pack_cnt) / max(inferred_qty, 1) < 0.15:
                        qty_base = qty_base * pack_cnt
                elif up_label == "per_100ml" and unit_base == "ml":
                    inferred_qty = (v["offerPrice"] / unit_price) * 100.0
                    if pack_cnt > 1 and abs(inferred_qty - qty_base * pack_cnt) / max(inferred_qty, 1) < 0.15:
                        qty_base = qty_base * pack_cnt
            else:
                if unit_base in ("g", "ml"):
                    unit_price = (v["offerPrice"] / qty_base) * 100.0
                    up_label = f"per_100{unit_base}"
                else:
                    unit_price = v["offerPrice"] / qty_base
                    up_label = "per_pc"

            parsed.append({
                "qty_desc": v.get("quantityDescription"),
                "qty_base": qty_base,
                "unit_base": unit_base,
                "pack_cnt": pack_cnt,
                "mrp": v.get("mrp"),
                "offerPrice": v.get("offerPrice"),
                "unitLevelPrice_raw": v.get("unitLevelPrice"),
                "unit_price": unit_price,
                "up_label": up_label,
                "maxQuantity": v.get("maxQuantity"),
            })

        # Group by same up_label
        by_unit = {}
        for item in parsed:
            by_unit.setdefault(item["up_label"], []).append(item)

        for up_label, group in by_unit.items():
            # Deduplicate identical qty_base by taking lowest offerPrice
            by_qty = {}
            for item in group:
                qkey = round(item["qty_base"], 1)
                if qkey not in by_qty or item["offerPrice"] < by_qty[qkey]["offerPrice"]:
                    by_qty[qkey] = item
            ordered = sorted(by_qty.values(), key=lambda x: x["qty_base"])
            if len(ordered) < 2:
                continue

            small = ordered[0]
            large = ordered[-1]
            ratio = large["qty_base"] / small["qty_base"]
            if ratio < 1.3:
                continue

            # Unit price savings
            sav_pct = (small["unit_price"] - large["unit_price"]) / small["unit_price"] * 100.0
            # Equivalent single cost for the large pack's quantity
            equiv_small_cost = small["offerPrice"] * ratio
            rupee_saving_for_large = equiv_small_cost - large["offerPrice"]

            # MRP-based savings (to check if promo distorted it)
            mrp_sav_pct = None
            if small["mrp"] and large["mrp"] and small["mrp"] > 0:
                sm_mrp_u = small["mrp"] / small["qty_base"]
                lg_mrp_u = large["mrp"] / large["qty_base"]
                mrp_sav_pct = (sm_mrp_u - lg_mrp_u) / sm_mrp_u * 100.0

            distributable = is_distributable_multipack(
                large["qty_desc"], small["qty_desc"], prod["displayName"], prod["category"]
            )

            comparable.append({
                "category": prod["category"],
                "brand": prod["brand"],
                "displayName": prod["displayName"],
                "small_pack": small["qty_desc"],
                "small_qty_base": round(small["qty_base"], 1),
                "small_mrp": small["mrp"],
                "small_price": small["offerPrice"],
                "small_unit_price": round(small["unit_price"], 2),
                "large_pack": large["qty_desc"],
                "large_qty_base": round(large["qty_base"], 1),
                "large_mrp": large["mrp"],
                "large_price": large["offerPrice"],
                "large_unit_price": round(large["unit_price"], 2),
                "unit_label": up_label,
                "size_ratio": round(ratio, 2),
                "equiv_small_cost": round(equiv_small_cost, 2),
                "rupee_saving": round(rupee_saving_for_large, 2),
                "savings_pct": round(sav_pct, 2),
                "mrp_savings_pct": round(mrp_sav_pct, 2) if mrp_sav_pct is not None else None,
                "distributable_sealed_multipack": distributable,
                "large_max_qty": large["maxQuantity"],
                "num_in_stock_variants": len(ordered),
            })

    # Write detailed CSV of all comparable SKUs
    csv_path = DATA_DIR / "instamart_comparable_skus.csv"
    if comparable:
        with csv_path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(comparable[0].keys()))
            writer.writeheader()
            writer.writerows(sorted(comparable, key=lambda r: (r["category"], -r["savings_pct"])))

    def summarize(rows, label):
        if not rows:
            return {"label": label, "n": 0}
        pcts = [r["savings_pct"] for r in rows]
        pos = [r for r in rows if r["savings_pct"] > 0.5]
        meaningful_5 = [r for r in rows if r["savings_pct"] >= 5.0]
        meaningful_10 = [r for r in rows if r["savings_pct"] >= 10.0]
        negative = [r for r in rows if r["savings_pct"] < -0.5]
        zero_band = [r for r in rows if -0.5 <= r["savings_pct"] <= 0.5]
        tot_equiv = sum(r["equiv_small_cost"] for r in rows)
        tot_large = sum(r["large_price"] for r in rows)
        w_avg = (tot_equiv - tot_large) / tot_equiv * 100.0 if tot_equiv > 0 else 0.0
        return {
            "label": label,
            "n": len(rows),
            "pct_any_savings_gt_0.5pct": round(len(pos) / len(rows) * 100, 1),
            "count_any_savings": len(pos),
            "pct_ge_5pct": round(len(meaningful_5) / len(rows) * 100, 1),
            "count_ge_5pct": len(meaningful_5),
            "pct_ge_10pct": round(len(meaningful_10) / len(rows) * 100, 1),
            "count_ge_10pct": len(meaningful_10),
            "pct_zero_diff": round(len(zero_band) / len(rows) * 100, 1),
            "count_zero_diff": len(zero_band),
            "pct_more_expensive_large": round(len(negative) / len(rows) * 100, 1),
            "count_more_expensive_large": len(negative),
            "median_savings_pct": round(statistics.median(pcts), 2),
            "mean_savings_pct": round(statistics.mean(pcts), 2),
            "weighted_avg_savings_pct": round(w_avg, 2),
            "min_savings_pct": round(min(pcts), 2),
            "max_savings_pct": round(max(pcts), 2),
            "median_rupee_saving_per_large_pack": round(statistics.median([r["rupee_saving"] for r in rows]), 2),
            "mean_rupee_saving_per_large_pack": round(statistics.mean([r["rupee_saving"] for r in rows]), 2),
        }

    dist_rows = [r for r in comparable if r["distributable_sealed_multipack"]]
    single_container_rows = [r for r in comparable if not r["distributable_sealed_multipack"]]

    # Category breakdown
    by_cat = {}
    for r in comparable:
        by_cat.setdefault(r["category"], []).append(r)
    cat_summary = {c: summarize(rows, c) for c, rows in sorted(by_cat.items())}

    summary = {
        "location": data["location"],
        "timestamp": data["startedAt"],
        "total_unique_products_scanned": total_products,
        "products_with_2plus_instock_variants": multi_variant_in_stock,
        "exact_comparable_pairs": len(comparable),
        "all_comparable": summarize(comparable, "All Comparable Multi-Variant Products"),
        "distributable_sealed_multipacks": summarize(dist_rows, "Sealed Individually Distributable Multipacks Only"),
        "unsplittable_larger_containers": summarize(single_container_rows, "Larger Single Containers (Requires Decanting/Sharing)"),
        "by_category": cat_summary,
        "top_10_savings": sorted(comparable, key=lambda r: -r["savings_pct"])[:10],
        "bottom_10_savings": sorted(comparable, key=lambda r: r["savings_pct"])[:10],
    }

    (DATA_DIR / "instamart_audit_summary.json").write_text(json.dumps(summary, indent=2))
    return summary, comparable


def analyze_dineout():
    path = DATA_DIR / "dineout_live_audit.json"
    data = json.loads(path.read_text())
    # Also include existing cafe search from swiggy-mcp/data if present
    cafe_path = ROOT / "swiggy-mcp" / "data" / "dineout-nmims-cafe.json"
    all_rests = {}
    sources = dict(data["searches"])
    if cafe_path.exists():
        sources["cafe_existing"] = json.loads(cafe_path.read_text())

    for q, res in sources.items():
        for r in (res.get("restaurants") or []):
            rid = str(r.get("id"))
            if rid not in all_rests:
                dist_str = r.get("distance", "")
                m_d = re.search(r"(\d+(?:\.\d+)?)", dist_str)
                dist_km = float(m_d.group(1)) if m_d else None
                c2_str = r.get("costForTwo", "")
                m_c = re.search(r"(\d+)", c2_str.replace(",", ""))
                c2 = int(m_c.group(1)) if m_c else None
                offers = [o.get("offerTitle") for o in (r.get("offers") or []) if o.get("offerTitle")]
                all_rests[rid] = {
                    "id": rid,
                    "name": r.get("name"),
                    "locality": r.get("locality"),
                    "distance_km": dist_km,
                    "costForTwo": c2,
                    "costPerHead": round(c2 / 2) if c2 else None,
                    "rating": (r.get("rating") or {}).get("value"),
                    "offers": offers,
                }

    rest_list = list(all_rests.values())
    dists = [r["distance_km"] for r in rest_list if r["distance_km"] is not None]
    costs = [r["costForTwo"] for r in rest_list if r["costForTwo"] is not None]

    walkable_1km = [r for r in rest_list if r["distance_km"] is not None and r["distance_km"] <= 1.0]
    near_2km = [r for r in rest_list if r["distance_km"] is not None and r["distance_km"] <= 2.0]
    budget_600 = [r for r in rest_list if r["costForTwo"] is not None and r["costForTwo"] <= 600]
    budget_800 = [r for r in rest_list if r["costForTwo"] is not None and r["costForTwo"] <= 800]
    has_offer = [r for r in rest_list if r["offers"]]

    # Inspect slots for off-peak (3-5 PM) availability and deals
    slot_audit = []
    for sitem in data.get("closestSlots", []):
        slots_obj = sitem.get("slots") or {}
        # Dig into structure flexibly
        raw_str = json.dumps(slots_obj)
        has_3_to_5 = any(t in raw_str for t in ["03:00 PM", "03:30 PM", "04:00 PM", "04:30 PM", "3:00 PM", "4:00 PM"])
        # Extract unique deal titles
        deal_titles = sorted(set(re.findall(r'"title":\s*"([^"]+)"', raw_str)))
        # Extract slot summaries if available
        slot_audit.append({
            "name": sitem.get("name"),
            "locality": sitem.get("locality"),
            "distance": sitem.get("distance"),
            "costForTwo": sitem.get("costForTwo"),
            "listing_offers": [o.get("offerTitle") for o in (sitem.get("offers") or [])],
            "has_3pm_to_5pm_slots": has_3_to_5,
            "slot_deal_titles_sample": deal_titles[:8],
            "error": slots_obj.get("_error") or slots_obj.get("error"),
        })

    summary = {
        "location": data["location"],
        "timestamp": data["timestamp"],
        "unique_restaurants_found": len(rest_list),
        "median_distance_km": round(statistics.median(dists), 2) if dists else None,
        "min_distance_km": min(dists) if dists else None,
        "walkable_le_1km_count": len(walkable_1km),
        "near_le_2km_count": len(near_2km),
        "median_cost_for_two": round(statistics.median(costs)) if costs else None,
        "median_cost_per_head": round(statistics.median(costs) / 2) if costs else None,
        "budget_le_600_for_two_count": len(budget_600),
        "budget_le_800_for_two_count": len(budget_800),
        "already_has_dineout_offer_count": len(has_offer),
        "already_has_dineout_offer_pct": round(len(has_offer) / len(rest_list) * 100, 1) if rest_list else 0,
        "closest_10_restaurants": sorted(rest_list, key=lambda r: r["distance_km"] if r["distance_km"] is not None else 99)[:10],
        "slot_audit": slot_audit,
    }
    (DATA_DIR / "dineout_audit_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def analyze_food():
    path = DATA_DIR / "food_live_audit.json"
    data = json.loads(path.read_text())
    rests = {}
    for q, res in data["searches"].items():
        for r in (res.get("restaurants") or []):
            rid = str(r.get("id"))
            if rid not in rests:
                c2_str = r.get("costForTwo", "")
                m_c = re.search(r"(\d+)", c2_str.replace(",", ""))
                c2 = int(m_c.group(1)) if m_c else None
                rests[rid] = {
                    "id": rid,
                    "name": r.get("name"),
                    "areaName": r.get("areaName"),
                    "distanceKm": r.get("distanceKm"),
                    "deliveryTimeMinutes": r.get("deliveryTimeMinutes"),
                    "costForTwo": c2,
                    "costPerHead": round(c2 / 2) if c2 else None,
                    "avgRating": r.get("avgRating"),
                    "freeDelivery": r.get("freeDelivery"),
                }
    rlist = list(rests.values())
    costs = [r["costForTwo"] for r in rlist if r["costForTwo"]]
    summary = {
        "location": data["location"],
        "timestamp": data["timestamp"],
        "unique_restaurants": len(rlist),
        "median_cost_for_two": round(statistics.median(costs)) if costs else None,
        "median_cost_per_head": round(statistics.median(costs) / 2) if costs else None,
        "min_cost_for_two": min(costs) if costs else None,
        "restaurants_le_300_for_two": len([r for r in rlist if r["costForTwo"] and r["costForTwo"] <= 300]),
        "sample": sorted(rlist, key=lambda r: r["costForTwo"] or 9999)[:12],
    }
    (DATA_DIR / "food_audit_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    im_sum, im_rows = analyze_instamart()
    do_sum = analyze_dineout()
    fd_sum = analyze_food()

    print("=== INSTAMART AUDIT SUMMARY ===")
    print(json.dumps({k: v for k, v in im_sum.items() if k not in ("top_10_savings", "bottom_10_savings", "by_category")}, indent=2))
    print("\n=== BY CATEGORY ===")
    for cat, stats in im_sum["by_category"].items():
        print(f"  {cat:25s} | n={stats['n']:2d} | med={stats['median_savings_pct']:6.2f}% | wAvg={stats['weighted_avg_savings_pct']:6.2f}% | >=5%: {stats['count_ge_5pct']}/{stats['n']} | neg: {stats['count_more_expensive_large']}")
    print("\n=== TOP 10 SAVINGS ===")
    for r in im_sum["top_10_savings"]:
        print(f"  [{r['category']}] {r['displayName'][:42]:42s} | {r['small_pack']} (₹{r['small_price']}) vs {r['large_pack']} (₹{r['large_price']}) | {r['savings_pct']:+.1f}% | dist={r['distributable_sealed_multipack']}")
    print("\n=== BOTTOM 10 SAVINGS ===")
    for r in im_sum["bottom_10_savings"]:
        print(f"  [{r['category']}] {r['displayName'][:42]:42s} | {r['small_pack']} (₹{r['small_price']}) vs {r['large_pack']} (₹{r['large_price']}) | {r['savings_pct']:+.1f}% | dist={r['distributable_sealed_multipack']}")

    print("\n=== DINEOUT AUDIT SUMMARY ===")
    print(json.dumps({k: v for k, v in do_sum.items() if k != "closest_10_restaurants"}, indent=2))
    print("\n=== FOOD AUDIT SUMMARY ===")
    print(json.dumps({k: v for k, v in fd_sum.items() if k != "sample"}, indent=2))
