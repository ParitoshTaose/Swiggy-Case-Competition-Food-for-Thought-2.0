#!/usr/bin/env python3
"""
Quantitative Business Models, Sensitivity Analysis, and Multi-Rubric Scoring Engine
for Swiggy Food for Thought 2.0 Investment Committee Review.

All verified inputs, proxy benchmarks, and hypothetical assumptions are explicitly tagged.
Generates:
  - Gemini Review/swiggy-economics.csv
  - Gemini Review/data/models_and_scores.json
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "archive" / "Gemini Review"
DATA_DIR = OUT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. QUANTITATIVE UNIT ECONOMICS MODELS (TOP 3 + KILLED BASELINE AUDIT)
# ---------------------------------------------------------------------------
# Verified macro anchors:
#   - AISHE India Higher Education total enrolment: ~45,000,000 students (4.5 Cr), 48,246 colleges, 1,289 universities (1,069 with hostels)
#   - Outstation / hostel + PG student market: ~11,500,000 students (CBRE/Colliers proxy)
#   - Swiggy Campus Streaks footprint: 4,800 campuses (Sep 2025 verified)
#   - Swiggy FY26 Q4 actuals: Food GOV ₹9,005 Cr (Adj EBITDA 3.3% GOV), Instamart GOV ₹7,881 Cr (AOV ₹700, CM -1.8% GOV), Dineout GOV ₹1,245 Cr (Adj EBITDA 0.8% GOV, 52k restaurants)
#
# All models are built on a consistent 100-campus Year-1 rollout (with explicit 10 / 100 / 1,000 campus scaling outputs).

def calc_campus_bulk(p):
    """
    Model 1: Swiggy Campus Bulk (Refined Society & Club Orders)
    Vertical: B2B2C Bulk Food + Refreshments (Swiggy for Work + XL Fleet)
    Unit of demand: Active college clubs/societies per campus ordering catered event meals.
    """
    campuses = p["campuses"]
    clubs_per_campus = p["clubs_per_campus"]
    addressable_clubs = campuses * clubs_per_campus
    eligible_clubs = addressable_clubs * p["eligible_pct"]          # Clubs running catered events >= ₹5k
    adopted_clubs = eligible_clubs * p["adoption_pct"]
    active_clubs = adopted_clubs * p["activation_pct"] * p["retention_6m_pct"]
    orders_per_club_yr = p["events_per_club_yr"]
    annual_orders = active_clubs * orders_per_club_yr

    aov = p["avg_pax"] * p["price_per_pax"]                         # e.g., 65 pax * ₹165 = ₹10,725
    gross_gmv = annual_orders * aov
    cannib_gmv = gross_gmv * p["cannibalisation_pct"]               # Near-zero (offline caterers)
    inc_gmv = gross_gmv - cannib_gmv

    # Revenue per order: negotiated bulk commission + XL Fleet delivery fee + GST-invoice/platform fee
    rev_per_order = aov * p["take_rate_pct"] + p["xl_delivery_fee_charged"]
    inc_rev = (inc_gmv / aov) * rev_per_order if aov else 0

    # Variable fulfilment costs per order: XL fleet payout + PG (~1.8%) + dedicated bulk QA/ops + wastage/SLA credit buffer
    var_cost_per_order = (
        p["xl_fleet_cost"]
        + aov * p["pg_cost_pct"]
        + p["ops_support_per_order"]
        + aov * p["sla_refund_pct"]
    )
    incentive_per_order = aov * p["incentive_pct"]

    cm_per_order = rev_per_order - var_cost_per_order - incentive_per_order
    # Note: cannibalised orders lose standard food EBITDA (~3.3% of AOV)
    cannib_cm_drag = cannib_gmv * 0.033
    total_inc_cm = (inc_gmv / aov) * cm_per_order - cannib_cm_drag if aov else 0

    # Fixed annual campus onboarding & B2B portal overhead (scales sub-linearly)
    fixed_ops = p["fixed_tech_ops_annual"] + campuses * p["fixed_campus_acct_mgmt"]
    net_ebitda = total_inc_cm - fixed_ops

    # Break-even orders & adoption to cover fixed_ops
    be_orders = fixed_ops / cm_per_order if cm_per_order > 0 else float("inf")
    be_adoption_pct = (
        be_orders / (eligible_clubs * p["activation_pct"] * p["retention_6m_pct"] * orders_per_club_yr)
        if cm_per_order > 0 and eligible_clubs > 0 else float("inf")
    )
    be_freq = (
        be_orders / active_clubs if cm_per_order > 0 and active_clubs > 0 else float("inf")
    )

    return {
        "addressable_units": round(addressable_clubs),
        "eligible_units": round(eligible_clubs),
        "adopted_units": round(adopted_clubs),
        "active_retained_units": round(active_clubs),
        "annual_orders": round(annual_orders),
        "aov": round(aov, 2),
        "gross_gmv_cr": round(gross_gmv / 1e7, 2),
        "inc_gmv_cr": round(inc_gmv / 1e7, 2),
        "rev_per_order": round(rev_per_order, 2),
        "var_cost_per_order": round(var_cost_per_order, 2),
        "incentive_per_order": round(incentive_per_order, 2),
        "cm_per_order": round(cm_per_order, 2),
        "cm_pct_gmv": round((total_inc_cm / inc_gmv * 100) if inc_gmv else 0, 2),
        "inc_rev_cr": round(inc_rev / 1e7, 2),
        "inc_cm_cr": round(total_inc_cm / 1e7, 2),
        "fixed_ops_cr": round(fixed_ops / 1e7, 2),
        "net_ebitda_cr": round(net_ebitda / 1e7, 2),
        "be_adoption_pct": round(be_adoption_pct * 100, 2) if be_adoption_pct != float("inf") else None,
        "be_freq_per_yr": round(be_freq, 2) if be_freq != float("inf") else None,
    }


def calc_care_wallet(p):
    """
    Model 2: Swiggy Care Wallet (Overlooked #3 — Parent-Funded Weekly-Drip Allowance & Exam Care Packs)
    Vertical: Cross-Vertical Prepaid Wallet (Swiggy Money driving incremental Food + Instamart orders)
    Unit of demand: Outstation hostel/PG students funded by parents.
    """
    campuses = p["campuses"]
    students_per_campus = p["students_per_campus"]
    addressable_students = campuses * students_per_campus
    eligible_students = addressable_students * p["outstation_eligible_pct"]
    adopted_students = eligible_students * p["adoption_pct"]
    active_students = adopted_students * p["activation_pct"] * p["retention_6m_pct"]

    # Wallet shifts existing Zomato/Blinkit/Zepto/offline spend onto Swiggy (incremental orders/month)
    # Plus existing Swiggy orders that move from UPI to Swiggy Money (cannibalisation / non-incremental)
    total_orders_per_student_yr = p["wallet_orders_per_month"] * 12
    annual_orders = active_students * total_orders_per_student_yr
    aov = p["blended_aov"]
    gross_gmv = annual_orders * aov

    # Only incremental share (won from Zomato/Blinkit/Zepto + Week 3-4 frequency lift) is truly new GMV
    inc_share = 1.0 - p["cannibalisation_pct"]
    inc_gmv = gross_gmv * inc_share
    inc_orders = annual_orders * inc_share

    # Blended Food (60%) + Instamart (40%) incremental economics
    # Verified anchors: Food net take ~22% + customer fees, variable delivery+PG ~17.5% -> ~4.5% pre-fixed CM;
    # Instamart CM -1.8% in Q4 FY26 on ₹700 AOV, improving to +1-2% on ₹600+ non-subsidized weekly grocery baskets.
    rev_per_order = aov * p["blended_take_rate_pct"]
    var_cost_per_order = aov * p["blended_var_cost_pct"]
    incentive_per_order = aov * p["incentive_pct"]  # Near-zero (parent-funded!)

    # Plus Swiggy Money float income (4.5% annual yield on average 15-day rolling balance) + UPI-vs-wallet PG saving (~0.4% on ALL wallet GMV!)
    avg_float_per_student = p["monthly_load_inr"] * 0.45
    float_income_total = active_students * avg_float_per_student * p["float_yield_pct"]
    pg_savings_on_existing = (gross_gmv * p["cannibalisation_pct"]) * p["wallet_pg_saving_pct"]

    cm_per_inc_order = rev_per_order - var_cost_per_order - incentive_per_order
    # On cannibalized orders, Swiggy doesn't lose margin (just shifts payment rail from UPI to Swiggy Money and SAVES PG/discount!)
    # Subtract any incentive paid on cannibalized orders!
    incentive_drag_on_existing = (annual_orders * p["cannibalisation_pct"]) * incentive_per_order
    total_inc_cm = inc_orders * cm_per_inc_order + float_income_total + pg_savings_on_existing - incentive_drag_on_existing

    fixed_ops = p["fixed_tech_ppi_compliance_annual"] + campuses * p["fixed_campus_acq_annual"]
    net_ebitda = total_inc_cm - fixed_ops

    cm_per_active_student_yr = total_inc_cm / active_students if active_students else 0
    be_active_students = fixed_ops / cm_per_active_student_yr if cm_per_active_student_yr > 0 else float("inf")
    be_adoption_pct = (
        be_active_students / (eligible_students * p["activation_pct"] * p["retention_6m_pct"])
        if cm_per_active_student_yr > 0 and eligible_students > 0 else float("inf")
    )
    be_inc_orders_mo = (
        (fixed_ops / (active_students * cm_per_inc_order) / 12.0)
        if cm_per_inc_order > 0 and active_students > 0 else float("inf")
    )

    return {
        "addressable_units": round(addressable_students),
        "eligible_units": round(eligible_students),
        "adopted_units": round(adopted_students),
        "active_retained_units": round(active_students),
        "annual_orders": round(annual_orders),
        "aov": round(aov, 2),
        "gross_gmv_cr": round(gross_gmv / 1e7, 2),
        "inc_gmv_cr": round(inc_gmv / 1e7, 2),
        "rev_per_order": round(rev_per_order, 2),
        "var_cost_per_order": round(var_cost_per_order, 2),
        "incentive_per_order": round(incentive_per_order, 2),
        "cm_per_order": round(cm_per_inc_order, 2),
        "cm_pct_gmv": round((total_inc_cm / inc_gmv * 100) if inc_gmv else 0, 2),
        "inc_rev_cr": round((inc_orders * rev_per_order + float_income_total) / 1e7, 2),
        "inc_cm_cr": round(total_inc_cm / 1e7, 2),
        "fixed_ops_cr": round(fixed_ops / 1e7, 2),
        "net_ebitda_cr": round(net_ebitda / 1e7, 2),
        "be_adoption_pct": round(be_adoption_pct * 100, 2) if be_adoption_pct != float("inf") else None,
        "be_freq_per_yr": round(be_inc_orders_mo * 12, 2) if be_inc_orders_mo != float("inf") else None,
    }


def calc_dineout_campus_hours(p):
    """
    Model 3: Dineout Campus Hours (Fixed ₹199-₹249 Off-Peak Squad Menus, 3-5 PM)
    Vertical: Swiggy Dineout (Out-of-Home Consumption)
    Unit of demand: Urban campus students within 2-3 km of Dineout-dense zones.
    """
    campuses = p["campuses"]
    students_per_campus = p["students_per_campus"]
    addressable_students = campuses * students_per_campus
    # Only urban/metro campuses have nearby Dineout restaurant density!
    eligible_students = addressable_students * p["urban_walkable_eligible_pct"]
    adopted_students = eligible_students * p["adoption_pct"]
    active_students = adopted_students * p["activation_pct"] * p["retention_6m_pct"]

    # Group bookings (avg 4 students/table): convert student visits into table bookings
    annual_covers = active_students * p["visits_per_student_mo"] * 12
    annual_bookings = annual_covers / p["avg_group_size"]
    aov = p["price_per_head"] * p["avg_group_size"]                 # e.g., ₹219 * 4 = ₹876/table
    gross_gmv = annual_bookings * aov

    # Cannibalisation of regular Dineout bookings (which earn ~7% take rate on higher ₹1,600 table AOV)
    inc_share = 1.0 - p["cannibalisation_pct"]
    inc_gmv = gross_gmv * inc_share
    inc_bookings = annual_bookings * inc_share

    # Swiggy Dineout take rate (5-10%, base 7%) + booking convenience fee if any
    rev_per_order = aov * p["dineout_take_rate_pct"]
    # Variable cost: PG (~1.8% of bill paid via Dineout) + support/no-show ops
    var_cost_per_order = aov * p["pg_cost_pct"] + p["support_per_booking"]
    incentive_per_order = aov * p["incentive_pct"]

    cm_per_order = rev_per_order - var_cost_per_order - incentive_per_order
    # Cannibalisation penalty: regular Dineout booking generates ~4% net CM on higher bill (or ~3.5% on displaced GMV)
    cannib_drag = (gross_gmv * p["cannibalisation_pct"]) * 0.035
    total_inc_cm = inc_bookings * cm_per_order - cannib_drag

    # Fixed merchant BD onboarding (signing fixed-menu off-peak contracts near each campus!)
    fixed_ops = p["fixed_tech_annual"] + campuses * p["fixed_merchant_bd_per_campus"]
    net_ebitda = total_inc_cm - fixed_ops

    be_bookings = fixed_ops / cm_per_order if cm_per_order > 0 else float("inf")
    be_adoption_pct = (
        be_bookings / ((eligible_students * p["activation_pct"] * p["retention_6m_pct"] * p["visits_per_student_mo"] * 12 * inc_share) / p["avg_group_size"])
        if cm_per_order > 0 and eligible_students > 0 else float("inf")
    )
    be_visits_yr = (
        (be_bookings * p["avg_group_size"]) / (active_students * inc_share)
        if cm_per_order > 0 and active_students > 0 and inc_share > 0 else float("inf")
    )

    return {
        "addressable_units": round(addressable_students),
        "eligible_units": round(eligible_students),
        "adopted_units": round(adopted_students),
        "active_retained_units": round(active_students),
        "annual_orders": round(annual_bookings),
        "aov": round(aov, 2),
        "gross_gmv_cr": round(gross_gmv / 1e7, 2),
        "inc_gmv_cr": round(inc_gmv / 1e7, 2),
        "rev_per_order": round(rev_per_order, 2),
        "var_cost_per_order": round(var_cost_per_order, 2),
        "incentive_per_order": round(incentive_per_order, 2),
        "cm_per_order": round(cm_per_order, 2),
        "cm_pct_gmv": round((total_inc_cm / inc_gmv * 100) if inc_gmv else 0, 2),
        "inc_rev_cr": round((inc_bookings * rev_per_order) / 1e7, 2),
        "inc_cm_cr": round(total_inc_cm / 1e7, 2),
        "fixed_ops_cr": round(fixed_ops / 1e7, 2),
        "net_ebitda_cr": round(net_ebitda / 1e7, 2),
        "be_adoption_pct": round(be_adoption_pct * 100, 2) if be_adoption_pct != float("inf") else None,
        "be_freq_per_yr": round(be_visits_yr, 2) if be_visits_yr != float("inf") else None,
    }


def calc_instamart_bulk_buy_audit(p):
    """
    Audited Killed Baseline: Instamart Bulk Buy (HTML's original favourite)
    Models actual live NMIMS multipack savings (3.12% weighted avg) and order-consolidation cannibalisation.
    """
    campuses = p["campuses"]
    students_per_campus = p["students_per_campus"]
    addressable_students = campuses * students_per_campus
    eligible_students = addressable_students * p["hostel_eligible_pct"]
    adopted_students = eligible_students * p["adoption_pct"]
    active_students = adopted_students * p["activation_pct"] * p["retention_6m_pct"]

    annual_group_orders = (active_students / p["group_size"]) * p["orders_per_mo"] * 12
    aov = p["group_aov"]
    gross_gmv = annual_group_orders * aov
    inc_share = 1.0 - p["cannibalisation_pct"]
    inc_gmv = gross_gmv * inc_share

    # Swiggy Instamart economics on FMCG multipacks:
    # Gross product margin on staple FMCG multipacks (~13%) + handling fee ₹10 - dark store pick/pack & last-mile delivery (₹85-₹105) - multipack price give-up (~3.1%)
    # Note: Q4 FY26 overall Instamart CM is -1.8% on ₹700 AOV; multipack FMCG staples have LOWER product margin than beauty/impulse snacks!
    rev_per_order = aov * p["fmcg_gross_margin_pct"] + p["handling_fee"]
    var_cost_per_order = p["fulfilment_delivery_cost"] + aov * p["pg_shrinkage_pct"]
    incentive_per_order = aov * p["incentive_pct"]

    cm_per_order = rev_per_order - var_cost_per_order - incentive_per_order
    # When 4 existing solo orders (or 2 partial orders) consolidate into 1 bulk order, Swiggy LOSES redundant handling/delivery fee revenue
    # Net consolidation effect: saves extra rider trips (positive ~₹30-₹40) ONLY if those solo orders weren't already profitable;
    # If students already pooled manually or bought solo with ₹10 handling + ₹25 delivery, consolidating loses ₹30-₹100 in fee revenue + ~3% margin compression!
    lost_fee_margin_on_cannib = (annual_group_orders * p["cannibalisation_pct"]) * p["net_cannib_fee_margin_loss"]
    total_inc_cm = (annual_group_orders * inc_share) * cm_per_order - lost_fee_margin_on_cannib

    fixed_ops = p["fixed_tech_annual"] + campuses * p["fixed_campus_promo"]
    net_ebitda = total_inc_cm - fixed_ops

    return {
        "addressable_units": round(addressable_students),
        "eligible_units": round(eligible_students),
        "adopted_units": round(adopted_students),
        "active_retained_units": round(active_students),
        "annual_orders": round(annual_group_orders),
        "aov": round(aov, 2),
        "gross_gmv_cr": round(gross_gmv / 1e7, 2),
        "inc_gmv_cr": round(inc_gmv / 1e7, 2),
        "rev_per_order": round(rev_per_order, 2),
        "var_cost_per_order": round(var_cost_per_order, 2),
        "incentive_per_order": round(incentive_per_order, 2),
        "cm_per_order": round(cm_per_order, 2),
        "cm_pct_gmv": round((total_inc_cm / inc_gmv * 100) if inc_gmv else 0, 2),
        "inc_rev_cr": round((annual_group_orders * inc_share * rev_per_order) / 1e7, 2),
        "inc_cm_cr": round(total_inc_cm / 1e7, 2),
        "fixed_ops_cr": round(fixed_ops / 1e7, 2),
        "net_ebitda_cr": round(net_ebitda / 1e7, 2),
        "be_adoption_pct": None,
        "be_freq_per_yr": None,
    }


SCENARIOS = {
    "campus_bulk": {
        "name": "Swiggy Campus Bulk (Refined Society Orders)",
        "vertical": "Food Delivery / Swiggy for Work + XL Fleet",
        "calc": calc_campus_bulk,
        "pessimistic": {
            "campuses": 100, "clubs_per_campus": 20, "eligible_pct": 0.60,
            "adoption_pct": 0.15, "activation_pct": 0.60, "retention_6m_pct": 0.50,
            "events_per_club_yr": 4, "avg_pax": 50, "price_per_pax": 140,
            "cannibalisation_pct": 0.10, "take_rate_pct": 0.10, "xl_delivery_fee_charged": 200,
            "xl_fleet_cost": 400, "pg_cost_pct": 0.018, "ops_support_per_order": 150,
            "sla_refund_pct": 0.025, "incentive_pct": 0.03,
            "fixed_tech_ops_annual": 7000000, "fixed_campus_acct_mgmt": 15000,
        },
        "base": {
            "campuses": 100, "clubs_per_campus": 30, "eligible_pct": 0.70,
            "adoption_pct": 0.30, "activation_pct": 0.75, "retention_6m_pct": 0.65,
            "events_per_club_yr": 6, "avg_pax": 65, "price_per_pax": 165,
            "cannibalisation_pct": 0.05, "take_rate_pct": 0.12, "xl_delivery_fee_charged": 250,
            "xl_fleet_cost": 350, "pg_cost_pct": 0.018, "ops_support_per_order": 100,
            "sla_refund_pct": 0.015, "incentive_pct": 0.01,
            "fixed_tech_ops_annual": 5000000, "fixed_campus_acct_mgmt": 5000,
        },
        "optimistic": {
            "campuses": 100, "clubs_per_campus": 40, "eligible_pct": 0.80,
            "adoption_pct": 0.45, "activation_pct": 0.85, "retention_6m_pct": 0.75,
            "events_per_club_yr": 9, "avg_pax": 80, "price_per_pax": 185,
            "cannibalisation_pct": 0.02, "take_rate_pct": 0.14, "xl_delivery_fee_charged": 300,
            "xl_fleet_cost": 300, "pg_cost_pct": 0.015, "ops_support_per_order": 75,
            "sla_refund_pct": 0.01, "incentive_pct": 0.0,
            "fixed_tech_ops_annual": 4000000, "fixed_campus_acct_mgmt": 2000,
        },
    },
    "care_wallet": {
        "name": "Swiggy Care Wallet (Parent-Funded Allowance)",
        "vertical": "Cross-Vertical Swiggy Money (Food + Instamart)",
        "calc": calc_care_wallet,
        "pessimistic": {
            "campuses": 100, "students_per_campus": 3500, "outstation_eligible_pct": 0.45,
            "adoption_pct": 0.04, "activation_pct": 0.60, "retention_6m_pct": 0.50,
            "wallet_orders_per_month": 6, "blended_aov": 320, "cannibalisation_pct": 0.65,
            "blended_take_rate_pct": 0.19, "blended_var_cost_pct": 0.165, "incentive_pct": 0.015,
            "monthly_load_inr": 2500, "float_yield_pct": 0.04, "wallet_pg_saving_pct": 0.004,
            "fixed_tech_ppi_compliance_annual": 12000000, "fixed_campus_acq_annual": 35000,
        },
        "base": {
            "campuses": 100, "students_per_campus": 4500, "outstation_eligible_pct": 0.55,
            "adoption_pct": 0.10, "activation_pct": 0.72, "retention_6m_pct": 0.65,
            "wallet_orders_per_month": 9, "blended_aov": 360, "cannibalisation_pct": 0.50,
            "blended_take_rate_pct": 0.20, "blended_var_cost_pct": 0.16, "incentive_pct": 0.005,
            "monthly_load_inr": 3500, "float_yield_pct": 0.045, "wallet_pg_saving_pct": 0.004,
            "fixed_tech_ppi_compliance_annual": 10000000, "fixed_campus_acq_annual": 25000,
        },
        "optimistic": {
            "campuses": 100, "students_per_campus": 5500, "outstation_eligible_pct": 0.65,
            "adoption_pct": 0.18, "activation_pct": 0.80, "retention_6m_pct": 0.75,
            "wallet_orders_per_month": 12, "blended_aov": 410, "cannibalisation_pct": 0.35,
            "blended_take_rate_pct": 0.215, "blended_var_cost_pct": 0.155, "incentive_pct": 0.0,
            "monthly_load_inr": 4500, "float_yield_pct": 0.05, "wallet_pg_saving_pct": 0.005,
            "fixed_tech_ppi_compliance_annual": 9000000, "fixed_campus_acq_annual": 20000,
        },
    },
    "dineout_hours": {
        "name": "Dineout Campus Hours (Off-Peak Squad Menus)",
        "vertical": "Swiggy Dineout (Out-of-Home)",
        "calc": calc_dineout_campus_hours,
        "pessimistic": {
            "campuses": 100, "students_per_campus": 3500, "urban_walkable_eligible_pct": 0.30,
            "adoption_pct": 0.05, "activation_pct": 0.55, "retention_6m_pct": 0.40,
            "visits_per_student_mo": 0.8, "avg_group_size": 4, "price_per_head": 199,
            "cannibalisation_pct": 0.35, "dineout_take_rate_pct": 0.06, "pg_cost_pct": 0.018,
            "support_per_booking": 12, "incentive_pct": 0.03,
            "fixed_tech_annual": 6000000, "fixed_merchant_bd_per_campus": 60000,
        },
        "base": {
            "campuses": 100, "students_per_campus": 4500, "urban_walkable_eligible_pct": 0.45,
            "adoption_pct": 0.10, "activation_pct": 0.65, "retention_6m_pct": 0.55,
            "visits_per_student_mo": 1.3, "avg_group_size": 4, "price_per_head": 219,
            "cannibalisation_pct": 0.20, "dineout_take_rate_pct": 0.075, "pg_cost_pct": 0.018,
            "support_per_booking": 8, "incentive_pct": 0.01,
            "fixed_tech_annual": 5000000, "fixed_merchant_bd_per_campus": 45000,
        },
        "optimistic": {
            "campuses": 100, "students_per_campus": 5500, "urban_walkable_eligible_pct": 0.60,
            "adoption_pct": 0.16, "activation_pct": 0.75, "retention_6m_pct": 0.65,
            "visits_per_student_mo": 2.0, "avg_group_size": 4.5, "price_per_head": 249,
            "cannibalisation_pct": 0.12, "dineout_take_rate_pct": 0.09, "pg_cost_pct": 0.016,
            "support_per_booking": 6, "incentive_pct": 0.0,
            "fixed_tech_annual": 4500000, "fixed_merchant_bd_per_campus": 35000,
        },
    },
    "instamart_bulk_killed": {
        "name": "Instamart Bulk Buy (Audited Killed Baseline)",
        "vertical": "Swiggy Instamart (Quick Commerce)",
        "calc": calc_instamart_bulk_buy_audit,
        "pessimistic": {
            "campuses": 100, "students_per_campus": 3500, "hostel_eligible_pct": 0.45,
            "adoption_pct": 0.03, "activation_pct": 0.40, "retention_6m_pct": 0.25,
            "group_size": 4, "orders_per_mo": 1.0, "group_aov": 750, "cannibalisation_pct": 0.75,
            "fmcg_gross_margin_pct": 0.115, "handling_fee": 10, "fulfilment_delivery_cost": 105,
            "pg_shrinkage_pct": 0.025, "incentive_pct": 0.02, "net_cannib_fee_margin_loss": 35,
            "fixed_tech_annual": 7000000, "fixed_campus_promo": 25000,
        },
        "base": {
            "campuses": 100, "students_per_campus": 4500, "hostel_eligible_pct": 0.55,
            "adoption_pct": 0.06, "activation_pct": 0.50, "retention_6m_pct": 0.35,
            "group_size": 4, "orders_per_mo": 1.5, "group_aov": 850, "cannibalisation_pct": 0.65,
            "fmcg_gross_margin_pct": 0.13, "handling_fee": 10, "fulfilment_delivery_cost": 95,
            "pg_shrinkage_pct": 0.02, "incentive_pct": 0.01, "net_cannib_fee_margin_loss": 25,
            "fixed_tech_annual": 6000000, "fixed_campus_promo": 20000,
        },
        "optimistic": {
            "campuses": 100, "students_per_campus": 5500, "hostel_eligible_pct": 0.65,
            "adoption_pct": 0.12, "activation_pct": 0.65, "retention_6m_pct": 0.50,
            "group_size": 4, "orders_per_mo": 2.5, "group_aov": 980, "cannibalisation_pct": 0.45,
            "fmcg_gross_margin_pct": 0.145, "handling_fee": 10, "fulfilment_delivery_cost": 85,
            "pg_shrinkage_pct": 0.018, "incentive_pct": 0.0, "net_cannib_fee_margin_loss": 15,
            "fixed_tech_annual": 5000000, "fixed_campus_promo": 15000,
        },
    },
}

# Run all scenarios + 10 / 100 / 1,000 campus scaling + sensitivity analysis
model_results = {}
for key, cfg in SCENARIOS.items():
    fn = cfg["calc"]
    res_scen = {s: fn(cfg[s]) for s in ("pessimistic", "base", "optimistic")}

    # Scaling across 10, 100, 1000 campuses (using base assumptions, sub-linear fixed tech)
    scaling = {}
    for c in (10, 100, 1000):
        p = dict(cfg["base"])
        p["campuses"] = c
        scaling[str(c)] = fn(p)

    # 1-way sensitivity on Base Incremental Contribution (Cr) for every parameter (+/- 25%)
    base_cm = res_scen["base"]["inc_cm_cr"]
    sens = []
    skip_keys = {"campuses", "fixed_tech_ops_annual", "fixed_campus_acct_mgmt",
                 "fixed_tech_ppi_compliance_annual", "fixed_campus_acq_annual",
                 "fixed_tech_annual", "fixed_merchant_bd_per_campus", "fixed_campus_promo"}
    for param, val in cfg["base"].items():
        if param in skip_keys or val == 0:
            continue
        p_lo = dict(cfg["base"])
        p_hi = dict(cfg["base"])
        p_lo[param] = val * 0.75
        p_hi[param] = min(val * 1.25, 0.99) if "pct" in param and val < 1.0 else val * 1.25
        cm_lo = fn(p_lo)["inc_cm_cr"]
        cm_hi = fn(p_hi)["inc_cm_cr"]
        swing = abs(cm_hi - cm_lo)
        sens.append({
            "parameter": param,
            "base_val": val,
            "low_cm_cr": cm_lo,
            "high_cm_cr": cm_hi,
            "swing_cr": round(swing, 3),
        })
    sens.sort(key=lambda x: -x["swing_cr"])

    model_results[key] = {
        "name": cfg["name"],
        "vertical": cfg["vertical"],
        "assumptions": {s: cfg[s] for s in ("pessimistic", "base", "optimistic")},
        "outputs": res_scen,
        "scaling_campuses": scaling,
        "top_sensitivity_drivers": sens[:5],
    }

# ---------------------------------------------------------------------------
# 2. REBUILT 100-POINT EVALUATION RUBRIC (ALL 16 IDEAS: 11 EXISTING + 5 OVERLOOKED)
# ---------------------------------------------------------------------------
# Official Provisional Breakdown:
#   Business Case (70 pts):
#     ps: Problem severity & frequency (12)
#     ed: Evidence of demand (12)
#     bi: Incremental business impact (15)
#     ue: Unit economics (12)
#     df: Differentiation & strategic advantage (10)
#     sc: Scalability & operational feasibility (9)
#   Prototype (30 pts):
#     dm: Demonstrability of core value (10)
#     tf: Technical feasibility (8)
#     ux: User experience (6)
#     vl: Ability to validate within available time (6)

WEIGHTS = {
    "competition": {"ps": 12, "ed": 12, "bi": 15, "ue": 12, "df": 10, "sc": 9, "dm": 10, "tf": 8, "ux": 6, "vl": 6},
    "real_business": {"ps": 14, "ed": 12, "bi": 22, "ue": 22, "df": 14, "sc": 16, "dm": 0, "tf": 0, "ux": 0, "vl": 0},
    "validation_48h": {"ps": 10, "ed": 15, "bi": 10, "ue": 10, "df": 5, "sc": 5, "dm": 15, "tf": 10, "ux": 5, "vl": 15},
    "long_term_strat": {"ps": 14, "ed": 10, "bi": 24, "ue": 16, "df": 20, "sc": 16, "dm": 0, "tf": 0, "ux": 0, "vl": 0},
}

# Raw scores normalized 0..10 on each criterion so any weighting computes cleanly out of 100!
IDEAS_SCORING = [
    # --- EXISTING 11 IDEAS ---
    {
        "id": "society_orders", "name": "Swiggy Campus Bulk (Refined Society Orders)", "origin": "Existing (#3, Pivoted)",
        "classification": "Standalone B2B2C Product", "verdict": "BUILD / VALIDATE FIRST",
        "confidence": "Medium-High", "uncertainty": 6, "fatal_flaw": None,
        "scores_10": {"ps": 7.8, "ed": 7.5, "bi": 8.2, "ue": 8.8, "df": 8.5, "sc": 7.2, "dm": 8.4, "tf": 7.2, "ux": 8.0, "vl": 9.2},
        "note": "Pivoted from unrealistic ₹100/meal to ₹150-₹200/meal branded workshop/fest catering via Swiggy for Work + XL Fleet + GST invoicing. Zero competition overlap, +8.9% CM, fastest hard-evidence validation (actual club invoices)."
    },
    {
        "id": "care_wallet", "name": "Swiggy Care Wallet (Parent-Funded Allowance)", "origin": "Overlooked (#3)",
        "classification": "Standalone Cross-Vertical Product", "verdict": "VALIDATE / STRONGEST BUSINESS",
        "confidence": "Medium", "uncertainty": 9, "fatal_flaw": "Autonomy pushback if framed as parental control; requires dual-sided validation",
        "scores_10": {"ps": 8.5, "ed": 6.5, "bi": 9.4, "ue": 9.0, "df": 9.2, "sc": 8.4, "dm": 8.2, "tf": 8.4, "ux": 7.8, "vl": 6.2},
        "note": "No discounts, no group coordination, no AI chatbot. Parent-funded weekly-drip Swiggy Money + Exam Care Packs locks 100% spend away from Zomato/Blinkit/Zepto with zero subsidy. Biggest TAM/LTV, harder 48-hr dual-sided proof."
    },
    {
        "id": "campus_hours", "name": "Dineout Campus Hours", "origin": "Existing (#2, Research Frontrunner)",
        "classification": "Standalone Segment Product", "verdict": "PIVOT / CONDITIONAL BACKUP",
        "confidence": "Medium-High", "uncertainty": 7, "fatal_flaw": "0 walkable cafes (<1km) near NMIMS; 2025 winner & 5+ 2026 repo overlap",
        "scores_10": {"ps": 6.4, "ed": 6.8, "bi": 6.2, "ue": 7.0, "df": 5.2, "sc": 5.5, "dm": 8.6, "tf": 8.5, "ux": 8.2, "vl": 8.0},
        "note": "Better unit economics than Bulk Buy (+₹80-105 restaurant CM, +₹35-40 Swiggy CM per 4-pax table), strong live Dineout MCP demo. Severely capped by metro-only footprint, travel friction (61.5%), Eatigo precedent, and crowded pitch."
    },
    {
        "id": "move_in_kits", "name": "Instamart Campus Starter & Move-In Kits", "origin": "Overlooked (#2)",
        "classification": "Seasonal Acquisition Wedge / Product", "verdict": "VALIDATE AS ACQUISITION WEDGE",
        "confidence": "Medium", "uncertainty": 7, "fatal_flaw": "Ultra-low frequency (1-2x/yr); seasonal wedge, not a year-round retention engine",
        "scores_10": {"ps": 8.0, "ed": 7.2, "bi": 6.4, "ue": 8.6, "df": 7.8, "sc": 7.8, "dm": 8.0, "tf": 8.6, "ux": 8.0, "vl": 6.8},
        "note": "No discounts/group/AI. High-margin non-grocery Megapod baskets (₹2,500-₹4,500 AOV, 25-35% gross margin) acquiring freshmen on Day 1. Great CFO economics but only 1-2x/year."
    },
    {
        "id": "gatepass_relay", "name": "Swiggy GatePass (Hostel Drop-Hub & Student Relay)", "origin": "Overlooked (#1)",
        "classification": "Enabling Operations Infrastructure", "verdict": "DEFER (OPS-HEAVY / WEAK MCP)",
        "confidence": "Medium", "uncertainty": 8, "fatal_flaw": "Requires university admin MoUs at every campus; zero MCP API support; 2025 Mindforge overlap",
        "scores_10": {"ps": 8.8, "ed": 8.2, "bi": 7.4, "ue": 6.8, "df": 7.2, "sc": 4.2, "dm": 5.2, "tf": 4.5, "ux": 7.5, "vl": 6.0},
        "note": "Solves real verified gate-ban pain (IITB/IITM/NITR) without discounts. Cuts rider idle time, but university bureaucracy blocks scaling and prototype is 90% mocked."
    },
    {
        "id": "scenes_campus", "name": "Swiggy Scenes Campus (Fest & Club Ticketing)", "origin": "Overlooked (#4)",
        "classification": "Vertical Expansion Product", "verdict": "VALIDATE AS ADD-ON TO BULK",
        "confidence": "Low-Medium", "uncertainty": 9, "fatal_flaw": "Low standalone revenue per ticket (5-8% on ₹150-₹300 = ₹10-₹20); competes with Unstop/BookMyShow/Google Forms",
        "scores_10": {"ps": 6.2, "ed": 5.8, "bi": 5.8, "ue": 6.6, "df": 7.6, "sc": 7.4, "dm": 7.8, "tf": 8.0, "ux": 7.6, "vl": 7.2},
        "note": "Leverages Swiggy's brand-new 4th MCP server (Scenes). Clever distribution hook for Student Rewards, but ticket fees alone are tiny; best paired with Campus Bulk rather than standalone."
    },
    {
        "id": "mess_out_radar", "name": "Mess-Out Scheduled Hostel Dinner Drops", "origin": "Overlooked (#5)",
        "classification": "Standalone Pooled Delivery Product", "verdict": "KILL / TOO CLOSE TO 2025 WINNER",
        "confidence": "Medium", "uncertainty": 7, "fatal_flaw": "Direct overlap with 2025 Winner (IIML Demand Pooling) + 5+ 2026 repos; no scheduled delivery in Food MCP v1",
        "scores_10": {"ps": 8.6, "ed": 8.0, "bi": 7.2, "ue": 7.4, "df": 3.5, "sc": 5.8, "dm": 6.8, "tf": 5.8, "ux": 7.2, "vl": 7.5},
        "note": "Real pain (bad mess nights 2-3x/wk) and genuine logistics compression (₹10/order drop cost vs ₹50), but fatally crowded in Food for Thought and hits peak dinner kitchen bottlenecks."
    },
    {
        "id": "instamart_bulk_buy", "name": "Instamart Bulk Buy", "origin": "Existing (#1, HTML Favourite)",
        "classification": "Feature Disguised as Product", "verdict": "KILL",
        "confidence": "High (Live MCP Verified)", "uncertainty": 4, "fatal_flaw": "FATAL: Live 68-SKU audit shows 0.0% median savings (3.12% weighted avg, ₹2.25/student realistic) + negative consolidation CM",
        "scores_10": {"ps": 4.2, "ed": 3.0, "bi": 3.2, "ue": 2.8, "df": 4.8, "sc": 6.0, "dm": 7.2, "tf": 6.2, "ux": 5.5, "vl": 8.5},
        "note": "Collapsed completely under live NMIMS Instamart audit: 52.3% of sealed multipacks have 0.0% savings, 6.2% are MORE expensive, Maxxsaver >=₹999 already exists, and 4-to-1 order consolidation hurts Instamart fee/margin economics."
    },
    {
        "id": "squad_cart", "name": "Squad Cart (Shared Instamart/Food Cart)", "origin": "Existing (#6)",
        "classification": "Sustaining Feature", "verdict": "KILL AS PITCH (FEATURE ONLY)",
        "confidence": "High", "uncertainty": 4, "fatal_flaw": "Already exists on Swiggy Food (Aug 2024) & Zomato; pitched by 10+ 2025/2026 teams",
        "scores_10": {"ps": 6.0, "ed": 7.0, "bi": 4.5, "ue": 5.2, "df": 2.0, "sc": 8.0, "dm": 7.0, "tf": 7.5, "ux": 7.4, "vl": 7.5},
        "note": "Swiggy Group Ordering already exists on Food (3.7x AOV). Porting to Instamart is a 1-sprint sustaining feature, not a winning case study."
    },
    {
        "id": "campus_batching", "name": "Campus Batching (10-Min Delivery Windows)", "origin": "Existing (#8)",
        "classification": "Logistics Infrastructure", "verdict": "KILL",
        "confidence": "High", "uncertainty": 5, "fatal_flaw": "Clone of 2025 Winner (IIML) + 4+ 2026 repos; contradicts Bolt/Instamart speed & ₹1 Swiggy One Lite",
        "scores_10": {"ps": 5.2, "ed": 5.0, "bi": 5.2, "ue": 6.0, "df": 2.2, "sc": 5.0, "dm": 5.5, "tf": 4.8, "ux": 5.2, "vl": 6.0},
        "note": "Students already pay ₹1 for 3 months of Swiggy One Lite free delivery; waiting 15 extra mins for ₹10 saving won't move the needle, and judges have seen this 50 times."
    },
    {
        "id": "ai_ordering_agent", "name": "AI Ordering Agent", "origin": "Existing (#7)",
        "classification": "Enabling UX / Infrastructure", "verdict": "KILL AS PITCH (INFRA ONLY)",
        "confidence": "High", "uncertainty": 4, "fatal_flaw": "Already built by Swiggy (Builders Club MCP + add_gift_pack_to_cart); zero business-case differentiation",
        "scores_10": {"ps": 4.0, "ed": 3.5, "bi": 3.8, "ue": 4.5, "df": 2.5, "sc": 8.0, "dm": 7.5, "tf": 8.5, "ux": 6.8, "vl": 6.5},
        "note": "Solution in search of a problem. Swiggy already shipped ChatGPT/Claude MCP ordering and budget-based group packs."
    },
    {
        "id": "rewards_streaks", "name": "Rewards, Streaks & Table Credits", "origin": "Existing (#9)",
        "classification": "Distribution / Loyalty Mechanism", "verdict": "KILL AS PITCH (ALREADY EXISTS)",
        "confidence": "High", "uncertainty": 3, "fatal_flaw": "Already exists verbatim as Swiggy Student Rewards (May 2025) & Campus Streaks (4,800 campuses, Sep 2025)",
        "scores_10": {"ps": 4.8, "ed": 6.0, "bi": 4.0, "ue": 3.5, "df": 1.5, "sc": 8.5, "dm": 5.8, "tf": 7.0, "ux": 7.0, "vl": 6.0},
        "note": "Subsidy-dependent retention lever Swiggy already operates at massive scale."
    },
    {
        "id": "split_it", "name": "Split It (Itemised Group UPI Ledger)", "origin": "Existing (#10)",
        "classification": "Commodity Utility Feature", "verdict": "KILL AS PITCH (FEATURE ONLY)",
        "confidence": "High", "uncertainty": 4, "fatal_flaw": "Commodity solved by Splitwise/GPay/PhonePe; split-at-checkout kills order conversion",
        "scores_10": {"ps": 5.5, "ed": 6.5, "bi": 3.0, "ue": 4.2, "df": 2.2, "sc": 8.2, "dm": 7.6, "tf": 6.5, "ux": 7.4, "vl": 8.0},
        "note": "Nice UI widget inside Group Ordering, zero standalone revenue, and escrow split-pay adds catastrophic checkout drop-off."
    },
    {
        "id": "last_call", "name": "Last Call (End-of-Day Surplus Bakery Marketplace)", "origin": "Existing (#11)",
        "classification": "Standalone Marketplace", "verdict": "KILL",
        "confidence": "Medium-High", "uncertainty": 6, "fatal_flaw": "FSSAI food safety liability in Indian heat; delivery fees kill 50%-off economics; Swiggy Serves & Zomato Food Rescue overlap",
        "scores_10": {"ps": 4.5, "ed": 4.2, "bi": 4.0, "ue": 3.8, "df": 5.5, "sc": 3.8, "dm": 5.0, "tf": 4.0, "ux": 6.0, "vl": 5.2},
        "note": "Too Good To Go works for cold-climate European bakeries with walking pickup. In India, delivery fees destroy ₹100 surplus boxes and food-poisoning risk is an existential brand hazard."
    },
    {
        "id": "month_end_stretch", "name": "Month End Stretch (₹800/Week Kettle Planner)", "origin": "Existing (#4)",
        "classification": "Feature / Budget Assistant", "verdict": "KILL",
        "confidence": "High", "uncertainty": 4, "fatal_flaw": "FATAL: Actively teaches students to spend LESS on Swiggy; ₹57/meal impossible after fees & kettle/no-fridge constraints",
        "scores_10": {"ps": 7.2, "ed": 5.0, "bi": 2.0, "ue": 2.2, "df": 5.0, "sc": 5.5, "dm": 6.4, "tf": 7.2, "ux": 5.5, "vl": 7.0},
        "note": "Real emotional pain (month-end broke), completely wrong solution: shrinks Swiggy GMV, pushes low-AOV negative-margin Instamart orders, and fails nutrition/storage reality."
    },
    {
        "id": "hostel_pantry", "name": "Hostel Pantry (Shared Room Inventory Tracker)", "origin": "Existing (#5)",
        "classification": "Utility App / Feature", "verdict": "KILL",
        "confidence": "High", "uncertainty": 4, "fatal_flaw": "Manual inventory logging decays to 0% within 2 weeks due to offline purchases & free-rider roommate disputes",
        "scores_10": {"ps": 3.5, "ed": 2.8, "bi": 3.5, "ue": 4.0, "df": 4.0, "sc": 6.2, "dm": 6.2, "tf": 7.4, "ux": 5.0, "vl": 6.8},
        "note": "Classic smart-pantry illusion. Swiggy's existing your_go_to_items + WhatsApp solves refill with zero inventory upkeep."
    },
]

def score_idea(idea, w):
    tot_w = sum(w.values())
    raw = sum(idea["scores_10"][k] * (w[k] / 10.0) for k in w)
    return round(raw * (100.0 / tot_w), 1)

for idea in IDEAS_SCORING:
    idea["rankings"] = {rname: score_idea(idea, w) for rname, w in WEIGHTS.items()}
    # Also compute exact 70pt Business Case and 30pt Prototype split under competition rubric
    w = WEIGHTS["competition"]
    biz = sum(idea["scores_10"][k] * (w[k] / 10.0) for k in ("ps", "ed", "bi", "ue", "df", "sc"))
    proto = sum(idea["scores_10"][k] * (w[k] / 10.0) for k in ("dm", "tf", "ux", "vl"))
    idea["biz_70"] = round(biz, 1)
    idea["proto_30"] = round(proto, 1)

# ---------------------------------------------------------------------------
# 3. WRITE EDITABLE CSV: Gemini Review/swiggy-economics.csv
# ---------------------------------------------------------------------------
csv_rows = []
TAG_MAP = {
    # Verified vs Proxy vs Hypothetical labeling
    "campuses": ("Scale Parameter", "campuses", "Hypothetical (100-campus Yr-1 pilot; Swiggy Campus Streaks covers 4,800 verified)"),
    "clubs_per_campus": ("Addressable Base", "clubs/campus", "Proxy (typical Tier-1/2 college 20-40 active clubs)"),
    "students_per_campus": ("Addressable Base", "students/campus", "Proxy (large residential/urban campus avg)"),
    "eligible_pct": ("Funnel", "ratio", "Hypothetical"),
    "outstation_eligible_pct": ("Funnel", "ratio", "Proxy (AISHE/CBRE ~25% national outstation, 45-65% at target residential campuses)"),
    "urban_walkable_eligible_pct": ("Funnel", "ratio", "Proxy (live NMIMS audit showed 0/10 cafes <1km, 1/10 <2km)"),
    "hostel_eligible_pct": ("Funnel", "ratio", "Proxy (target residential hostel campuses)"),
    "adoption_pct": ("Funnel", "ratio", "Hypothetical"),
    "activation_pct": ("Funnel", "ratio", "Hypothetical"),
    "retention_6m_pct": ("Funnel", "ratio", "Hypothetical"),
    "events_per_club_yr": ("Frequency", "orders/club/yr", "Hypothetical (to be validated via club treasurer audit)"),
    "wallet_orders_per_month": ("Frequency", "orders/student/mo", "Proxy (student micro-surveys: 2-4 orders/wk = 8-16/mo)"),
    "visits_per_student_mo": ("Frequency", "visits/student/mo", "Hypothetical"),
    "orders_per_mo": ("Frequency", "group orders/mo", "Hypothetical"),
    "avg_pax": ("AOV Driver", "pax/event", "Hypothetical (benchmarked to 65-pax team example)"),
    "price_per_pax": ("AOV Driver", "INR/pax", "Proxy (pivoted from unviable ₹100 to realistic ₹140-185)"),
    "blended_aov": ("AOV Driver", "INR/order", "Proxy (student food surveys ₹300-600; Instamart FY26 AOV ₹700)"),
    "avg_group_size": ("AOV Driver", "students/table", "Hypothetical"),
    "price_per_head": ("AOV Driver", "INR/head", "Hypothetical (team's ₹199-₹249 proposal)"),
    "group_size": ("AOV Driver", "students/group", "Hypothetical (HTML 4-roommate model)"),
    "group_aov": ("AOV Driver", "INR/order", "Proxy (live NMIMS realistic 6-item basket ₹892)"),
    "cannibalisation_pct": ("Economics", "ratio", "Hypothetical (verified low for offline catering, high for Instamart/Dineout)"),
    "take_rate_pct": ("Revenue", "ratio", "Proxy (negotiated B2B bulk vs 18-30% retail Food commission)"),
    "xl_delivery_fee_charged": ("Revenue", "INR/order", "Hypothetical (Swiggy XL Fleet exists; fee estimated)"),
    "xl_fleet_cost": ("Fulfilment Cost", "INR/order", "Proxy (single XL-van/3-wheeler trip vs 3-4 bikes)"),
    "pg_cost_pct": ("Fulfilment Cost", "ratio", "Verified Industry Proxy (~1.8% PG/collection fee)"),
    "ops_support_per_order": ("Fulfilment Cost", "INR/order", "Hypothetical (bulk order QA/dispatch support)"),
    "sla_refund_pct": ("Fulfilment Cost", "ratio", "Hypothetical (late/missing box credit buffer)"),
    "incentive_pct": ("Subsidy", "ratio", "Hypothetical"),
    "blended_take_rate_pct": ("Revenue", "ratio", "Proxy (60% Food ~22% + 40% Instamart ~17% blended)"),
    "blended_var_cost_pct": ("Fulfilment Cost", "ratio", "Proxy (calibrated to Swiggy FY26 Q4 Food +3.3% EBITDA & Instamart -1.8% CM)"),
    "monthly_load_inr": ("Wallet Float", "INR/student/mo", "Proxy (student survey moderate spend ₹2,000-4,500/mo)"),
    "float_yield_pct": ("Wallet Float", "annual ratio", "Proxy (short-term treasury/escrow yield)"),
    "wallet_pg_saving_pct": ("Wallet Float", "ratio", "Proxy (UPI/card PG savings on Swiggy Money balance)"),
    "dineout_take_rate_pct": ("Revenue", "ratio", "Verified Industry Range (5-10% Dineout commission)"),
    "support_per_booking": ("Fulfilment Cost", "INR/booking", "Hypothetical"),
    "fmcg_gross_margin_pct": ("Revenue", "ratio", "Proxy (FMCG multipack staples gross margin 11.5-14.5%)"),
    "handling_fee": ("Revenue", "INR/order", "Verified Range (₹6-₹15 Instamart handling fee, midpoint ₹10)"),
    "fulfilment_delivery_cost": ("Fulfilment Cost", "INR/order", "Proxy (dark-store pick/pack + last-mile rider cost ~₹85-105)"),
    "pg_shrinkage_pct": ("Fulfilment Cost", "ratio", "Proxy (PG + dark-store damage/shrinkage)"),
    "net_cannib_fee_margin_loss": ("Cannibalisation", "INR/order", "Proxy (lost duplicate handling/delivery fees + 3.1% live multipack give-up)"),
    "fixed_tech_ops_annual": ("Fixed Cost", "INR/yr", "Hypothetical"),
    "fixed_campus_acct_mgmt": ("Fixed Cost", "INR/campus/yr", "Hypothetical"),
    "fixed_tech_ppi_compliance_annual": ("Fixed Cost", "INR/yr", "Hypothetical"),
    "fixed_campus_acq_annual": ("Fixed Cost", "INR/campus/yr", "Hypothetical"),
    "fixed_tech_annual": ("Fixed Cost", "INR/yr", "Hypothetical"),
    "fixed_merchant_bd_per_campus": ("Fixed Cost", "INR/campus/yr", "Hypothetical"),
    "fixed_campus_promo": ("Fixed Cost", "INR/campus/yr", "Hypothetical"),
}

OUTPUT_META = [
    ("addressable_units", "Addressable Base", "units (clubs or students)", "campuses * units_per_campus"),
    ("eligible_units", "Addressable Base", "units", "addressable_units * eligible_pct"),
    ("adopted_units", "Funnel Output", "units", "eligible_units * adoption_pct"),
    ("active_retained_units", "Funnel Output", "units", "adopted_units * activation_pct * retention_6m_pct"),
    ("annual_orders", "Volume Output", "orders/yr", "active_retained_units * annual_frequency (adjusted by group_size where applicable)"),
    ("aov", "Unit Economics", "INR/order", "pax_or_group * price_per_head (or blended_aov)"),
    ("gross_gmv_cr", "Top-Line Output", "INR Crore/yr", "annual_orders * aov / 1e7"),
    ("inc_gmv_cr", "Top-Line Output", "INR Crore/yr", "gross_gmv * (1 - cannibalisation_pct) / 1e7"),
    ("rev_per_order", "Unit Economics", "INR/order", "aov * take_rate_pct + fixed_order_fee"),
    ("var_cost_per_order", "Unit Economics", "INR/order", "fulfilment_cost + aov * pg_pct + ops_support"),
    ("incentive_per_order", "Unit Economics", "INR/order", "aov * incentive_pct"),
    ("cm_per_order", "Unit Economics", "INR/order", "rev_per_order - var_cost_per_order - incentive_per_order"),
    ("cm_pct_gmv", "Profitability", "% of Inc GMV", "inc_cm / inc_gmv * 100"),
    ("inc_rev_cr", "Revenue Output", "INR Crore/yr", "inc_orders * rev_per_order (+ float_income) / 1e7"),
    ("inc_cm_cr", "Profitability", "INR Crore/yr", "inc_orders * cm_per_order - cannib_drag (+ float/PG savings) / 1e7"),
    ("fixed_ops_cr", "Fixed Costs", "INR Crore/yr", "(fixed_tech + campuses * fixed_per_campus) / 1e7"),
    ("net_ebitda_cr", "Bottom Line", "INR Crore/yr", "inc_cm_cr - fixed_ops_cr"),
    ("be_adoption_pct", "Break-Even", "% adoption required", "adoption_pct where inc_cm == fixed_ops"),
    ("be_freq_per_yr", "Break-Even", "orders or visits/yr", "annual frequency where inc_cm == fixed_ops"),
]

csv_path = OUT_DIR / "swiggy-economics.csv"
with csv_path.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "Idea", "Vertical", "Row_Type", "Category", "Metric_or_Parameter", "Unit",
        "Pessimistic", "Base", "Optimistic", "Scale_10_Campuses_Base", "Scale_1000_Campuses_Base",
        "Evidence_Basis_or_Formula"
    ])
    for key in ("campus_bulk", "care_wallet", "dineout_hours", "instamart_bulk_killed"):
        m = model_results[key]
        for param in m["assumptions"]["base"].keys():
            cat, unit, basis = TAG_MAP.get(param, ("Assumption", "val", "Hypothetical"))
            w.writerow([
                m["name"], m["vertical"], "INPUT", cat, param, unit,
                m["assumptions"]["pessimistic"][param],
                m["assumptions"]["base"][param],
                m["assumptions"]["optimistic"][param],
                10 if param == "campuses" else m["assumptions"]["base"][param],
                1000 if param == "campuses" else m["assumptions"]["base"][param],
                basis,
            ])
        for out_key, cat, unit, formula in OUTPUT_META:
            w.writerow([
                m["name"], m["vertical"], "OUTPUT", cat, out_key, unit,
                m["outputs"]["pessimistic"][out_key],
                m["outputs"]["base"][out_key],
                m["outputs"]["optimistic"][out_key],
                m["scaling_campuses"]["10"][out_key],
                m["scaling_campuses"]["1000"][out_key],
                f"Formula: {formula}",
            ])

# Save full JSON bundle
bundle = {
    "models": model_results,
    "weights": WEIGHTS,
    "ideas_scoring": IDEAS_SCORING,
}
(DATA_DIR / "models_and_scores.json").write_text(json.dumps(bundle, indent=2))

# Print verification summary
print("=== FINANCIAL MODELS SUMMARY (100 CAMPUSES, ANNUAL, INR CRORE) ===")
for k, m in model_results.items():
    print(f"\n[{m['name']}] ({m['vertical']})")
    for s in ("pessimistic", "base", "optimistic"):
        o = m["outputs"][s]
        print(f"  {s:11s} | Orders={o['annual_orders']:7,d} | AOV=₹{o['aov']:8,.0f} | IncGMV=₹{o['inc_gmv_cr']:6.2f}Cr | CM/Ord=₹{o['cm_per_order']:7,.1f} | IncCM=₹{o['inc_cm_cr']:6.2f}Cr ({o['cm_pct_gmv']:+5.1f}%) | NetEBITDA=₹{o['net_ebitda_cr']:+6.2f}Cr | BE_Adopt={o['be_adoption_pct']}%")
    print(f"  Scaling (Base Net EBITDA): 10 camp = ₹{m['scaling_campuses']['10']['net_ebitda_cr']:+.2f}Cr | 100 camp = ₹{m['scaling_campuses']['100']['net_ebitda_cr']:+.2f}Cr | 1000 camp = ₹{m['scaling_campuses']['1000']['net_ebitda_cr']:+.2f}Cr")
    print(f"  Top 3 Sensitivity Drivers: {[(d['parameter'], d['swing_cr']) for d in m['top_sensitivity_drivers'][:3]]}")

print("\n=== RANKINGS ACROSS 4 RUBRICS ===")
for rname in ("competition", "real_business", "validation_48h", "long_term_strat"):
    ranked = sorted(IDEAS_SCORING, key=lambda x: -x["rankings"][rname])[:6]
    print(f"\nTop 6 by [{rname}]:")
    for idx, it in enumerate(ranked, 1):
        print(f"  {idx}. {it['name']:48s} | {it['rankings'][rname]:5.1f}/100 (Biz {it['biz_70']}/70, Proto {it['proto_30']}/30, ±{it['uncertainty']}) [{it['verdict']}]")
