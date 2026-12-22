#!/usr/bin/env python3
"""
Independent audit of the swiggy-campus.html ₹888 sample basket and
5-baseline Total Landed Cost comparison using live Instamart catalogue data
(Vile Parle West / NMIMS Mumbai, 20 Dec 2026) and published Swiggy fee ranges.
"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

# Published fee parameters (2025-2026 verified via Business Standard / Financial Express / Angel One)
FEES = {
    "delivery_non_one_under_199": 30,     # ₹30-35 typical non-member delivery fee
    "delivery_non_one_over_199": 25,      # ₹25-30 typical non-member delivery fee on mid-basket
    "delivery_one_over_199": 0,           # Free delivery >= ₹199 for Swiggy One / One Lite (₹1 for 3 mo via Student Rewards)
    "delivery_one_under_199": 25,         # Under ₹199 threshold, delivery still charged
    "handling_fee": 10,                   # ₹6-15 non-refundable handling fee per order (midpoint ₹10)
    "small_cart_fee_under_199": 15,       # ₹15-20 small cart fee on sub-₹199 orders
    "maxxsaver_threshold": 999,           # Auto discount kicks in at ₹999+
    "maxxsaver_est_discount": 60,         # Conservative ₹50-₹75 auto Maxxsaver savings at ₹1,000 cart (illustrative proxy)
}

def audit_html_basket():
    """
    HTML sample basket (swiggy-campus.html line 85):
      4 roommates, equal share:
      - Noodles:  Singles ₹168 -> Group ₹144 (Saved ₹24 = 14.3%)
      - Soap:     Singles ₹240 -> Group ₹200 (Saved ₹40 = 16.7%)
      - Biscuits: Singles ₹180 -> Group ₹150 (Saved ₹30 = 16.7%)
      - Juice:    Singles ₹300 -> Group ₹250 (Saved ₹50 = 16.7%)
      Total:      Singles ₹888 -> Group ₹744 (Saved ₹144 = 16.22%, ₹36/student)

    Now compare against LIVE Instamart prices at NMIMS Vile Parle West (20 Dec 2026)
    for realistic equivalent 4-student baskets:
      Scenario A (Typical Brand-Matched Hostel Basket — real live SKUs):
        - Maggi 2-Min 420g (6-pack) x 2 singles = ₹158 vs 420g x 2 multipack = ₹156 -> Saved ₹2 (1.3%)
          OR Maggi 280g (4-pack) x 4 = ₹240 vs 560g x 2 = ₹216 -> Saved ₹24 (10.0%) [Note: 1.12kg noodles = 16 cakes]
        - Dove Cream Beauty 100g x 5 = ₹295 vs Dove B4G1 625g (5x125g) = ₹331 (unit: ₹59/100g vs ₹52.96/100g -> ₹37.7 equiv saving, 10.2%)
          OR Dettol Original 400g (4 bars) = ₹164 (smallest pack IS already 4 bars!) vs 750g = ₹268 (unit saving 12.8%, or ₹0 if buying 4 bars = 1 each)
        - Parle-G 250g x 3 = ₹90 vs 250g x 3 multipack = ₹90 -> Saved ₹0 (0.0%)
          OR Good Day Butter 150g x 3 = ₹75 vs 150g x 3 multipack = ₹75 -> Saved ₹0 (0.0%)
          OR Oreo 459g x 2 = ₹220 vs multipack = ₹191 -> Saved ₹29 (13.2%) [nearly 1kg of Oreos]
        - Real Fruit Power Mixed Fruit 1L x 2 = ₹234 vs 1L x 2 multipack = ₹231 -> Saved ₹3 (1.3%)
          OR Real Activ Orange 1L x 3 = ₹405 vs 1L x 3 multipack = ₹405 -> Saved ₹0 (0.0%)
    """
    live_realistic_basket = [
        {"item": "Maggi 2-Min Noodles (420g x 2 = 840g)", "singles": 158, "multipack": 156, "note": "Live: ₹79 x 2 vs ₹156 (1.3%)"},
        {"item": "Dettol Original Soap (400g = 4 bars)", "singles": 164, "multipack": 164, "note": "Live: Smallest SKU is ALREADY 4-pack (0.0% incremental)"},
        {"item": "Britannia Good Day Butter (150g x 3)", "singles": 75, "multipack": 75, "note": "Live: ₹25 x 3 vs ₹75 (0.0%)"},
        {"item": "Real Mixed Fruit Juice (1L x 2)", "singles": 234, "multipack": 231, "note": "Live: ₹117 x 2 vs ₹231 (1.3%)"},
        {"item": "Coca-Cola 300ml Can (x 4)", "singles": 180, "multipack": 176, "note": "Live: ₹45 x 4 vs ₹176 (2.2%)"},
        {"item": "Parle-G Glucose (250g x 3)", "singles": 90, "multipack": 90, "note": "Live: ₹30 x 3 vs ₹90 (0.0%)"},
    ]
    tot_s = sum(i["singles"] for i in live_realistic_basket)
    tot_m = sum(i["multipack"] for i in live_realistic_basket)
    pack_saving = tot_s - tot_m

    # Also model a "Cherry-Picked Best-Case Live Basket" (students ONLY buy SKUs that happen to have >10% pack arbitrage)
    live_best_case_basket = [
        {"item": "Maggi 2-Min Noodles (280g x 4 vs 560g x 2)", "singles": 240, "multipack": 216, "note": "Live: +10.0%"},
        {"item": "Hide & Seek Choco Chip (100g x 4 vs 200g x 2)", "singles": 100, "multipack": 80, "note": "Live: +20.0%"},
        {"item": "Coca-Cola Zero 750ml (x 4)", "singles": 148, "multipack": 124, "note": "Live: +16.2%"},
        {"item": "Real Activ Cranberry 1L (x 2)", "singles": 320, "multipack": 275, "note": "Live: +14.1%"},
    ]
    bc_s = sum(i["singles"] for i in live_best_case_basket)
    bc_m = sum(i["multipack"] for i in live_best_case_basket)

    # 5-Baseline Total Landed Cost Comparison on ₹901 realistic live basket (₹225.25/student)
    # Note: 4 individual orders of ₹225 each are ABOVE ₹199!
    # Wait: what if 4 individual orders are ₹225 each WITH Swiggy One (Student Rewards ₹1/3mo) vs WITHOUT Swiggy One?
    baselines = {
        "1a_four_individual_orders_no_swiggy_one": {
            "goods": tot_s,
            "fees": 4 * (FEES["delivery_non_one_over_199"] + FEES["handling_fee"]),  # 4 * (25+10) = 140
            "total": tot_s + 140,
            "per_student": round((tot_s + 140) / 4, 2),
        },
        "1b_four_individual_orders_with_swiggy_one": {
            "goods": tot_s,
            "fees": 4 * (FEES["delivery_one_over_199"] + FEES["handling_fee"]),  # 4 * (0+10) = 40
            "total": tot_s + 40,
            "per_student": round((tot_s + 40) / 4, 2),
        },
        "2_one_manual_shared_cart_singles_swiggy_one": {
            "goods": tot_s,
            "fees": 1 * (FEES["delivery_one_over_199"] + FEES["handling_fee"]),  # 10
            "total": tot_s + 10,
            "per_student": round((tot_s + 10) / 4, 2),
            "note": "Students ALREADY do this manually on WhatsApp/one phone! Saves ₹30 (with One) or ₹130 (no One) vs 4 orders WITHOUT multipack matching.",
        },
        "3_shared_cart_plus_maxxsaver_topup_to_999": {
            "goods": tot_s,
            "fees": 10,
            "est_discount": -FEES["maxxsaver_est_discount"],
            "total": tot_s + 10 - FEES["maxxsaver_est_discount"],
            "per_student": round((tot_s + 10 - FEES["maxxsaver_est_discount"]) / 4, 2),
            "note": "Adding ₹98 of essentials triggers existing Instamart Maxxsaver (>=₹999), saving ~₹50-75 automatically.",
        },
        "4_proposed_bulk_buy_multipack_realistic_live": {
            "goods": tot_m,
            "fees": 10,
            "total": tot_m + 10,
            "per_student": round((tot_m + 10) / 4, 2),
            "incremental_saving_vs_manual_shared_cart_total": tot_s - tot_m,
            "incremental_saving_vs_manual_shared_cart_per_student": round((tot_s - tot_m) / 4, 2),
        },
        "4b_proposed_bulk_buy_cherry_picked_live": {
            "goods_singles": bc_s,
            "goods_multipack": bc_m,
            "fees": 10,
            "total": bc_m + 10,
            "per_student": round((bc_m + 10) / 4, 2),
            "incremental_saving_vs_manual_shared_cart_total": bc_s - bc_m,
            "incremental_saving_vs_manual_shared_cart_per_student": round((bc_s - bc_m) / 4, 2),
        },
        "5_offline_kirana_dmart_proxy": {
            "goods_est_kirana_mrp": round(tot_s * 1.05),  # Kirana charges near MRP, 0 delivery fee
            "goods_est_dmart": round(tot_s * 0.90),       # D-Mart 7-12% below MRP, + auto/travel ₹60-100
            "note": "Proxy benchmark (not MCP-verified): Kirana sells at MRP (0 fee, instant); D-Mart cheaper by ~5-10% on bulk but requires ₹60-100 travel + 45-60 min.",
        },
    }

    res = {
        "html_claimed_basket": {"singles": 888, "multipack": 744, "saved": 144, "pct": 16.22, "per_student": 36.0},
        "live_realistic_basket": {
            "items": live_realistic_basket,
            "singles": tot_s,
            "multipack": tot_m,
            "saved": pack_saving,
            "pct": round(pack_saving / tot_s * 100, 2),
            "per_student": round(pack_saving / 4, 2),
        },
        "live_cherry_picked_basket": {
            "items": live_best_case_basket,
            "singles": bc_s,
            "multipack": bc_m,
            "saved": bc_s - bc_m,
            "pct": round((bc_s - bc_m) / bc_s * 100, 2),
            "per_student": round((bc_s - bc_m) / 4, 2),
        },
        "five_baselines_total_landed_cost": baselines,
    }
    (DATA_DIR / "basket_landed_cost_audit.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    audit_html_basket()
