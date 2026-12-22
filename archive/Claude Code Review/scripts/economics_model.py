#!/usr/bin/env python3
"""Editable unit-economics model for the three strongest ideas, plus the Bulk Buy audit.

    python3 -I economics_model.py                       # write ../swiggy-economics.csv from defaults
    python3 -I economics_model.py --from-csv FILE.csv   # edit pess/base/opt in FILE's ASSUMPTION rows, recompute

All money in INR, per campus per academic year unless the unit says otherwise.
Evidence types: VERIFIED (primary source or our own read-only MCP pull), PROXY (public number used
as a stand-in for an unpublished one), ASSUMPTION (hypothesis; validate in the field).
No internal Swiggy metric is known to us; none is invented. Proxies are labelled.
Standard library only.
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "swiggy-economics.csv"
JSON_OUT = HERE.parent / "data" / "economics.json"
SC = ("pess", "base", "opt")

# (idea, key, label, unit, pess, base, opt, evidence, note)
A = [
 # ---------- Society Orders + off-peak kitchens (Food / XL) ----------
 ("SO","societies","Societies/committees that serve food at events","count/campus",8,15,25,"ASSUMPTION","Count from the student-council list; validate"),
 ("SO","events","Food events per society","events/yr",3,6,10,"ASSUMPTION","Validate from last semester's receipts"),
 ("SO","heads","Attendees fed per event","people",30,50,70,"ASSUMPTION","HTML example uses 65"),
 ("SO","price","Budget per head","INR/person",110,140,170,"ASSUMPTION","HTML example uses ₹100; validate with invoices"),
 ("SO","capture","Share of those events Swiggy wins","%",10,25,40,"ASSUMPTION","Depends on price gap vs caterer"),
 ("SO","cm","Contribution margin on this GOV","% of GOV",5,7.7,10,"PROXY","Swiggy Food delivery CM 7.7% of GOV, Q2 FY27 shareholder letter. Bulk drops may beat average; unverified"),
 ("SO","incent","Swiggy-funded incentive per order","INR/order",250,100,0,"ASSUMPTION","Off-peak discount itself is restaurant-funded"),
 ("SO","cannib","Share of captured GOV already on Swiggy (group order etc.)","%",25,10,5,"ASSUMPTION","Ask organisers how they ordered last time"),
 ("SO","ops","Campus ops cost (ambassador, onboarding, invoices)","INR/campus/yr",40000,20000,10000,"ASSUMPTION",""),
 # ---------- Dineout Campus Hours ----------
 ("CH","students","Students on campus","count",3000,5000,8000,"ASSUMPTION","Use your campus figure"),
 ("CH","eligible","Students with a participating venue in walking range and free in the slot","%",15,30,45,"ASSUMPTION","NMIMS pull: 1 of 10 cafés within 1.5 km"),
 ("CH","adopt","Eligible students who book at least once a year","%",3,8,15,"ASSUMPTION",""),
 ("CH","freq","Bookings per adopter","bookings/yr",2,4,8,"ASSUMPTION",""),
 ("CH","party","Diners per booking","people",3,3.5,4,"ASSUMPTION",""),
 ("CH","price","Fixed price per head","INR/person",199,199,199,"ASSUMPTION","From the HTML"),
 ("CH","regular","Normal spend per head at these venues","INR/person",400,400,400,"PROXY","NMIMS Dineout pull: cost for two ₹500-2000; median café ~₹1000 for two"),
 ("CH","take","Swiggy revenue as share of Dineout GOV","% of GOV",7,8.7,10,"PROXY","Out-of-home revenue ~₹131 Cr / GOV ₹1,508 Cr, Q2 FY27 (revenue figure from press, GOV from letter)"),
 ("CH","incent","Swiggy-funded incentive per booking","INR/booking",30,15,0,"ASSUMPTION",""),
 ("CH","cannib","Bookings that would have happened at full price anyway","%",50,35,20,"ASSUMPTION","Student Rewards already gives 20% off Dineout bills over ₹799 (2025 reports)"),
 ("CH","ops","Merchant onboarding and slot management","INR/campus/yr",25000,15000,8000,"ASSUMPTION",""),
 # ---------- Last Call (surplus via Dineout Steal Deals rails) ----------
 ("LC","venues","Bakeries/cafés near campus listing surplus","venues/campus",2,5,10,"ASSUMPTION",""),
 ("LC","bags","Surplus bags sold per venue per day","bags/day",2,4,8,"ASSUMPTION","Validate by asking what is thrown away at close"),
 ("LC","days","Selling days","days/yr",200,260,300,"ASSUMPTION",""),
 ("LC","price","Price per bag","INR/bag",99,120,150,"ASSUMPTION","At 50-60% off shelf value"),
 ("LC","take","Swiggy revenue as share of GOV","% of GOV",7,8.7,12,"PROXY","Out-of-home take proxy, as Campus Hours"),
 ("LC","cannib","Bags bought by customers who would have paid full price","%",30,20,10,"ASSUMPTION",""),
 ("LC","shelf","Full-price spend lost per cannibalised bag","INR/bag",120,120,120,"ASSUMPTION",""),
 ("LC","ops","Merchant onboarding and support","INR/campus/yr",20000,12000,6000,"ASSUMPTION",""),
 # ---------- Instamart Bulk Buy (audit; not a top-3 idea) ----------
 ("BB","students","Students on campus","count",3000,5000,8000,"ASSUMPTION",""),
 ("BB","hostel","Students living in hostels or shared flats","%",30,45,60,"ASSUMPTION",""),
 ("BB","adopt","Of those, students in an active buying group","%",2,5,10,"ASSUMPTION",""),
 ("BB","group","Group size","people",4,4,4,"ASSUMPTION","From the HTML"),
 ("BB","freq","Pooled orders per group","orders/month",0.5,1,2,"ASSUMPTION",""),
 ("BB","months","Active months","months/yr",9,9,9,"ASSUMPTION",""),
 ("BB","basket","Pooled basket value","INR/order",800,1000,1200,"ASSUMPTION","HTML sample ₹888"),
 ("BB","saving","Pack-size saving on the pooled basket","% of basket",0.5,2.2,5,"VERIFIED","Our 20 Dec pull: spend-weighted 2.2% across 159 identical-SKU ladders; median 0%"),
 ("BB","replaced","Separate orders each pooled order replaces","orders",1.5,2,3,"ASSUMPTION","Many roommates already share one cart"),
 ("BB","fee","Fee revenue lost per order removed","INR/order",25,15,10,"PROXY","Handling ₹7-10 and small-cart ₹15 reported by press (Feb 2026); unverified"),
 ("BB","dcost","Delivery cost saved per order removed","INR/order",20,30,40,"ASSUMPTION","Not published"),
 ("BB","gm","Instamart margin on GOV lost to cheaper packs","% of GOV",18,15,12,"ASSUMPTION",""),
 ("BB","newgov","Share of pooled basket that is new to Instamart","%",5,15,30,"ASSUMPTION","From kirana or other apps"),
 ("BB","cm_new","Contribution on new Instamart GOV","% of GOV",-1,1,3,"PROXY","Instamart CM -1.0% of GOV, Q2 FY27 letter"),
]

def params(rows, idea, sc):
    i = SC.index(sc)
    return {r[1]: float(r[4 + i]) for r in rows if r[0] == idea}

def so(p):
    orders = p["societies"] * p["events"] * p["capture"] / 100
    gov = orders * p["heads"] * p["price"]
    contrib = gov * (1 - p["cannib"] / 100) * p["cm"] / 100 - orders * p["incent"] - p["ops"]
    per_order = p["heads"] * p["price"] * (1 - p["cannib"] / 100) * p["cm"] / 100 - p["incent"]
    be_orders = p["ops"] / per_order if per_order > 0 else float("inf")
    be_capture = 100 * be_orders / (p["societies"] * p["events"])
    return {"orders": orders, "gov": gov, "revenue_proxy": gov * p["cm"] / 100, "contribution_before_ops": contrib + p["ops"], "contribution": contrib,
            "contrib_per_order": per_order, "breakeven_orders": be_orders, "breakeven_capture_pct": be_capture,
            "breakeven_events_per_society": be_orders / (p["societies"] * p["capture"] / 100)}

def ch(p):
    adopters = p["students"] * p["eligible"] / 100 * p["adopt"] / 100
    bookings = adopters * p["freq"]
    gov = bookings * p["party"] * p["price"]
    rev = gov * p["take"] / 100
    lost = bookings * p["cannib"] / 100 * p["party"] * p["regular"] * p["take"] / 100
    contrib = rev - lost - bookings * p["incent"] - p["ops"]
    per_booking = p["party"] * p["price"] * p["take"] / 100 - p["cannib"] / 100 * p["party"] * p["regular"] * p["take"] / 100 - p["incent"]
    be_bookings = p["ops"] / per_booking if per_booking > 0 else float("inf")
    be_adopt = 100 * be_bookings / (p["freq"] * p["students"] * p["eligible"] / 100)
    return {"adopters": adopters, "bookings": bookings, "gov": gov, "revenue": rev, "cannibalised_revenue": lost,
            "contribution_before_ops": contrib + p["ops"], "contribution": contrib, "contrib_per_booking": per_booking, "breakeven_bookings": be_bookings,
            "breakeven_adoption_pct": be_adopt}

def ch_restaurant(price=199, food_pct=33, take=8.7, gst=5, labour=15, regular=400, cannib=35):
    """Restaurant view of one ₹199 cover. Price assumed GST-inclusive."""
    net = price / (1 + gst / 100)
    c = net - net * food_pct / 100 - price * take / 100 - labour
    reg_net = regular / (1 + gst / 100)
    reg_c = reg_net - reg_net * food_pct / 100 - regular * take / 100 - labour
    blended = (1 - cannib / 100) * c - cannib / 100 * (reg_c - c)
    return {"net_price": net, "contrib_incremental_cover": c, "contrib_full_price_cover": reg_c, "blended_per_cover": blended}

def lc(p):
    bags = p["venues"] * p["bags"] * p["days"]
    gov = bags * p["price"]
    rev = gov * p["take"] / 100
    lost = bags * p["cannib"] / 100 * p["shelf"] * p["take"] / 100
    contrib = rev - lost - p["ops"]
    per_bag = p["price"] * p["take"] / 100 - p["cannib"] / 100 * p["shelf"] * p["take"] / 100
    return {"bags": bags, "gov": gov, "revenue": rev, "contribution_before_ops": contrib + p["ops"], "contribution": contrib, "contrib_per_bag": per_bag,
            "breakeven_bags_per_venue_day": (p["ops"] / per_bag) / (p["venues"] * p["days"]) if per_bag > 0 else float("inf")}

def bb(p):
    groups = p["students"] * p["hostel"] / 100 * p["adopt"] / 100 / p["group"]
    orders = groups * p["freq"] * p["months"]
    saving_student = p["basket"] * p["saving"] / 100 / p["group"]
    removed = orders * (p["replaced"] - 1)
    swiggy = (removed * (p["dcost"] - p["fee"]) - orders * p["basket"] * p["saving"] / 100 * p["gm"] / 100
              + orders * p["basket"] * p["newgov"] / 100 * p["cm_new"] / 100)
    return {"groups": groups, "pooled_orders": orders, "saving_per_student_per_order": saving_student,
            "saving_per_student_per_year": saving_student * p["freq"] * p["months"],
            "orders_removed": removed, "swiggy_contribution_change": swiggy}

MODELS = {"SO": ("Society Orders + off-peak kitchens", so), "CH": ("Dineout Campus Hours", ch),
          "LC": ("Last Call (surplus on Steal Deals rails)", lc), "BB": ("Instamart Bulk Buy (audit)", bb)}

def run(rows):
    res = {k: {sc: f(params(rows, k, sc)) for sc in SC} for k, (_, f) in MODELS.items()}
    sens = {}
    for k, (_, f) in MODELS.items():
        base = params(rows, k, "base")
        out_key = "swiggy_contribution_change" if k == "BB" else "contribution"
        swings = []
        for r in rows:
            if r[0] != k or r[4] == r[6]:
                continue
            lo, hi = dict(base), dict(base)
            lo[r[1]], hi[r[1]] = float(r[4]), float(r[6])
            a, b = f(lo)[out_key], f(hi)[out_key]
            swings.append({"param": r[1], "label": r[2], "at_pess": a, "at_opt": b, "swing": abs(b - a)})
        sens[k] = sorted(swings, key=lambda s: -s["swing"])
    return res, sens

def audit_basket():
    """HTML sample basket vs identical-SKU savings observed on 20 Dec 2026 (see data/pack_ladders.csv)."""
    html = [("Noodles", 168, 144), ("Soap", 240, 200), ("Biscuits", 180, 150), ("Juice", 300, 250)]
    observed = {"Noodles": (1.3, "Maggi 420 g: 2 x ₹79 = ₹158 vs 420 g x 2 at ₹156"),
                "Soap": (12.8, "Dettol Original 400 g ₹164 vs 750 g ₹268, per gram"),
                "Biscuits": (0.0, "Good Day Cashew 200 g x 4 ₹180 = 4 x ₹45"),
                "Juice": (1.3, "Real Fruit Power Mixed 1 L x 2 ₹231 vs 2 x ₹117")}
    rows = []
    for n, s, g in html:
        pct, ev = observed[n]
        rows.append({"item": n, "html_singles": s, "html_group": g, "html_saving": s - g,
                     "html_saving_pct": round(100 * (s - g) / s, 1), "observed_saving_pct": pct,
                     "observed_saving": round(s * pct / 100, 1), "evidence": ev})
    return rows

def write(rows, res, sens):
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["# Swiggy Food for Thought 2.0 stress test: editable economics model. Edit pess/base/opt in ASSUMPTION rows, then run scripts/economics_model.py --from-csv this-file."])
        w.writerow(["# INR per campus per academic year unless unit says otherwise. VERIFIED = primary source or own MCP pull; PROXY = public stand-in; ASSUMPTION = hypothesis."])
        w.writerow(["section", "idea", "key", "label", "unit", "pess", "base", "opt", "evidence", "note_or_formula"])
        for r in rows:
            w.writerow(["ASSUMPTION", r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]])
        formulas = {
            "SO": {"orders": "societies*events*capture", "gov": "orders*heads*price",
                   "contribution": "gov*(1-cannib)*cm - orders*incent - ops",
                   "contrib_per_order": "heads*price*(1-cannib)*cm - incent", "breakeven_orders": "ops/contrib_per_order",
                   "breakeven_capture_pct": "breakeven_orders/(societies*events)", "breakeven_events_per_society": "breakeven_orders/(societies*capture)", "revenue_proxy": "gov*cm", "contribution_before_ops": "contribution + ops"},
            "CH": {"adopters": "students*eligible*adopt", "bookings": "adopters*freq", "gov": "bookings*party*price",
                   "revenue": "gov*take", "cannibalised_revenue": "bookings*cannib*party*regular*take",
                   "contribution": "revenue - cannibalised_revenue - bookings*incent - ops",
                   "contrib_per_booking": "party*price*take - cannib*party*regular*take - incent",
                   "breakeven_bookings": "ops/contrib_per_booking", "breakeven_adoption_pct": "breakeven_bookings/(freq*students*eligible)", "contribution_before_ops": "contribution + ops"},
            "LC": {"bags": "venues*bags*days", "gov": "bags*price", "revenue": "gov*take", "contribution": "revenue - bags*cannib*shelf*take - ops",
                   "contrib_per_bag": "price*take - cannib*shelf*take", "breakeven_bags_per_venue_day": "ops/contrib_per_bag/(venues*days)", "contribution_before_ops": "contribution + ops"},
            "BB": {"groups": "students*hostel*adopt/group", "pooled_orders": "groups*freq*months",
                   "saving_per_student_per_order": "basket*saving/group", "saving_per_student_per_year": "saving_per_student_per_order*freq*months",
                   "orders_removed": "pooled_orders*(replaced-1)",
                   "swiggy_contribution_change": "orders_removed*(dcost-fee) - pooled_orders*basket*saving*gm + pooled_orders*basket*newgov*cm_new"},
        }
        for k in MODELS:
            for m in res[k]["base"]:
                w.writerow(["OUTPUT", k, m, m.replace("_", " "), "INR or count", *[round(res[k][sc][m], 2) for sc in SC], "CALCULATED", formulas[k].get(m, "")])
        for k in ("SO", "CH", "LC"):
            for n in (10, 100, 1000):
                w.writerow(["SCALE", k, f"contribution_{n}_campuses", f"Contribution across {n} campuses", "INR/yr",
                            *[round(res[k][sc]["contribution"] * n) for sc in SC], "CALCULATED", "contribution*campuses; ignores central fixed costs"])
        for k in MODELS:
            for s in sens[k][:5]:
                w.writerow(["SENSITIVITY", k, s["param"], s["label"], "INR/campus/yr", round(s["at_pess"]), "", round(s["at_opt"]), "CALCULATED", f"swing {round(s['swing'])}; others at base"])
        for b in audit_basket():
            w.writerow(["AUDIT_888", "BB", b["item"], b["evidence"], "INR", b["html_saving"], b["observed_saving"], b["observed_saving_pct"], "VERIFIED", f"HTML assumed {b['html_saving_pct']}%"])
        r = ch_restaurant()
        for k2, v in r.items():
            w.writerow(["RESTAURANT_199", "CH", k2, k2.replace("_", " "), "INR/cover", "", round(v, 1), "", "CALCULATED", "food 33%, take 8.7%, GST 5% incl., labour ₹15, regular ₹400, cannib 35%"])
    JSON_OUT.parent.mkdir(exist_ok=True)
    def clean(o):  # JSON has no Infinity: unreachable break-evens become null
        if isinstance(o, float) and o != o or o in (float("inf"), float("-inf")):
            return None
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        return o
    JSON_OUT.write_text(json.dumps(clean({"assumptions": rows, "results": res, "sensitivity": sens,
                                          "audit": audit_basket(), "restaurant": ch_restaurant()}), indent=1, allow_nan=False))

def read_csv(path):
    rows = []
    for r in csv.reader(open(path)):
        if r and r[0] == "ASSUMPTION":
            rows.append((r[1], r[2], r[3], r[4], float(r[5]), float(r[6]), float(r[7]), r[8], r[9]))
    return rows

def selftest():
    p = params(A, "SO", "base")
    r = so(p)
    assert abs(r["orders"] - 15 * 6 * 0.25) < 1e-9
    assert abs(r["gov"] - 22.5 * 50 * 140) < 1e-6
    assert abs(r["contribution"] - (157500 * 0.9 * 0.077 - 22.5 * 100 - 20000)) < 1e-6
    q = ch(params(A, "CH", "base"))
    assert abs(q["bookings"] - 5000 * 0.3 * 0.08 * 4) < 1e-9
    b = bb(params(A, "BB", "base"))
    assert abs(b["saving_per_student_per_order"] - 1000 * 0.022 / 4) < 1e-9
    assert sum(x["html_saving"] for x in audit_basket()) == 144

if __name__ == "__main__":
    selftest()
    rows = read_csv(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--from-csv" else A
    res, sens = run(rows)
    write(rows, res, sens)
    for k, (name, _) in MODELS.items():
        key = "swiggy_contribution_change" if k == "BB" else "contribution"
        print(f"{name}: " + ", ".join(f"{sc} {res[k][sc][key]:,.0f}" for sc in SC), "| top drivers:", [s["param"] for s in sens[k][:3]])
    print("audit observed saving total:", round(sum(x["observed_saving"] for x in audit_basket()), 1))
    print("restaurant ₹199 cover:", {k: round(v, 1) for k, v in ch_restaurant().items()})
    for k in ("SO", "CH", "LC"):
        print(k, {m: round(v, 1) for m, v in res[k]["base"].items()})
    print("BB", {m: round(v, 1) for m, v in res["BB"]["base"].items()})
