#!/usr/bin/env python3
"""Render swiggy-stress-test.html (and the memo's generated appendix) from ideas.py,
data/economics.json and the pack analyses. Run economics_model.py first.

    python3 -I scripts/build.py
"""
import csv, html, json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ideas import CRITERIA, IDEAS, PANEL, LENS_RANKS  # noqa: E402

ROOT = HERE.parent
econ = json.loads((ROOT / "data/economics.json").read_text())
ladders = list(csv.DictReader(open(ROOT / "data/pack_ladders.csv")))
pack = json.loads((ROOT / "data/pack_summary.json").read_text())
fam = json.loads((ROOT / "data/pack_families_summary.json").read_text())

s = [float(r["unit_saving_pct"]) for r in ladders]
buckets = [("Big pack dearer", sum(x < 0 for x in s)), ("Exactly 0%", sum(x == 0 for x in s)),
           ("0-5%", sum(0 < x < 5 for x in s)), ("5-10%", sum(5 <= x < 10 for x in s)),
           ("10-20%", sum(10 <= x < 20 for x in s)), ("20%+", sum(x >= 20 for x in s))]
by_q = {}
for r in ladders:
    by_q.setdefault(r["query"], []).append(float(r["unit_saving_pct"]))
cats = sorted(([q, len(v), round(statistics.median(v), 1), max(v)] for q, v in by_q.items()), key=lambda x: -x[2])
top = sorted(ladders, key=lambda r: -float(r["unit_saving_pct"]))[:8]
top = [[r["product"][:60], r["small_variant"], float(r["small_price"]), r["big_variant"], float(r["big_price"]), float(r["unit_saving_pct"]), r["big_max_per_order"]] for r in top]
caps = [int(r["big_max_per_order"]) for r in ladders if r["big_max_per_order"] not in ("", "None")]

