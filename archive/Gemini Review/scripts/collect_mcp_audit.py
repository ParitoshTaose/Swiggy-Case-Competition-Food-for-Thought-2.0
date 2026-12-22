#!/usr/bin/env python3
"""
Read-only Swiggy MCP catalogue & venue audit script for Food for Thought 2.0
Investment Committee Stress Test.

Location: Vile Parle West / NMIMS Mumbai area (19.1035, 72.8371)
Mode: Strictly read-only (search_products, search_restaurants_dineout,
      get_available_slots, search_restaurants). No cart, order, or booking calls.
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SWIGGY_PY = ROOT / "swiggy-mcp" / "swiggy.py"
OUT_DIR = ROOT / "archive" / "Gemini Review" / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ADDR_ID = os.environ.get("SWIGGY_ADDR_ID", "")  # Set via env var SWIGGY_ADDR_ID before running
LAT = 19.1035
LNG = 72.8371
LOCATION_LABEL = "Vile Parle West / NMIMS Mumbai area (19.1035, 72.8371)"

INSTAMART_QUERIES = [
    ("Instant Noodles", "maggi"),
    ("Instant Noodles", "yippee noodles"),
    ("Biscuits & Cookies", "parle g"),
    ("Biscuits & Cookies", "oreo"),
    ("Biscuits & Cookies", "good day biscuits"),
    ("Biscuits & Cookies", "hide and seek"),
    ("Biscuits & Cookies", "dark fantasy"),
    ("Bath & Soap", "dettol soap"),
    ("Bath & Soap", "dove soap"),
    ("Bath & Soap", "pears soap"),
    ("Bath & Soap", "lifebuoy soap"),
    ("Beverages & Juice", "real juice"),
    ("Beverages & Juice", "tropicana"),
    ("Beverages & Juice", "coca cola"),
    ("Beverages & Juice", "red bull"),
    ("Beverages & Juice", "paper boat"),
    ("Snacks & Chips", "lays"),
    ("Snacks & Chips", "kurkure"),
    ("Snacks & Chips", "haldiram bhujia"),
    ("Dairy & Breakfast", "amul milk"),
    ("Dairy & Breakfast", "quaker oats"),
    ("Dairy & Breakfast", "peanut butter"),
    ("Dairy & Breakfast", "kelloggs cornflakes"),
    ("Tea & Coffee", "nescafe coffee"),
    ("Tea & Coffee", "red label tea"),
    ("Personal Care & Laundry", "colgate toothpaste"),
    ("Personal Care & Laundry", "surf excel"),
    ("Personal Care & Laundry", "head and shoulders shampoo"),
    ("Hostel Staples", "eggs"),
    ("Hostel Staples", "bread"),
]


def call_mcp(server: str, tool: str, args: dict):
    cmd = [sys.executable, str(SWIGGY_PY), "call", server, tool, json.dumps(args)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if proc.returncode != 0:
        return {"_error": proc.stderr.strip() or proc.stdout.strip()}
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"_raw": proc.stdout[:500]}


def run_instamart_audit():
    ts = datetime.now(timezone.utc).astimezone().isoformat()
    results = []
    for category, q in INSTAMART_QUERIES:
        print(f"[Instamart] Searching: {q} ({category})", flush=True)
        res = call_mcp("instamart", "search_products", {"addressId": ADDR_ID, "query": q})
        products = res.get("products", []) if isinstance(res, dict) else []
        cleaned = []
        for p in products:
            vars_clean = []
            for v in p.get("variations", []) or []:
                price = v.get("price") or {}
                vars_clean.append({
                    "displayName": v.get("displayName"),
                    "brandName": v.get("brandName"),
                    "quantityDescription": v.get("quantityDescription"),
                    "mrp": price.get("mrp"),
                    "offerPrice": price.get("offerPrice"),
                    "unitLevelPrice": price.get("unitLevelPrice"),
                    "inStock": v.get("isInStockAndAvailable", v.get("variantInStock")),
                    "maxQuantity": v.get("maxQuantity"),
                    "sla": (v.get("sla") or {}).get("value"),
                })
            cleaned.append({
                "displayName": p.get("displayName"),
                "brand": p.get("brand"),
                "inStock": p.get("inStock"),
                "isPromoted": p.get("isPromoted"),
                "variations": vars_clean,
            })
        results.append({
            "category": category,
            "query": q,
            "timestamp": datetime.now(timezone.utc).astimezone().isoformat(),
            "productCount": len(cleaned),
            "error": res.get("_error") if isinstance(res, dict) else None,
            "products": cleaned,
        })
        time.sleep(0.45)

    out = {
        "auditType": "instamart_single_campus_point_in_time_audit",
        "location": LOCATION_LABEL,
        "startedAt": ts,
        "finishedAt": datetime.now(timezone.utc).astimezone().isoformat(),
        "queryCount": len(results),
        "queries": results,
    }
    out_path = OUT_DIR / "instamart_live_audit.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path}", flush=True)


def run_dineout_audit():
    ts = datetime.now(timezone.utc).astimezone().isoformat()
    searches = {}
    for q in ["Vile Parle", "Juhu", "fast food", "pizza"]:
        print(f"[Dineout] Searching: {q}", flush=True)
        res = call_mcp("dineout", "search_restaurants_dineout", {
            "latitude": LAT, "longitude": LNG, "query": q, "limit": 15
        })
        searches[q] = res
        time.sleep(0.5)

    # Pick up to 5 closest distinct restaurants (< 3.5 km) to inspect real slots & off-peak deals
    seen = {}
    for q, res in searches.items():
        for r in (res.get("restaurants") or []):
            rid = str(r.get("id"))
            dist_str = r.get("distance", "99 km")
            try:
                dist = float(dist_str.split()[0])
            except Exception:
                dist = 99.0
            if rid not in seen or dist < seen[rid]["dist"]:
                seen[rid] = {"restaurant": r, "dist": dist, "query": q}

    closest = sorted(seen.values(), key=lambda x: x["dist"])[:6]
    slots_data = []
    for item in closest:
        r = item["restaurant"]
        rid = str(r.get("id"))
        print(f"[Dineout] Slots for {r.get('name')} ({r.get('distance')}, {r.get('costForTwo')})", flush=True)
        slots = call_mcp("dineout", "get_available_slots", {
            "restaurantId": rid, "date": "2026-12-21", "latitude": LAT, "longitude": LNG
        })
        slots_data.append({
            "restaurantId": rid,
            "name": r.get("name"),
            "locality": r.get("locality"),
            "distance": r.get("distance"),
            "costForTwo": r.get("costForTwo"),
            "rating": r.get("rating"),
            "offers": r.get("offers"),
            "slots": slots,
        })
        time.sleep(0.5)

    out = {
        "auditType": "dineout_single_campus_point_in_time_audit",
        "location": LOCATION_LABEL,
        "timestamp": ts,
        "searches": searches,
        "closestSlots": slots_data,
    }
    out_path = OUT_DIR / "dineout_live_audit.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path}", flush=True)


def run_food_audit():
    ts = datetime.now(timezone.utc).astimezone().isoformat()
    searches = {}
    for q in ["thali", "meal box", "combo"]:
        print(f"[Food] Searching: {q}", flush=True)
        res = call_mcp("food", "search_restaurants", {
            "latitude": LAT, "longitude": LNG, "query": q
        })
        searches[q] = res
        time.sleep(0.5)
    out = {
        "auditType": "food_single_campus_point_in_time_audit",
        "location": LOCATION_LABEL,
        "timestamp": ts,
        "searches": searches,
    }
    out_path = OUT_DIR / "food_live_audit.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path}", flush=True)


if __name__ == "__main__":
    run_instamart_audit()
    run_dineout_audit()
    run_food_audit()
