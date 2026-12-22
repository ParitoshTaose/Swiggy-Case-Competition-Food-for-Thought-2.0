#!/usr/bin/env python3
"""
Part 2 (resilient) of read-only Swiggy MCP audit.
Saves after every query and handles timeouts/429 gracefully.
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
DATA_DIR = ROOT / "archive" / "Gemini Review" / "data"

ADDR_ID = os.environ.get("SWIGGY_ADDR_ID", "")  # Set via env var SWIGGY_ADDR_ID before running
LAT = 19.1035
LNG = 72.8371
LOCATION_LABEL = "Vile Parle West / NMIMS Mumbai area (19.1035, 72.8371)"

MORE_INSTAMART = [
    ("Snacks & Chips", "lays"),
    ("Dairy & Breakfast", "amul milk"),
    ("Dairy & Breakfast", "quaker oats"),
    ("Tea & Coffee", "nescafe coffee"),
    ("Personal Care & Laundry", "surf excel"),
]


def call_mcp(server: str, tool: str, args: dict):
    cmd = [sys.executable, str(SWIGGY_PY), "call", server, tool, json.dumps(args)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=22)
    except subprocess.TimeoutExpired:
        return {"_error": "Timeout after 22s"}
    if proc.returncode != 0:
        return {"_error": proc.stderr.strip() or proc.stdout.strip()}
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"_raw": proc.stdout[:500]}


def main():
    im_path = DATA_DIR / "instamart_live_audit.json"
    im_data = json.loads(im_path.read_text())
    existing_ok = {q["query"]: q for q in im_data["queries"] if not q.get("error")}

    for cat, q in MORE_INSTAMART:
        print(f"[Instamart p2] Searching: {q} ({cat})", flush=True)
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
        existing_ok[q] = {
            "category": cat,
            "query": q,
            "timestamp": datetime.now(timezone.utc).astimezone().isoformat(),
            "productCount": len(cleaned),
            "error": res.get("_error") if isinstance(res, dict) else None,
            "products": cleaned,
        }
        im_data["queries"] = list(existing_ok.values())
        im_data["queryCount"] = len(im_data["queries"])
        im_data["finishedAt"] = datetime.now(timezone.utc).astimezone().isoformat()
        im_path.write_text(json.dumps(im_data, indent=2))
        print(f"  -> {len(cleaned)} products (err={res.get('_error')})", flush=True)
        time.sleep(3.5)

    # Dineout: Vile Parle search + slots for Bayleaf Cafe (1.4km) and Journal (3.6km)
    do_searches = {}
    for q in ["Vile Parle", "fast food"]:
        print(f"[Dineout p2] Searching: {q}", flush=True)
        res = call_mcp("dineout", "search_restaurants_dineout", {
            "latitude": LAT, "longitude": LNG, "query": q, "limit": 15
        })
        do_searches[q] = res
        print(f"  -> {len(res.get('restaurants', []))} restaurants (err={res.get('_error')})", flush=True)
        time.sleep(3.5)

    candidates = [
        ("659310", "Bayleaf Cafe", "Juhu", "1.4 km", "₹1000 for two"),
        ("945107", "Journal", "Santacruz West", "3.6 km", "₹500 for two"),
    ]
    for r in (do_searches.get("Vile Parle", {}).get("restaurants") or []):
        rid = str(r.get("id"))
        if rid not in [c[0] for c in candidates]:
            candidates.append((rid, r.get("name"), r.get("locality"), r.get("distance"), r.get("costForTwo")))
            if len(candidates) >= 4:
                break

    slots_data = []
    for rid, name, loc, dist, c2 in candidates:
        print(f"[Dineout p2] Slots: {name} ({dist}, {c2})", flush=True)
        sl = call_mcp("dineout", "get_available_slots", {
            "restaurantId": rid, "date": "2026-12-21", "latitude": LAT, "longitude": LNG
        })
        slots_data.append({
            "restaurantId": rid,
            "name": name,
            "locality": loc,
            "distance": dist,
            "costForTwo": c2,
            "slots": sl,
        })
        print(f"  -> err={sl.get('_error') if isinstance(sl, dict) else None}", flush=True)
        time.sleep(3.5)

    do_out = {
        "auditType": "dineout_single_campus_point_in_time_audit",
        "location": LOCATION_LABEL,
        "timestamp": datetime.now(timezone.utc).astimezone().isoformat(),
        "searches": do_searches,
        "closestSlots": slots_data,
    }
    (DATA_DIR / "dineout_live_audit.json").write_text(json.dumps(do_out, indent=2))

    # Food: thali
    print("[Food p2] Searching: thali", flush=True)
    fd_res = call_mcp("food", "search_restaurants", {
        "latitude": LAT, "longitude": LNG, "query": "thali"
    })
    print(f"  -> {len(fd_res.get('restaurants', []))} restaurants (err={fd_res.get('_error')})", flush=True)
    fd_out = {
        "auditType": "food_single_campus_point_in_time_audit",
        "location": LOCATION_LABEL,
        "timestamp": datetime.now(timezone.utc).astimezone().isoformat(),
        "searches": {"thali": fd_res},
    }
    (DATA_DIR / "food_live_audit.json").write_text(json.dumps(fd_out, indent=2))
    print("ALL DONE!", flush=True)


if __name__ == "__main__":
    main()