LANDSCAPE = [
 ["Swiggy Group Ordering (Food)", "Swiggy", "2024", "Shared cart by link/QR; 6% of orders first weekend at 3.7x AOV (company claim)", "Squad Cart, Split It", "Already exists", "https://blog.swiggy.com/2024/08/31/heres-how-swiggy-built-the-group-ordering-feature/"],
 ["Multi-restaurant ordering (up to 5)", "Swiggy", "Oct 2024", "One checkout across restaurants for parties", "Society Orders", "Adjacent", "https://curlytales.com/india/food/hosting-a-diwali-party-swiggy-now-lets-you-order-from-restaurants-at-once/"],
 ["XL EV fleet for bulk orders", "Swiggy", "Oct 2024", "Large orders in one drop, Gurugram first", "Society Orders", "Adjacent", "https://www.swiggy.com/corporate/?p=6669"],
 ["Large Order Fleet (up to 50 people)", "Zomato", "16 Apr 2024", "Electric fleet for party and event orders", "Society Orders", "Competitor", "https://yourstory.com/2024/04/zomato-large-order-fleet-for-serving-groups-of-up-to-50-people"],
 ["Swiggy for Work, Bill to Company (via myBiz)", "Swiggy", "Nov 2025", "Corporate billing for meals", "Society Orders, Bill-to-College", "Adjacent", "https://www.swiggy.com/corporate/press-release/mybiz-by-makemytrip-and-swiggy-join-hands-offer-convenience-to-corporate-travelers/"],
 ["Student Rewards", "Swiggy", "May 2025", "Verified students: free deliveries, deals; reported 20% off Dineout bills over ₹799; 3 lakh students, 3,500 campuses", "Rewards, Campus Hours", "Already exists", "https://www.business-standard.com/finance/personal-finance/free-deliveries-rs-200-off-rs-49-swiggy-deals-student-rewards-explained-125051600878_1.html"],
 ["Campus Streaks", "Swiggy", "Sep 2025", "Twice-weekly campus order targets with cashback, 4,800 campuses", "Rewards", "Already exists", "https://www.prnewswire.com/in/news-releases/swiggy-expands-campus-streaks-a-new-initiative-that-provides-a-fun-way-for-college-students-to-order-and-win-together-302545065.html"],
 ["Toing (budget meals app)", "Swiggy", "Sep 2025 →", "₹99-149 meals for Gen Z; 2 of 3 users new or dormant (Q2 FY27 letter)", "Month End Stretch", "Already exists", "https://inc42.com/buzz/swiggy-toing-app-launch-affordable-meal-delivery/"],
 ["99 Store", "Swiggy", "Jul 2025", "Single meals at ₹99, free Eco Saver delivery, 175+ cities", "Month End Stretch", "Already exists", "https://www.swiggy.com/corporate/press-release/swiggy-introduces-99-store-leads-the-way-in-affordable-market-expansion-with-dishes-at-flat-%e2%82%b999-free-delivery-across-175-cities-in-india/"],
 ["Instamart MaxxSaver", "Swiggy", "Apr 2025", "Automatic discount above ₹999 cart, up to ₹500", "Bulk Buy", "Already exists", "https://yourstory.com/2025/04/swiggy-maxxsaver-rival-zepto-supersaver-quick-commerce"],
 ["Zepto SuperSaver", "Zepto", "2025", "Value mode with ₹999 minimum", "Bulk Buy", "Competitor", "https://www.outlookbusiness.com/news/zepto-to-lauch-supersaver-to-propel-its-average-order-value"],
 ["Dineout Steal Deals, Digital Menu, Cine Dining", "Swiggy", "Q2 FY27 (Oct 2026)", "Single dish at an accessible price for cafés, bakeries, younger impulse diners", "Campus Hours, Last Call", "Already exists / rails", "https://www.swiggy.com/corporate/wp-content/uploads/2026/10/Q2-FY2027-Shareholder-letter.pdf"],
 ["Swiggy inside ChatGPT and Claude (MCP)", "Swiggy", "2025-26", "Ordering Food, Instamart, Dineout through AI assistants", "AI Ordering Agent", "Already exists", "https://www.swiggy.com/corporate/?p=16731"],
 ["Replate / Good to Grab", "Startups (Hyderabad, Bengaluru)", "2025-26", "Discounted end-of-day surplus from bakeries and restaurants", "Last Call", "Precedent", "https://telanganatoday.com/hyderabad-startup-replate-helps-bakeries-reduce-food-waste-with-surprise-bags"],
 ["Too Good To Go", "International", "2016 →", "Surplus surprise bags from bakeries and cafés", "Last Call", "Precedent", "https://www.toogoodtogo.com/en-us/blog/surprise-bag-how-it-works"],
 ["2025 winner: Good Foodies, IIM Lucknow", "Competition", "Jan 2026", "Demand pooling plus social dine-out", "Campus Batching, Campus Hours", "Prior winner", "https://x.com/IIML/status/2012185018207175131"],
]

SOURCES = [
 ["Food for Thought 2.0 official page (rubric 70/30, 5 slides, mandatory campus validation, MCP use assessed, deadline 22 Dec 2026)", "https://www.foodforthoughtchallenge.in/", "Read 20 Dec 2026"],
 ["Swiggy Q2 FY27 shareholder letter (Food CM 7.7% of GOV; Instamart CM -1.0%, AOV ₹708; out-of-home GOV ₹1,508 Cr; Steal Deals; Toing)", "https://www.swiggy.com/corporate/wp-content/uploads/2026/10/Q2-FY2027-Shareholder-letter.pdf", "Downloaded 20 Dec 2026"],
 ["Out-of-home revenue ~₹131 Cr in Q2 (press; used only for the take-rate proxy)", "https://inc42.com/buzz/swiggy-q2-loss-narrows-16-yoy-to-₹922-cr-revenue-jumps-36/", "Search preview, 20 Dec 2026"],
 ["Instamart fee waivers rolled back, Feb 2026 (Financial Express via Magzter)", "https://www.magzter.com/en/stories/newspaper/Financial-Express-Mumbai/SWIGGY-STARTS-ROLLING-BACK-FEE-WAIVERS-ON-INSTAMART", "Search preview; fee amounts unverified"],
 ["Swiggy MCP builder docs (offline copy, swiggy-mcp/docs)", "https://mcp.swiggy.com/builders/docs/", "Local copy, 20 Dec 2026"],
 ["Our read-only Instamart pull: 29 queries, 752 in-stock variants, NMIMS address, 10:17-10:21 UTC 20 Dec 2026", "data/instamart-raw/", "Own data"],
 ["Our earlier Dineout and Food pulls near NMIMS (team's 20 Dec files)", "../../swiggy-mcp/data/", "Own data"],
]

def score_total(scores):
    return sum(scores)

data = {
    "criteria": CRITERIA, "ideas": IDEAS, "panel": PANEL, "lenses": LENS_RANKS,
    "econ": {"assumptions": econ["assumptions"], "results": econ["results"], "audit": econ["audit"], "restaurant": econ["restaurant"]},
    "pack": pack, "fam": fam, "buckets": buckets, "cats": cats, "top": top,
    "caps": [sum(c <= 2 for c in caps), len(caps)], "landscape": LANDSCAPE, "sources": SOURCES,
}

tpl = (HERE / "dashboard_template.html").read_text()
out = tpl.replace("/*__DATA__*/", "const DATA=" + json.dumps(data, ensure_ascii=False) + ";")
(ROOT / "swiggy-stress-test.html").write_text(out)

# ---------- memo appendix (markdown) ----------
md = []
md.append("| # | Idea | Type | Verdict | Confidence | " + " | ".join(f"{c[1]} /{c[2]}" for c in CRITERIA) + " | Total /100 | Range |")
md.append("|" + "---|" * (len(CRITERIA) + 7))
for i, d in enumerate(sorted(IDEAS, key=lambda d: -score_total(d["scores"])), 1):
    t = score_total(d["scores"])
    md.append(f"| {i} | {d['name']} | {d['kind']} | **{d['verdict']}** | {d['conf']} | " + " | ".join(map(str, d["scores"])) + f" | **{t}** | {t-d['band']}-{t+d['band']} |")
(ROOT / "data/score_table.md").write_text("\n".join(md) + "\n")

app = []
for d in IDEAS:
    app.append(f"### {d['name']}\n\n*{d['origin']}* · **{d['kind']}** · verdict **{d['verdict']}** · evidence confidence {d['conf']} · score {score_total(d['scores'])}/100 (±{d['band']})\n")
    app.append(f"**Concept.** {d['pitch']}\n")
    if d["fatal"]:
        app.append(f"**Fatal flaw.** {d['fatal']}\n")
    for k, lab in (("problem", "Problem reality"), ("value", "Value proposition"), ("rtw", "Swiggy's right to win"), ("biz", "Business viability")):
        app.append(f"**{lab}.** {d[k]}\n")
    app.append("**Pre-mortem: why it was shut down six months after launch**\n\n| Failure | Earliest warning signal |\n|---|---|")
    app += [f"| {a} | {b} |" for a, b in d["failures"]]
    app.append("\n**Adversarial panel (analytical perspectives, not interviews)**\n\n| Perspective | Strongest objection / evidence needed |\n|---|---|")
    app += [f"| {p} | {o} |" for p, o in zip(PANEL, d["panel"])]
    app.append(f"\n**Originality:** {d['orig'][0]}. 30-second dismissal: {d['orig'][1]} Best response: {d['orig'][2]}\n")
(ROOT / "data/teardowns.md").write_text("\n".join(app) + "\n")
print("built", ROOT / "swiggy-stress-test.html", len(out), "bytes")

# ---------- assemble the memo ----------
memo = (HERE / "memo_body.md").read_text()
memo += "\n---\n\n## Appendix A. Idea teardowns (generated from scripts/ideas.py)\n\n" + (ROOT / "data/teardowns.md").read_text()
memo += "\n---\n\n## Appendix B. Raw scores (provisional 70/30 rubric)\n\n" + (ROOT / "data/score_table.md").read_text()
memo += "\nUncertainty range = total ± band from evidence confidence (High 4, Medium 7, Low 10). Re-rank under other weights in the dashboard.\n"
(ROOT / "swiggy-stress-test.md").write_text(memo)
print("memo", len(memo), "chars")
