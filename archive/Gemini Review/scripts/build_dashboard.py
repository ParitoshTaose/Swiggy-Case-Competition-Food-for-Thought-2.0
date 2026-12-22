#!/usr/bin/env python3
"""
Generates standalone, offline-ready, printable interactive decision dashboard:
  Gemini Review/swiggy-stress-test.html
Consistent with the visual design language of swiggy-campus.html, hydrated
directly from verified live MCP audit data and quantitative models.
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "archive" / "Gemini Review"
DATA_DIR = OUT_DIR / "data"

models_bundle = json.loads((DATA_DIR / "models_and_scores.json").read_text())
im_summary = json.loads((DATA_DIR / "instamart_audit_summary.json").read_text())
basket_audit = json.loads((DATA_DIR / "basket_landed_cost_audit.json").read_text())
with (DATA_DIR / "instamart_comparable_skus.csv").open() as f:
    im_skus = list(csv.DictReader(f))

# Compact SKU payload for interactive live audit table
skus_compact = [
    {
        "cat": r["category"],
        "name": r["displayName"],
        "brand": r["brand"],
        "sp": r["small_pack"],
        "spx": float(r["small_price"]),
        "lp": r["large_pack"],
        "lpx": float(r["large_price"]),
        "sav": float(r["savings_pct"]),
        "rs": float(r["rupee_saving"]),
        "dist": r["distributable_sealed_multipack"] == "True",
    }
    for r in im_skus
]

# Embedded data payload (strictly non-sensitive, zero PII/tokens)
EMBED_DATA = {
    "models": {
        k: {
            "name": v["name"],
            "vertical": v["vertical"],
            "assumptions": v["assumptions"],
        }
        for k, v in models_bundle["models"].items()
    },
    "weights": models_bundle["weights"],
    "ideas": models_bundle["ideas_scoring"],
    "imSummary": {
        "location": im_summary["location"],
        "timestamp": im_summary["timestamp"],
        "totalProducts": im_summary["total_unique_products_scanned"],
        "comparable": im_summary["exact_comparable_pairs"],
        "all": im_summary["all_comparable"],
        "sealed": im_summary["distributable_sealed_multipacks"],
        "containers": im_summary["unsplittable_larger_containers"],
        "byCategory": im_summary["by_category"],
    },
    "skus": skus_compact,
    "basketAudit": basket_audit,
}

HTML_TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Swiggy Food for Thought 2.0 · Investment Committee Stress Test</title>
<style>
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:20px}
body{
  --ink:#202820;--muted:#525b52;--orange:#e84e0c;--orange-soft:#ffeadb;--orange-border:#f9d4ba;
  --forest:#223b30;--forest-soft:#e4f2e9;--mint:#daf0df;--amber:#fff3c8;--amber-ink:#8a5a00;
  --red:#b42318;--red-soft:#fde8e8;--line:#dadcd2;--bg:#fffdf7;--card:#ffffff;--cream:#faf9f2;
  background:var(--bg);color:var(--ink);margin:0;font:15.5px/1.55 Arial,sans-serif;
}
main,header,footer{width:min(1180px,92%);margin:auto}
header,nav,.row,.brand,.tag,.pills,.flex-wrap{display:flex;align-items:center;gap:14px}
header,.row{justify-content:space-between}
header{min-height:78px;border-bottom:1px solid var(--line);flex-wrap:wrap;padding:12px 0}
.brand{font-size:18px;letter-spacing:-.5px;gap:10px;font-weight:800}
.brand svg{width:36px;height:36px;flex-shrink:0}
nav{flex-wrap:wrap;gap:16px}
nav a{text-decoration:none;font-size:13.5px;font-weight:700;color:var(--ink)}
nav a:hover,footer a:hover{color:var(--orange)}
a{color:inherit;text-underline-offset:3px}
button,.btn{
  background:transparent;border:1px solid var(--ink);border-radius:30px;padding:8px 16px;
  font:700 13.5px Arial,sans-serif;color:var(--ink);cursor:pointer;transition:background .15s,color .15s;
}
button:hover,.btn:hover{background:#39493e;color:#fff}
button[aria-pressed=true],button.active{background:var(--forest);color:#fff;border-color:var(--forest)}
.btn-primary{background:var(--ink);color:#fff;text-decoration:none;display:inline-flex;align-items:center;gap:8px;padding:12px 20px}
.btn-orange{background:var(--orange);color:#fff;border-color:var(--orange)}
.btn-orange:hover{background:#c23d06;border-color:#c23d06}

.tag,small,th,.mono{font:700 11.5px/1.45 'Courier New',monospace;text-transform:uppercase;letter-spacing:1px}
.tag{color:#b63c07;gap:10px}
.tag:before{content:'';width:22px;height:2px;background:currentColor}
h1,h2,h3,h4,p{margin:0}
h1,h2,h3{line-height:1.08;letter-spacing:-.04em}
h1{font-size:clamp(38px,4.8vw,64px);margin:14px 0 16px}
h2{font-size:clamp(28px,3.2vw,42px);margin:10px 0 12px}
h3{font-size:21px;letter-spacing:-.025em;margin:8px 0}
h4{font-size:16px;margin:0 0 6px}
em{color:var(--orange);font:inherit}
p{color:var(--muted);max-width:74ch}
section{padding:48px 0;border-top:1px solid var(--line)}

.hero{padding:42px 0 36px;display:grid;grid-template-columns:1.15fr .85fr;gap:28px;align-items:start}
.verdict-box{background:var(--forest);color:#fff;border-radius:22px;padding:24px;border:1px solid #182b23}
.verdict-box p,.verdict-box li{color:#e2efe4;font-size:14.5px}
.verdict-box .tag{color:#ffba8c}
.verdict-box h3{color:#fff;margin:8px 0 10px;font-size:22px}
.verdict-box ul{margin:10px 0 0;padding-left:18px}
.verdict-box li{margin:6px 0}

.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:22px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px}
.kpi strong{display:block;font-size:28px;letter-spacing:-.04em;margin:4px 0;color:var(--ink)}
.kpi.bad{background:var(--red-soft);border-color:#f5b8b4}.kpi.bad strong{color:var(--red)}
.kpi.good{background:var(--forest-soft);border-color:#b8dec5}.kpi.good strong{color:#175438}
.kpi.warn{background:var(--amber);border-color:#ebd694}.kpi.warn strong{color:var(--amber-ink)}
.kpi.org{background:var(--orange-soft);border-color:var(--orange-border)}.kpi.org strong{color:#b63c07}

.panel{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px;margin-top:20px}
.grid-2{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:18px}
.grid-3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}
.card.cream{background:var(--cream)}
.card.mint{background:var(--forest-soft)}
.card.peach{background:var(--orange-soft);border-color:var(--orange-border)}
.card.amber{background:var(--amber)}

.badge{
  display:inline-block;padding:3px 9px;border-radius:20px;font:700 11px/1.3 'Courier New',monospace;
  text-transform:uppercase;letter-spacing:.4px;white-space:nowrap;
}
.b-build{background:#185a3a;color:#fff}
.b-val{background:#0b666a;color:#fff}
.b-pivot{background:#b4690e;color:#fff}
.b-defer{background:#5c665d;color:#fff}
.b-kill{background:var(--red);color:#fff}
.b-conf{background:#eceee7;color:#2e382f}

.controls{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.bar-row{display:grid;grid-template-columns:255px 1fr 125px 130px;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid #eeefe8;font-size:14px}
.bar-row:last-child{border-bottom:none}
.bar-track{background:#f1f2ea;height:14px;border-radius:8px;overflow:hidden;position:relative}
.bar-fill{height:100%;border-radius:8px;transition:width .25s ease}
.bar-meta{font-size:12px;color:var(--muted);margin-top:2px}
.fatal-note{font-size:12px;color:var(--red);font-weight:700;margin-top:2px}

.sliders{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:14px;padding:16px;background:var(--cream);border-radius:14px;border:1px solid var(--line)}
.slider-item label{display:flex;justify-content:space-between;font-size:12px;font-weight:700;margin-bottom:4px}
.slider-item input[type=range]{width:100%;accent-color:var(--orange)}

table{width:100%;border-collapse:collapse;font-size:13.8px}
td,th{text-align:left;border-bottom:1px solid var(--line);padding:10px 8px;vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
th{color:#3c463d;background:#fafaf4}
tr.neg td.num.sav{color:var(--red);font-weight:700}
tr.pos td.num.sav{color:#156546;font-weight:700}
tr.zero td.num.sav{color:#788078}
.scroll-x{overflow-x:auto}
.scroll-y{max-height:420px;overflow-y:auto;border:1px solid var(--line);border-radius:14px}

.econ-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:20px;margin-top:16px;align-items:start}
.inputs-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.inp-box{background:var(--cream);border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.inp-box label{display:block;font-size:11.5px;font-weight:700;color:#39433a;margin-bottom:4px}
.inp-box input{width:100%;padding:6px 8px;border:1px solid #c5c9bc;border-radius:8px;font:700 14px Arial,sans-serif;background:#fff;color:var(--ink)}
.inp-box .hint{font-size:11px;color:#687268;margin-top:3px}

.out-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.out-box{border:1px solid var(--line);border-radius:14px;padding:14px;background:#fff}
.out-box strong{display:block;font-size:23px;letter-spacing:-.03em;margin-top:4px}
.out-box.pos{background:var(--forest-soft);border-color:#b2d9bf}.out-box.pos strong{color:#145234}
.out-box.neg{background:var(--red-soft);border-color:#f3b5b0}.out-box.neg strong{color:var(--red)}

.tornado-row{display:grid;grid-template-columns:175px 1fr 90px;gap:10px;align-items:center;padding:6px 0;font-size:13px}
.tornado-bar{height:12px;border-radius:6px;background:var(--orange)}

details{border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin-top:12px;background:#fff}
summary{cursor:pointer;font-weight:700;font-size:16px;display:flex;justify-content:space-between;align-items:center;gap:12px;list-style:none}
summary::-webkit-details-marker{display:none}
details[open]{border-color:#b5bcb0}
.detail-body{margin-top:14px;padding-top:14px;border-top:1px solid #eceee7;font-size:14px}
.detail-cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.detail-body ul{margin:6px 0;padding-left:18px;color:var(--muted)}
.detail-body li{margin:4px 0}

.note{font-size:13px;color:#61695e;margin-top:12px}
.tab-panel{display:none}.tab-panel.active{display:block}

footer{padding:30px 0 48px;border-top:1px solid var(--line);font-size:13.5px}
footer a{display:inline-block;margin:8px 14px 0 0}

@media(max-width:960px){
  .hero,.econ-grid,.grid-2,.grid-3,.detail-cols{grid-template-columns:1fr}
  .kpis{grid-template-columns:1fr 1fr}
  .sliders{grid-template-columns:1fr 1fr}
  .bar-row{grid-template-columns:1fr;gap:6px}
}
@media(max-width:560px){
  .kpis,.inputs-grid,.out-grid,.sliders{grid-template-columns:1fr}
  nav a{display:none}
}
@media print{
  body{print-color-adjust:exact;font-size:11.5px}
  nav,.no-print,.controls,.sliders{display:none!important}
  section{padding:18px 0}
  .panel,.card,details,.verdict-box,.kpi{break-inside:avoid}
  .scroll-y{max-height:none;overflow:visible}
  .tab-panel{display:block!important;margin-top:14px}
}
</style>
</head>
<body>

<header>
  <div class="brand">
    <svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="12" fill="#fc621c"/><path d="M9 12h22a11 11 0 0 1-22 0M11 26h18M15 9l2-4m5 4 2-4" fill="white" stroke="white" stroke-width="2.5" stroke-linecap="round"/></svg>
    <span>Food for Thought 2.0 · IC Stress Test</span>
  </div>
  <nav>
    <a href="#verdict">Verdict</a>
    <a href="#ranking">16-Idea Matrix</a>
    <a href="#instamart-audit">Live 68-SKU Audit</a>
    <a href="#economics">Unit Economics</a>
    <a href="#teardowns">Teardowns &amp; Failures</a>
    <a href="#originality">Competition</a>
    <a href="#validation">48h Validation</a>
    <a href="#pitch">Final Pitch</a>
    <button onclick="window.print()" class="no-print">Print / PDF</button>
  </nav>
</header>

<main>

<!-- HERO / EXECUTIVE VERDICT -->
<div class="hero" id="verdict">
  <div>
    <div class="tag">Independent Investment Committee · 20 Dec 2026</div>
    <h1>Kill Bulk Buy.<br>Build <em>Care Wallet</em><br>or <em>Campus Bulk</em>.</h1>
    <p>An unvarnished audit of all 11 existing proposals and 5 overlooked opportunities—grounded in a live read-only Swiggy MCP pull of <strong>68 comparable Instamart SKUs</strong> at NMIMS Mumbai, FY26 Swiggy financials, and 3-scenario P&amp;Ls.</p>
    <div class="controls" style="margin-top:20px">
      <a class="btn btn-primary" href="#instamart-audit">See Live 68-SKU Audit ↓</a>
      <a class="btn" href="#economics" style="text-decoration:none">Open Unit Economics Lab</a>
    </div>
  </div>
  <div class="verdict-box">
    <div class="tag">Executive IC Resolution</div>
    <h3>Reject Both Original Frontrunners</h3>
    <ul>
      <li><strong>KILL `Instamart Bulk Buy` (49.8/100):</strong> Live audit proves <strong>0.00% median savings</strong> (52.3% save ₹0; 6.2% cost MORE). Realistic basket saves <strong>₹2.25/student</strong> vs. manual shared cart; loses <strong>-₹2.79 Cr EBITDA</strong> at 1k campuses.</li>
      <li><strong>HOLD `Dineout Campus Hours` (68.8/100) as Backup Only:</strong> Beats Bulk Buy on per-table margin (+₹33 Swiggy / +₹96 cafe), but <strong>0/10 NMIMS cafes are &lt;1 km</strong>, 100% already discount on Dineout, loses <strong>-₹4.42 Cr</strong> after BD, and overlaps 2025 IIML winner.</li>
      <li><strong>TOP BET — `Swiggy Care Wallet` (Overlooked #3 · 83.0/100):</strong> Privacy-shielded, parent-funded weekly-drip Swiggy Money + Exam Care Packs. Zero discounts/group/AI. Scales to <strong>₹225.2 Cr Inc GMV &amp; +₹4.98 Cr Net EBITDA</strong> at 1k campuses.</li>
      <li><strong>IMMEDIATE FALLBACK — `Swiggy Campus Bulk` (Pivoted Society Orders · 80.7/100):</strong> Self-serve ₹165/pax club catering via Swiggy for Work + XL Fleet + GST invoices. <strong>0% competition overlap</strong>; fastest 3-hr validation tonight.</li>
    </ul>
  </div>
</div>

<div class="kpis">
  <div class="kpi bad">
    <small>Live Instamart Median Pack Saving</small>
    <strong>0.00%</strong>
    <span style="font-size:13px;color:#7a1c15">34 of 65 sealed multipacks save ₹0 (NMIMS live MCP, n=68)</span>
  </div>
  <div class="kpi org">
    <small>HTML Claim vs. Live Reality</small>
    <strong>₹36 → ₹2.25</strong>
    <span style="font-size:13px;color:#8c2e06">Per-student saving on realistic 6-item ₹901 basket vs. shared cart</span>
  </div>
  <div class="kpi good">
    <small>#1 Overall &amp; Real Business</small>
    <strong>83.0 / 100</strong>
    <span style="font-size:13px;color:#175438">Swiggy Care Wallet · +₹4.98 Cr Net EBITDA @ 1,000 campuses</span>
  </div>
  <div class="kpi warn">
    <small>Binding Go/No-Go Window</small>
    <strong>3 Hours Today</strong>
    <span style="font-size:13px;color:#7a4f00">7:00 PM IST decision gate: Care Wallet vs. Campus Bulk</span>
  </div>
</div>

<!-- SECTION 1: 16-IDEA INTERACTIVE RANKING & ADJUSTABLE RUBRIC -->
<section id="ranking">
  <div class="tag">01 / Rebuilt 100-Point Evaluation Framework</div>
  <h2>All 16 Ideas Ranked — Live Adjustable Rubric</h2>
  <p>We discarded the arbitrary 40-point HTML scores and rebuilt a transparent 100-point rubric aligned to the verified <strong>70% Business Case / 30% Prototype</strong> split. Switch strategic perspectives or drag any weight slider to stress-test whether the winner changes.</p>

  <div class="panel">
    <div class="row flex-wrap">
      <div>
        <small>1. Rubric Preset</small>
        <div class="controls" id="rubric-presets">
          <button data-preset="competition" aria-pressed="true">Competition (70/30)</button>
          <button data-preset="real_business" aria-pressed="false">Real-World Business</button>
          <button data-preset="validation_48h" aria-pressed="false">48-Hr Validation Speed</button>
          <button data-preset="long_term_strat" aria-pressed="false">Long-Term Strategy</button>
        </div>
      </div>
      <div>
        <small>2. Filter Pool</small>
        <div class="controls" id="pool-filters">
          <button data-filter="all" aria-pressed="true">All 16</button>
          <button data-filter="top" aria-pressed="false">Viable Top 4</button>
          <button data-filter="existing" aria-pressed="false">Existing 11</button>
          <button data-filter="overlooked" aria-pressed="false">Overlooked 5</button>
          <button data-filter="killed" aria-pressed="false">Killed Only</button>
        </div>
      </div>
    </div>

    <details style="margin-top:8px;background:var(--cream)" class="no-print">
      <summary><span>Customize 10 Criterion Weights (Live Re-Ranking)</span><small id="weight-sum-label">Total Weight: 100 pts (70 Biz / 30 Proto)</small></summary>
      <div class="sliders" id="weight-sliders"></div>
      <div style="margin-top:10px;display:flex;justify-content:flex-end">
        <button id="reset-weights">Reset to Competition 70/30</button>
      </div>
    </details>

    <div id="ranking-chart" style="margin-top:16px" aria-live="polite"></div>
    <p class="note"><strong>Robustness Finding:</strong> <em>Swiggy Care Wallet</em> wins 3 of 4 rubrics (Competition, Real Business, Long-Term Strategy), while <em>Swiggy Campus Bulk</em> wins 48-Hr Validation (narrower ±6 uncertainty). Under <strong>no</strong> reasonable weighting do <em>Instamart Bulk Buy</em> or <em>Dineout Campus Hours</em> rank in the Top 2.</p>
  </div>
</section>

<!-- SECTION 2: LIVE 68-SKU INSTAMART AUDIT & LANDED COST FORENSICS -->
<section id="instamart-audit">
  <div class="tag">02 / Live Swiggy MCP Forensic Audit (NMIMS Mumbai, 20 Dec 2026)</div>
  <h2>Why `Instamart Bulk Buy` Collapsed on Live Data</h2>
  <p>We pulled <strong>147 live products</strong> (68 exact multi-variant comparable pairs; 65 sealed distributable multipacks) via read-only <code>instamart search_products</code> at Vile Parle West / NMIMS (19.1035, 72.8371) across the exact 4 categories in <code>swiggy-campus.html</code>. <em>Point-in-time single-campus audit; rate-limited by Swiggy MCP at ~14 calls/min.</em></p>

  <div class="grid-2">
    <div class="card">
      <div class="row"><small>Interactive 5-Baseline Landed Cost Audit</small><span class="badge b-kill">Live Data</span></div>
      <h3 style="margin-top:8px">Test Whether 4 Roommates Actually Save</h3>
      <p style="font-size:13.5px;margin-bottom:12px">Adjust fees, Swiggy One status, and coordination value to compare all 5 baselines on our live ₹901 realistic hostel basket (Maggi, Dettol, Good Day, Real Juice, Coke, Parle-G).</p>
      <div class="inputs-grid">
        <div class="inp-box">
          <label for="lc-basket">Basket Singles Value (₹)</label>
          <input type="number" id="lc-basket" value="901" min="400" max="2500" step="10">
        </div>
        <div class="inp-box">
          <label for="lc-savpct">Multipack Saving % (Live: 1.0%–3.1%)</label>
          <input type="number" id="lc-savpct" value="1.0" min="0" max="25" step="0.5">
          <div class="hint">Live realistic: 1.0% · Weighted avg: 3.12% · HTML claim: 16.2%</div>
        </div>
        <div class="inp-box">
          <label for="lc-hand">Handling Fee / Order (₹)</label>
          <input type="number" id="lc-hand" value="10" min="0" max="25" step="1">
        </div>
        <div class="inp-box">
          <label for="lc-deliv">Non-One Delivery Fee (₹)</label>
          <input type="number" id="lc-deliv" value="25" min="0" max="60" step="5">
        </div>
        <div class="inp-box">
          <label for="lc-maxx">Maxxsaver Auto Discount ≥₹999 (₹)</label>
          <input type="number" id="lc-maxx" value="60" min="0" max="250" step="10">
        </div>
        <div class="inp-box">
          <label for="lc-coord">Coordination Hassle Value / Student (₹)</label>
          <input type="number" id="lc-coord" value="20" min="0" max="100" step="5">
          <div class="hint">Time + WhatsApp herding + UPI chasing + upfront credit risk</div>
        </div>
      </div>
      <div id="landed-cost-out" style="margin-top:14px"></div>
    </div>

    <div class="card">
      <div class="row"><small>Live Category Summary (n = 68)</small><span class="badge b-conf">Verified MCP</span></div>
      <h3 style="margin-top:8px">Savings Distribution Across 68 SKUs</h3>
      <div class="scroll-x" style="margin-top:10px">
        <table>
          <thead>
            <tr><th>Category</th><th class="num">Pairs</th><th class="num">Median</th><th class="num">Wt. Avg</th><th class="num">≥5%</th><th class="num">More Exp.</th></tr>
          </thead>
          <tbody id="cat-summary-body"></tbody>
        </table>
      </div>
      <div class="card peach" style="margin-top:14px;padding:14px">
        <h4>Key Live Findings That Break the HTML Prototype</h4>
        <ul style="margin:6px 0 0;padding-left:18px;font-size:13.5px;color:#3a281d">
          <li><strong>52.3% (34/65)</strong> of sealed distributable multipacks save literally <strong>0.0%</strong> (Parle-G, Good Day, Real Orange, Maggi Double Masala, Maggi Atta, Maggi Pazzta).</li>
          <li><strong>Dettol sells NO single bars</strong> — smallest SKU is already a 400g 4-pack (₹164), and 750g Lime Fresh costs <strong>24.9% MORE per 100g</strong>!</li>
          <li><strong>Oreo Vanilla 125g×3 (₹111)</strong> costs <strong>22.9% MORE per 100g</strong> than ₹10 single packs!</li>
          <li><strong>80%+ of savings</strong> in group ordering come from sharing 1 cart + hitting existing <strong>Maxxsaver (≥₹999)</strong>, NOT SKU-matching multipacks.</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="row flex-wrap">
      <div>
        <small>Explore All 68 Live Comparable SKUs (Vile Parle West / NMIMS)</small>
        <div class="controls" id="sku-cat-filters">
          <button data-cat="ALL" aria-pressed="true">All 68</button>
          <button data-cat="Instant Noodles" aria-pressed="false">Noodles (14)</button>
          <button data-cat="Biscuits & Cookies" aria-pressed="false">Biscuits (34)</button>
          <button data-cat="Beverages & Juice" aria-pressed="false">Beverages (16)</button>
          <button data-cat="Bath & Soap" aria-pressed="false">Bath &amp; Soap (4)</button>
        </div>
      </div>
      <label style="font-size:13.5px;font-weight:700;cursor:pointer">
        <input type="checkbox" id="sku-sealed-only" checked style="accent-color:var(--forest);margin-right:6px">
        Sealed individually distributable packs only (n=65)
      </label>
    </div>
    <div class="scroll-y">
      <table>
        <thead>
          <tr><th>Category</th><th>Product</th><th>Small Pack</th><th class="num">Small ₹</th><th>Multipack</th><th class="num">Multi ₹</th><th class="num">Unit Saving %</th><th class="num">₹ Saved</th></tr>
        </thead>
        <tbody id="sku-table-body"></tbody>
      </table>
    </div>
  </div>
</section>

<!-- SECTION 3: INTERACTIVE UNIT ECONOMICS & SENSITIVITY LAB -->
<section id="economics">
  <div class="tag">03 / Editable Quantitative Business Models</div>
  <h2>Unit Economics, Scenario Switching &amp; Sensitivity Lab</h2>
  <p>Each vertical uses its own true business model (Cross-Vertical Swiggy Money + Float for Care Wallet; B2B XL Fleet Food for Campus Bulk; Dineout Commission for Campus Hours; FMCG Instamart for Killed Bulk Buy). Edit any assumption live to recalculate contribution, Net EBITDA, break-even adoption, and tornado sensitivity.</p>

  <div class="panel">
    <div class="row flex-wrap">
      <div>
        <small>Select Business Model</small>
        <div class="controls" id="econ-model-btns">
          <button data-model="care_wallet" aria-pressed="true">#1 Swiggy Care Wallet</button>
          <button data-model="campus_bulk" aria-pressed="false">#2 Swiggy Campus Bulk</button>
          <button data-model="dineout_hours" aria-pressed="false">#3 Dineout Campus Hours</button>
          <button data-model="instamart_bulk_killed" aria-pressed="false">Killed: Instamart Bulk Buy</button>
        </div>
      </div>
      <div>
        <small>Scenario Preset</small>
        <div class="controls" id="econ-scen-btns">
          <button data-scen="pessimistic" aria-pressed="false">Pessimistic</button>
          <button data-scen="base" aria-pressed="true">Base</button>
          <button data-scen="optimistic" aria-pressed="false">Optimistic</button>
        </div>
      </div>
      <div>
        <small>Campus Scale</small>
        <div class="controls" id="econ-scale-btns">
          <button data-scale="10" aria-pressed="false">10 Campuses</button>
          <button data-scale="100" aria-pressed="true">100 Campuses</button>
          <button data-scale="1000" aria-pressed="false">1,000 Campuses</button>
        </div>
      </div>
    </div>

    <div class="econ-grid">
      <div>
        <div class="row" style="margin-bottom:10px">
          <h3 id="econ-title" style="margin:0"></h3>
          <span class="badge b-conf" id="econ-vertical"></span>
        </div>
        <div class="inputs-grid" id="econ-inputs"></div>
      </div>

      <div>
        <h3 style="margin:0 0 10px">Calculated Annual Outputs</h3>
        <div class="out-grid" id="econ-outputs"></div>

        <div class="card cream" style="margin-top:14px">
          <small>Dynamic One-Way Sensitivity (±25% Swing on Incremental CM)</small>
          <div id="econ-tornado" style="margin-top:10px"></div>
        </div>

        <div class="card" style="margin-top:14px">
          <small>10 → 100 → 1,000 Campus Base Scaling Curve (Net EBITDA)</small>
          <div id="econ-scaling" style="margin-top:8px"></div>
        </div>
      </div>
    </div>
    <p class="note">Full 147-row model with explicit Verified / Proxy / Hypothetical tags exported in <code>swiggy-economics.csv</code>. Anchored to verified Swiggy Q4 FY26 metrics (Food Adj EBITDA 3.3% GOV, Instamart CM -1.8% GOV / ₹700 AOV, Dineout Adj EBITDA 0.8% GOV).</p>
  </div>
</section>

<!-- SECTION 4: EXPANDABLE IDEA TEARDOWNS, ADVERSARIAL PANEL & FAILURE MODES -->
<section id="teardowns">
  <div class="tag">04 / First-Principles Teardowns, Adversarial Objections &amp; 6-Month Post-Mortems</div>
  <h2>Deep Scrutiny of Top Contenders &amp; Killed Concepts</h2>
  <p>Expand any card to review problem reality, Swiggy's right to win, 10-perspective analytical stress tests (CEO, CFO, Product, Ops, Restaurant, Student, Admin, Eng, Judge, Rival), and the 5 most plausible 6-month shutdown causes with earliest warning signals.</p>

  <details open>
    <summary><span>#1 · Swiggy Care Wallet (Overlooked #3 — Parent-Funded Weekly-Drip Allowance &amp; Exam Care Packs)</span><span class="badge b-build">BUILD / VALIDATE TODAY · 83.0</span></summary>
    <div class="detail-body">
      <div class="detail-cols">
        <div>
          <h4>Problem Reality &amp; Swiggy's Right to Win</h4>
          <ul>
            <li><strong>Recurring Pain:</strong> India's 11–12M outstation students run broke in Week 3–4 on lump-sum UPI allowances and split orders 50/50 across Swiggy, Zomato, Blinkit, and Zepto. Parents remit ₹5k–₹15k/mo while worrying about skipped meals and exams.</li>
            <li><strong>Zero Discount / Non-Group / Non-AI:</strong> 100% parent-funded via <strong>Swiggy Money</strong> (GA on MCP Sep 30, 2026) + <code>create_address</code> receiver flow (Aug 2026) + <code>add_gift_pack_to_cart</code> (Nov 2026).</li>
            <li><strong>Unique Structural Moat:</strong> Only Swiggy combines hot Food Delivery + 10-min Instamart Groceries under one wallet in one app. Zomato (Food-only) and Blinkit/Zepto (Grocery-only) cannot replicate a single-allowance super-wallet.</li>
            <li><strong>Economics:</strong> 1,000 campuses (2.6% total student penetration) → <strong>₹225.2 Cr Inc GMV, +₹8.5 Cr Inc CM (+3.8%), +₹4.98 Cr Net EBITDA</strong>, plus 4.5% float yield &amp; 0.4% PG savings.</li>
          </ul>
        </div>
        <div>
          <h4>6-Month Post-Mortem Failure Modes &amp; Earliest Signals</h4>
          <ul>
            <li><strong>1. Student Autonomy Backlash:</strong> Perceived as parental surveillance. <em>Signal (Wk 1):</em> Invite acceptance &lt;35%. <em>Mitigation:</em> Hard Privacy Shield (zero item/restaurant visibility).</li>
            <li><strong>2. Parent UPI Inertia:</strong> Parents stick to 3-sec PhonePe transfers. <em>Signal (Wk 2):</em> First-load conversion &lt;25%.</li>
            <li><strong>3. High Cannibalisation (&gt;75%):</strong> Only Swiggy loyalists enroll. <em>Signal (Mo 2):</em> Monthly GMV lift vs. control &lt;12%.</li>
            <li><strong>4. RBI PPI / KYC Friction:</strong> Reload hurdles drop non-tech parents. <em>Signal (Wk 2):</em> Onboarding completion &lt;40%.</li>
            <li><strong>5. Direct-UPI Workaround:</strong> Students ask parents to bypass Monday drip. <em>Signal (Mo 3):</em> Auto-reload retention &lt;45%.</li>
          </ul>
        </div>
      </div>
    </div>
  </details>

  <details>
    <summary><span>#2 · Swiggy Campus Bulk (Pivoted Society Orders — ₹165/pax Self-Serve XL Fleet + GST Invoice)</span><span class="badge b-val">FALLBACK / FASTEST VALIDATION · 80.7</span></summary>
    <div class="detail-body">
      <div class="detail-cols">
        <div>
          <h4>Why ₹100/Meal Failed &amp; How Pivoting Saves It</h4>
          <ul>
            <li><strong>₹100 Stress-Test Failure:</strong> Standard 22% commission + ₹15 packaging + ₹5 delivery leaves restaurants ₹58/meal — impossible against ₹75–₹90 local halwais.</li>
            <li><strong>Pivoted Wedge:</strong> Target <strong>₹140–₹220 branded workshop, hackathon, placement &amp; fest crew meals</strong> (65 pax × ₹165 = ₹10,725 AOV) using Swiggy for Work + XL Fleet at 12% B2B bulk take rate.</li>
            <li><strong>Zero Cannibalisation &amp; 0% Competition Overlap:</strong> 95% offline-to-online GMV; +₹626 CM/order (+5.7% to +10.9% CM); literally <strong>0 of 21</strong> public 2025/2026 entries pitched club catering.</li>
            <li><strong>Must Be Self-Serve:</strong> Breaks even at 1,000 campuses (+₹0.06 Cr Base; +₹0.89 Cr at 100 campuses Optimistic) ONLY if onboarding is zero-touch digital (₹5k/campus/yr), never field sales.</li>
          </ul>
        </div>
        <div>
          <h4>6-Month Post-Mortem Failure Modes &amp; Earliest Signals</h4>
          <ul>
            <li><strong>1. Offline Caterer Price Undercut:</strong> Halwais win by 25%. <em>Signal (Mo 1):</em> Quote win-rate &lt;10%.</li>
            <li><strong>2. Reimbursement Credit Gap:</strong> Clubs demand 30-day college credit instead of upfront UPI. <em>Signal (Wk 3):</em> Payment drop-off &gt;40% on &gt;₹8k orders.</li>
            <li><strong>3. Peak Kitchen SLA Miss:</strong> Late delivery ruins seminar. <em>Signal (Mo 1):</em> On-time rate &lt;92%.</li>
            <li><strong>4. Sales-Led BD Bloat:</strong> Human AM cost exceeds ₹11.5k/campus contribution. <em>Signal (Mo 2):</em> Club CAC &gt;₹2,500.</li>
            <li><strong>5. Officer Graduation Churn:</strong> Annual committee turnover resets habits. <em>Signal (Mo 6):</em> Semester retention &lt;35%.</li>
          </ul>
        </div>
      </div>
    </div>
  </details>

  <details>
    <summary><span>#3 · Dineout Campus Hours (Research Doc Frontrunner — Off-Peak ₹199–₹219 Squad Tables)</span><span class="badge b-pivot">BACKUP ONLY · 68.8</span></summary>
    <div class="detail-body">
      <div class="detail-cols">
        <div>
          <h4>Dual-Sided ₹199 Audit &amp; Live NMIMS Evidence</h4>
          <ul>
            <li><strong>Per-Table Economics Work:</strong> On an empty 3–5 PM seat, ₹199 ex-GST − ₹70 food cost − ₹21 commission/GST/PG − ₹12 ops = <strong>+₹96/cover (+₹385/4-pax table)</strong> for the cafe and <strong>+₹37/table</strong> for Swiggy.</li>
            <li><strong>Live NMIMS Audit Exposes Supply Desert:</strong> <strong>0 of 10 top Dineout cafes are &lt;1 km</strong> (closest 1.4 km, median 5.15 km); median cost for two is ₹1,100; <strong>100% already run 10–25% Dineout offers</strong>.</li>
            <li><strong>Scale Failure:</strong> At ₹33/table CM, merchant BD onboarding causes <strong>-₹0.89 Cr (100 camp)</strong> and <strong>-₹4.42 Cr (1k camp)</strong> Net EBITDA loss.</li>
            <li><strong>Crowded Pitch:</strong> Direct overlap with 2025 Winner (IIML) + 5+ public 2026 repos + Eatigo India historical struggle.</li>
          </ul>
        </div>
        <div>
          <h4>6-Month Post-Mortem Failure Modes &amp; Earliest Signals</h4>
          <ul>
            <li><strong>1. Non-Metro Supply Desert:</strong> IITs/NITs/BITS 5–15 km from Dineout cafes. <em>Signal (Mo 1):</em> &lt;5 venues &lt;2 km at 70% of campuses.</li>
            <li><strong>2. Merchant Churn (Table-Hogging):</strong> 6 students occupy Wi-Fi tables for 3 hrs. <em>Signal (Mo 2):</em> Monthly merchant churn &gt;20%.</li>
            <li><strong>3. Timetable &amp; Auto-Fare Clash:</strong> ₹120 auto kills ₹199 bargain. <em>Signal (Wk 3):</em> Search-to-book CVR &lt;3%.</li>
            <li><strong>4. Group No-Shows:</strong> Free bookings flake. <em>Signal (Wk 4):</em> Seated rate &lt;65%.</li>
            <li><strong>5. BD Payback Collapse:</strong> BD cost &gt;3× quarterly commission.</li>
          </ul>
        </div>
      </div>
    </div>
  </details>

  <details>
    <summary><span>KILLED · Instamart Bulk Buy (Original HTML Favourite) + 7 Other Killed Existing Ideas</span><span class="badge b-kill">KILL IMMEDIATELY · 47.8–59.4</span></summary>
    <div class="detail-body">
      <div class="detail-cols">
        <div>
          <h4>Instamart Bulk Buy (49.8/100) — Fatal Flaws</h4>
          <ul>
            <li><strong>Empirical Collapse:</strong> 0.00% median savings across 68 live SKUs; ₹2.25/student realistic basket gain; 80%+ savings actually come from manual shared cart + existing Maxxsaver (≥₹999).</li>
            <li><strong>Negative Instamart CM:</strong> Consolidating solo orders eliminates handling/delivery fees while shifting mix into 12–13% gross margin FMCG staples (<strong>-5.5% Inc CM; -₹2.79 Cr Net EBITDA @ 1k campuses</strong>).</li>
            <li><strong>DealShare / CityMall Precedent:</strong> Indian social group-buying grocery collapsed/pivoted under thin retail margins and logistics drag.</li>
          </ul>
        </div>
        <div>
          <h4>Why the Remaining 7 Existing Concepts Are Killed</h4>
          <ul>
            <li><strong>Month End Stretch (49.4):</strong> Actively teaches students to spend LESS on Swiggy; ₹57/meal impossible under kettle/no-fridge/fee constraints.</li>
            <li><strong>Hostel Pantry (48.2):</strong> Manual logging decays to 0% in 14 days; offline leakage + roommate free-riding; redundant with <code>your_go_to_items</code>.</li>
            <li><strong>Last Call (47.8):</strong> Existential FSSAI food-safety liability in Indian heat; delivery fees kill ₹100 surplus boxes; Swiggy Serves / Zomato Food Rescue overlap.</li>
            <li><strong>Squad Cart (59.4), AI Agent (55.6), Streaks (53.2), Batching (51.5), Split It (56.2):</strong> Already built by Swiggy (2024–2026) or cloned from 2025 IIML winner; pure features/infra, not standalone businesses.</li>
          </ul>
        </div>
      </div>
    </div>
  </details>

  <details>
    <summary><span>OVERLOOKED OPPORTUNITIES #1, #2, #4, #5 (Campus Move-In Kits, GatePass, Scenes Campus, Mess-Out Drops)</span><span class="badge b-conf">LIFECYCLE AUDIT</span></summary>
    <div class="detail-body">
      <div class="detail-cols">
        <div>
          <ul>
            <li><strong>#2 Instamart Move-In Kits (76.7/100 · ACQUISITION WEDGE):</strong> Discount-free, high-margin (25–35% GM) ₹3,000+ Megapod non-grocery bundles on Day 1 of college. Ultra-low frequency (1–2×/yr) prevents standalone status — pair as the Day-1 parent onboarding funnel for <strong>Swiggy Care Wallet</strong>!</li>
            <li><strong>#1 Swiggy GatePass Drop-Hub &amp; Relay (67.5/100 · DEFER):</strong> Solves verified IITB/IITM/NITR gate-ban pain &amp; cuts rider idle time, but university admin MoUs block scale and MCP has 0 locker/runner APIs.</li>
          </ul>
        </div>
        <div>
          <ul>
            <li><strong>#4 Swiggy Scenes Campus Ticketing (68.4/100 · ADD-ON):</strong> Uses Swiggy's 4th MCP server (Scenes) for fest/club tickets, but ₹10–₹16 fee/ticket is tiny standalone — best paired as Phase-2 RSVP feed for <strong>Campus Bulk</strong>.</li>
            <li><strong>#5 Mess-Out Scheduled Dinner Drops (68.6/100 · KILL):</strong> Compresses delivery cost to ₹10/meal on bad-mess nights, but directly clones 2025 IIML Winner ("Demand Pooling") + 5+ 2026 repos.</li>
          </ul>
        </div>
      </div>
    </div>
  </details>
</section>

<!-- SECTION 5: COMPETITIVE LANDSCAPE & ORIGINALITY CHALLENGE -->
<section id="originality">
  <div class="tag">05 / Originality Challenge &amp; Competitive Landscape</div>
  <h2>30-Second Judge Dismissals vs. Evidence-Backed Rebuttals</h2>
  <div class="panel scroll-x">
    <table>
      <thead>
        <tr>
          <th>Concept</th>
          <th>Novelty Class</th>
          <th>Precedents &amp; Existing Products</th>
          <th>30-Second Judge Dismissal</th>
          <th>Evidence-Backed Rebuttal</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Swiggy Care Wallet</strong></td>
          <td><span class="badge b-build">Differentiated</span></td>
          <td>Swiggy Money MCP (Sep 2026); <code>create_address</code> receiver (Aug 2026); <code>add_gift_pack_to_cart</code> (Nov 2026). 0/21 FFT entries.</td>
          <td><em>"Students hate parental surveillance; parents already send UPI for free."</em></td>
          <td>Hard Privacy Shield hides all item details; automated weekly drip ends Week-4 crashes &amp; locks Food + Instamart inside one super-app wallet (Zomato/Blinkit split!).</td>
        </tr>
        <tr>
          <td><strong>Swiggy Campus Bulk</strong></td>
          <td><span class="badge b-val">New Segment</span></td>
          <td>Swiggy for Work; XL Fleet; Zomato Enterprise; CaterNinja. 0/21 FFT entries.</td>
          <td><em>"Isn't this just Swiggy for Work? Local halwais are 25% cheaper."</em></td>
          <td>Self-serve ₹8k–₹25k club portal with live dietary RSVP locks &amp; college-GSTIN invoices targeting ₹150–₹200 branded workshop meals (+5.7–10.9% CM), not ₹80 samosas.</td>
        </tr>
        <tr>
          <td><strong>Dineout Campus Hours</strong></td>
          <td><span class="badge b-pivot">Adjacent / Crowded</span></td>
          <td>2025 Winner IIML; 5+ 2026 repos; Eatigo; existing Dineout Steal Deals.</td>
          <td><em>"Last year's winner pitched social dine-out, Eatigo struggled, cafes already give 20% off."</em></td>
          <td>Prepaid fixed off-peak menus prevent bill shock &amp; yield +₹96/cover, but restricted to metro campuses &lt;2 km — viable only as a backup niche.</td>
        </tr>
        <tr>
          <td><strong>Instamart Bulk Buy</strong></td>
          <td><span class="badge b-kill">Broken / Redundant</span></td>
          <td>Swiggy Maxxsaver (≥₹999); DealShare &amp; CityMall (collapsed/pivoted); Group Ordering (2024).</td>
          <td><em>"Maxxsaver exists, DealShare burned $10M/mo, and multipacks barely save anything."</em></td>
          <td><strong>No credible rebuttal.</strong> Our 68-SKU live NMIMS audit confirmed 0.0% median savings.</td>
        </tr>
        <tr>
          <td><strong>Squad / AI / Streaks / Batching / Split</strong></td>
          <td><span class="badge b-kill">Already Exists</span></td>
          <td>Group Ordering (Aug 2024); Student Rewards (May 2025); Campus Streaks (4,800 campuses, Sep 2025); Swiggy MCP.</td>
          <td><em>"We already launched this, or 10 other teams pitched it."</em></td>
          <td><strong>No standalone rebuttal.</strong> Supporting UX only.</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<!-- SECTION 6: EXECUTABLE 48-HOUR VALIDATION PLAN -->
<section id="validation">
  <div class="tag">06 / Immediately Executable Campus Fieldwork (Dec 20–22)</div>
  <h2>Decisive Kill-Test Experiments (Next 3 Hours)</h2>
  <p>Zero leading questions (never ask <em>"Would you use this?"</em>). Measure actual order histories, real UPI splits, redacted club catering invoices, and live parent/manager responses.</p>

  <div class="panel">
    <div class="controls" id="val-tabs">
      <button data-tab="exp1" aria-pressed="true">Exp 1: Swiggy Care Wallet (3 hrs · ₹0)</button>
      <button data-tab="exp2" aria-pressed="false">Exp 2: Swiggy Campus Bulk (3 hrs · ₹0)</button>
      <button data-tab="exp3" aria-pressed="false">Exp 3: Dineout Backup (2.5 hrs · ₹0)</button>
    </div>

    <div class="tab-panel active" id="exp1">
      <div class="grid-2">
        <div class="card mint">
          <h4>Behavioural Experiment &amp; Non-Leading Script</h4>
          <ul style="padding-left:18px;font-size:13.8px;margin-top:8px">
            <li><strong>Sample:</strong> 15–20 outstation hostel/PG students + 10–12 parents (phone calls).</li>
            <li><strong>Real-Artifact Audit:</strong> Inspect last 10 food/q-comm orders on each student's phone — tally exact Swiggy vs. Zomato/Blinkit/Zepto split and Week 1–2 vs. Week 3–4 drop-off.</li>
            <li><strong>Fake-Door Care Pack Test:</strong> Show 10 students a ₹499 Exam Care Pack WhatsApp card; count who would forward it to a parent (with Privacy Shield ON).</li>
            <li><strong>Parent Call Prompt:</strong> <em>"How do you send monthly food money today? If ₹3,500 auto-released ₹875/Monday inside Swiggy Food+Instamart without item spying, would you switch part of the allowance, add ₹1k extra, or stick to bank UPI?"</em></li>
          </ul>
        </div>
        <div class="card peach">
          <h4>Decision Thresholds &amp; Hard Kill Criteria (7:00 PM Gate)</h4>
          <ul style="padding-left:18px;font-size:13.8px;margin-top:8px">
            <li><strong>GO Threshold:</strong> Competitor share ≥35% of last 10 orders <strong>AND</strong> ≥50% students accept privacy-shielded weekly drip/Care Pack <strong>AND</strong> ≥40% parents prefer over plain UPI.</li>
            <li><strong>HARD KILL (Pivot to Campus Bulk at 7 PM):</strong> &lt;35% student acceptance (autonomy rejection) <strong>OR</strong> &lt;35% parent interest <strong>OR</strong> Swiggy share already &gt;80% (excessive cannibalisation).</li>
            <li><strong>Evidence to Capture:</strong> Anonymized 10-order app split tally (n=15), verbatim autonomy objections, parent call outcome counts.</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="tab-panel" id="exp2">
      <div class="grid-2">
        <div class="card mint">
          <h4>Behavioural Experiment &amp; Artifact Audit</h4>
          <ul style="padding-left:18px;font-size:13.8px;margin-top:8px">
            <li><strong>Sample:</strong> 8–10 active club treasurers, general secretaries, or fest hospitality heads.</li>
            <li><strong>Real-Artifact Audit:</strong> Collect 6–10 actual past event catering bills/WhatsApp quotes (redacted). Record exact ₹/pax, headcount, GST invoice requirement, upfront payer, and reimbursement lag days.</li>
            <li><strong>Live Quote-Off:</strong> Price 3 collected past events via live Swiggy Food/Instamart bulk math (₹165/pax + GST invoice + XL Fleet) and ask treasurers if they will share the quote for their next January event.</li>
          </ul>
        </div>
        <div class="card peach">
          <h4>Decision Thresholds &amp; Hard Kill Criteria (7:00 PM Gate)</h4>
          <ul style="padding-left:18px;font-size:13.8px;margin-top:8px">
            <li><strong>GO Threshold:</strong> Median historical spend ≥₹140/pax on ≥50% of workshop/fest events <strong>AND</strong> ≥60% cite GST/vendor friction <strong>AND</strong> ≥50% already pay upfront via UPI/cash before reimbursement.</li>
            <li><strong>HARD KILL:</strong> Median spend &lt;₹120/pax across nearly all clubs <strong>OR</strong> &gt;70% locked into exclusive campus canteen <strong>OR</strong> &gt;70% require 30-day institutional credit.</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="tab-panel" id="exp3">
      <div class="grid-2">
        <div class="card mint">
          <h4>Backup Experiment (Run ONLY If Exp 1 &amp; Exp 2 Both Fail)</h4>
          <ul style="padding-left:18px;font-size:13.8px;margin-top:8px">
            <li><strong>Sample:</strong> 15 students' actual Mon–Fri class timetables + 5 walk-in restaurant managers within 1.5–2.0 km of campus gate.</li>
            <li><strong>Live Observation (3:30–4:30 PM):</strong> Physically count occupied vs. empty tables at all 5 venues; record exact auto fare &amp; lowest profitable fixed-menu price quoted after 7.5% Dineout fee.</li>
          </ul>
        </div>
        <div class="card peach">
          <h4>Decision Thresholds &amp; Kill Criteria</h4>
          <ul style="padding-left:18px;font-size:13.8px;margin-top:8px">
            <li><strong>GO:</strong> ≥3/5 venues &lt;2 km have &gt;50% empty tables at 3:30 PM AND quote ≤₹220/head fixed menu; AND ≥50% students have ≥2 matching 90-min free slots.</li>
            <li><strong>HARD KILL:</strong> &lt;2/5 venues quote ≤₹220/head, OR round-trip travel &gt;₹40/student, OR &lt;30% timetable overlap.</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- SECTION 7: FINAL 10-QUESTION VERDICT & WINNING PITCH BLUEPRINT -->
<section id="pitch">
  <div class="tag">07 / Final Investment Committee Verdict &amp; Submission Blueprint</div>
  <h2>Recommended Pitch: `Swiggy Care Wallet`</h2>
  <div class="grid-2">
    <div class="card mint">
      <small>Winning Narrative Architecture</small>
      <h3>5-Slide Deck &amp; 90-Second MCP Demo</h3>
      <ul style="padding-left:18px;font-size:14px;margin-top:8px">
        <li><strong>One-Sentence Pitch:</strong> Parent-funded, privacy-shielded weekly-drip Swiggy Money allowance &amp; 1-tap Exam Care Packs that end Week-4 allowance crashes while locking 100% Food + Instamart spend inside Swiggy at ₹0 discount burn.</li>
        <li><strong>Slide 1 (Insight):</strong> Show why we killed Bulk Buy (68 live SKUs → 0.0% median savings) + real student order-split &amp; parent fieldwork.</li>
        <li><strong>Slide 2 (Solution):</strong> Weekly Monday unlock + Hard Privacy Shield (no item spying!) + Exam Care Packs + Day-1 Move-In Kit onboarding.</li>
        <li><strong>Slide 3 (Live MCP Journey):</strong> Parent View + Student View wired to Swiggy's H2 2026 GA stack (<code>Swiggy Money</code>, <code>create_address</code> receiver, <code>instamart</code> &amp; <code>food</code> search — zero ₹1k cap conflict!).</li>
        <li><strong>Slide 4 (CFO P&amp;L):</strong> 50% cannibalisation haircut, float + PG save, 10→100→1,000 campus scaling → <strong>₹225.2 Cr Inc GMV, +₹4.98 Cr Net EBITDA</strong>.</li>
        <li><strong>Slide 5 (Rollout &amp; Guardrails):</strong> RBI min-KYC ≤₹10k/mo Swiggy Money rail, 10-campus ₹0-capex pilot, hard Day-60 kill gate.</li>
      </ul>
    </div>
    <div class="card cream">
      <small>10-Point IC Verdict Summary</small>
      <h3>Explicit Investment Decisions</h3>
      <ol style="padding-left:18px;font-size:13.8px;margin-top:8px;color:var(--muted)">
        <li><strong>Build Today:</strong> <em>Swiggy Care Wallet</em> (contingent on 7 PM kill-test; else <em>Swiggy Campus Bulk</em>).</li>
        <li><strong>Strongest Business:</strong> <em>Swiggy Care Wallet</em> (+₹4.98 Cr EBITDA @ 1k campuses, zero subsidy).</li>
        <li><strong>Most Likely to Win:</strong> <em>Care Wallet</em> (0% overlap + live Bulk Buy autopsy shows PM rigor).</li>
        <li><strong>Collapses Under Scrutiny:</strong> <em>Instamart Bulk Buy</em> (0.0% median live savings, -₹2.79 Cr EBITDA).</li>
        <li><strong>Most Underrated:</strong> <em>Care Wallet</em> (overlooked) &amp; <em>Pivoted Campus Bulk</em> (₹165/pax self-serve).</li>
        <li><strong>Strongest Counter-Argument:</strong> Student autonomy resistance + parent UPI inertia.</li>
        <li><strong>Single Reversal Evidence:</strong> &lt;35% student acceptance OR &lt;35% parent interest tonight.</li>
        <li><strong>Next 3 Hours:</strong> Run Exp 1 (15 students + 10 parents) &amp; Exp 2 (8 club invoices) in parallel.</li>
        <li><strong>Stop Immediately:</strong> All work on Bulk Buy, Month End, Hostel Pantry, Last Call, Squad/AI/Streaks.</li>
        <li><strong>Replacement if Existing Fail:</strong> <em>Swiggy Care Wallet</em> (+ Day-1 <em>Move-In Kits</em> wedge).</li>
      </ol>
    </div>
  </div>
</section>

<footer>
  <small>Verified Sources &amp; Reproducible Artifacts</small><br>
  <a href="https://www.foodforthoughtchallenge.in/" target="_blank" rel="noopener">Food for Thought 2.0 Brief ↗</a>
  <a href="https://mcp.swiggy.com/builders/blog/2026-09-30-swiggy-money/" target="_blank" rel="noopener">Swiggy Money MCP (Sep 2026) ↗</a>
  <a href="https://mcp.swiggy.com/builders/blog/2026-08-24-create-address-ga/" target="_blank" rel="noopener">create_address GA (Aug 2026) ↗</a>
  <a href="https://mcp.swiggy.com/builders/blog/2026-11-04-gift-packs-on-instamart-mcp/" target="_blank" rel="noopener">Instamart Gift Packs MCP (Nov 2026) ↗</a>
  <a href="https://www.business-standard.com/finance/personal-finance/free-deliveries-rs-200-off-rs-49-swiggy-deals-student-rewards-explained-125051600878_1.html" target="_blank" rel="noopener">Swiggy Student Rewards (May 2025) ↗</a>
  <a href="https://www.tribuneindia.com/news/business/swiggy-expands-campus-streaks-a-new-initiative-that-provides-a-fun-way-for-college-students-to-order-and-win-together-2/amp" target="_blank" rel="noopener">Campus Streaks 4,800 Campuses (Sep 2025) ↗</a>
  <a href="https://www.swiggyforwork.in/" target="_blank" rel="noopener">Swiggy for Work ↗</a>
  <p class="note">Offline-ready interactive dashboard · Paired with <code>swiggy-stress-test.md</code>, <code>swiggy-economics.csv</code>, <code>swiggy-validation-plan.md</code>, and reproducible scripts in <code>Gemini Review/scripts/</code>. Live MCP pull: 20 Dec 2026, Vile Parle West / NMIMS Mumbai (read-only; no PII or credentials stored).</p>
</footer>

</main>

<script>
const DATA = __EMBED_JSON__;

// =========================================================================
// 1. INTERACTIVE 16-IDEA RANKING & ADJUSTABLE WEIGHT SLIDERS
// =========================================================================
const CRIT_META = [
  {k:'ps', label:'Problem Severity', group:'Biz'},
  {k:'ed', label:'Evidence of Demand', group:'Biz'},
  {k:'bi', label:'Incremental Impact', group:'Biz'},
  {k:'ue', label:'Unit Economics', group:'Biz'},
  {k:'df', label:'Differentiation', group:'Biz'},
  {k:'sc', label:'Scalability & Ops', group:'Biz'},
  {k:'dm', label:'Demo Value (Proto)', group:'Proto'},
  {k:'tf', label:'Tech / MCP Fit', group:'Proto'},
  {k:'ux', label:'User Experience', group:'Proto'},
  {k:'vl', label:'48h Validatability', group:'Proto'},
];

let activeWeights = {...DATA.weights.competition};
let activeFilter = 'all';

function badgeClass(verdict){
  if(verdict.includes('BUILD')) return 'b-build';
  if(verdict.includes('VALIDATE')) return 'b-val';
  if(verdict.includes('PIVOT')) return 'b-pivot';
  if(verdict.includes('DEFER')) return 'b-defer';
  return 'b-kill';
}

function calcIdeaScore(idea, w){
  const totW = Object.values(w).reduce((a,b)=>a+b,0) || 1;
  let sum = 0, biz = 0, proto = 0;
  for(const c of CRIT_META){
    const pts = idea.scores_10[c.k] * (w[c.k]/10);
    sum += pts;
    if(c.group==='Biz') biz += pts; else proto += pts;
  }
  return {
    total: +(sum * (100/totW)).toFixed(1),
    biz: +biz.toFixed(1),
    proto: +proto.toFixed(1),
    totW
  };
}

function renderSliders(){
  const wrap = document.getElementById('weight-sliders');
  wrap.innerHTML = CRIT_META.map(c=>`
    <div class="slider-item">
      <label for="w-${c.k}"><span>${c.label}</span><span id="wv-${c.k}">${activeWeights[c.k]}</span></label>
      <input type="range" id="w-${c.k}" min="0" max="30" step="1" value="${activeWeights[c.k]}">
    </div>
  `).join('');
  CRIT_META.forEach(c=>{
    document.getElementById('w-'+c.k).addEventListener('input', e=>{
      activeWeights[c.k] = +e.target.value;
      document.getElementById('wv-'+c.k).textContent = activeWeights[c.k];
      document.querySelectorAll('#rubric-presets button').forEach(b=>b.setAttribute('aria-pressed','false'));
      renderRanking();
    });
  });
}

function renderRanking(){
  const totW = Object.values(activeWeights).reduce((a,b)=>a+b,0);
  const bizW = ['ps','ed','bi','ue','df','sc'].reduce((s,k)=>s+activeWeights[k],0);
  const protoW = totW - bizW;
  document.getElementById('weight-sum-label').textContent = `Total Weight: ${totW} pts (${bizW} Biz / ${protoW} Proto)`;

  const filtered = DATA.ideas.filter(it=>{
    if(activeFilter==='top') return ['care_wallet','society_orders','move_in_kits','campus_hours'].includes(it.id);
    if(activeFilter==='existing') return it.origin.startsWith('Existing');
    if(activeFilter==='overlooked') return it.origin.startsWith('Overlooked');
    if(activeFilter==='killed') return it.verdict.includes('KILL');
    return true;
  });

  const scored = filtered.map(it=>({it, sc: calcIdeaScore(it, activeWeights)}))
    .sort((a,b)=>b.sc.total - a.sc.total);

  document.getElementById('ranking-chart').innerHTML = scored.map(({it, sc}, idx)=>{
    const color = it.verdict.includes('KILL') ? '#c93b2b' : (idx===0 ? '#e84e0c' : (idx===1 ? '#185a3a' : '#54816b'));
    const flaw = it.fatal_flaw ? `<div class="fatal-note">⚠ ${it.fatal_flaw}</div>` : '';
    return `
      <div class="bar-row">
        <div>
          <strong>#${idx+1} ${it.name}</strong>
          <div class="bar-meta">${it.origin} · ${it.classification} · Conf: ${it.confidence} (±${it.uncertainty})</div>
          ${flaw}
        </div>
        <div>
          <div class="bar-track"><div class="bar-fill" style="width:${Math.min(100,sc.total)}%;background:${color}"></div></div>
          <div class="bar-meta">${it.note}</div>
        </div>
        <div style="text-align:right">
          <strong style="font-size:17px">${sc.total.toFixed(1)}</strong><span style="color:#6a726a"> /100</span>
          <div class="bar-meta">Biz ${sc.biz} · Proto ${sc.proto}</div>
        </div>
        <div style="text-align:right"><span class="badge ${badgeClass(it.verdict)}">${it.verdict.split(' ')[0]}</span></div>
      </div>`;
  }).join('');
}

document.querySelectorAll('#rubric-presets button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    const preset = btn.dataset.preset;
    activeWeights = {...DATA.weights[preset]};
    document.querySelectorAll('#rubric-presets button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    renderSliders();
    renderRanking();
  });
});

document.querySelectorAll('#pool-filters button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    activeFilter = btn.dataset.filter;
    document.querySelectorAll('#pool-filters button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    renderRanking();
  });
});

document.getElementById('reset-weights').addEventListener('click', ()=>{
  activeWeights = {...DATA.weights.competition};
  document.querySelectorAll('#rubric-presets button').forEach(b=>b.setAttribute('aria-pressed', String(b.dataset.preset==='competition')));
  renderSliders();
  renderRanking();
});

// =========================================================================
// 2. LIVE 68-SKU INSTAMART TABLE & 5-BASELINE LANDED COST CALCULATOR
// =========================================================================
function renderCategorySummary(){
  const cats = DATA.imSummary.byCategory;
  document.getElementById('cat-summary-body').innerHTML = Object.entries(cats).map(([name,s])=>`
    <tr>
      <td><strong>${name}</strong></td>
      <td class="num">${s.n}</td>
      <td class="num">${s.median_savings_pct.toFixed(2)}%</td>
      <td class="num">${s.weighted_avg_savings_pct.toFixed(2)}%</td>
      <td class="num">${s.count_ge_5pct}/${s.n}</td>
      <td class="num" style="color:${s.count_more_expensive_large?'#b42318':'inherit'};font-weight:${s.count_more_expensive_large?700:400}">${s.count_more_expensive_large}</td>
    </tr>
  `).join('') + `
    <tr style="background:#f5f6ee;font-weight:700">
      <td>All Sealed Distributable</td>
      <td class="num">${DATA.imSummary.sealed.n}</td>
      <td class="num">${DATA.imSummary.sealed.median_savings_pct.toFixed(2)}%</td>
      <td class="num">${DATA.imSummary.sealed.weighted_avg_savings_pct.toFixed(2)}%</td>
      <td class="num">${DATA.imSummary.sealed.count_ge_5pct}/${DATA.imSummary.sealed.n}</td>
      <td class="num" style="color:#b42318">${DATA.imSummary.sealed.count_more_expensive_large}</td>
    </tr>`;
}

let activeSkuCat = 'ALL';
function renderSkuTable(){
  const sealedOnly = document.getElementById('sku-sealed-only').checked;
  const rows = DATA.skus.filter(r=>(activeSkuCat==='ALL' || r.cat===activeSkuCat) && (!sealedOnly || r.dist));
  document.getElementById('sku-table-body').innerHTML = rows.map(r=>{
    const cls = r.sav < -0.5 ? 'neg' : (r.sav > 0.5 ? 'pos' : 'zero');
    return `<tr class="${cls}">
      <td>${r.cat}</td>
      <td>${r.name}${r.dist?'':' <span class="badge b-defer">Unsplittable</span>'}</td>
      <td>${r.sp}</td><td class="num">₹${r.spx.toFixed(0)}</td>
      <td>${r.lp}</td><td class="num">₹${r.lpx.toFixed(0)}</td>
      <td class="num sav">${r.sav>0?'+':''}${r.sav.toFixed(1)}%</td>
      <td class="num sav">${r.rs>=0?'₹'+r.rs.toFixed(0):'-₹'+Math.abs(r.rs).toFixed(0)}</td>
    </tr>`;
  }).join('');
}

document.querySelectorAll('#sku-cat-filters button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    activeSkuCat = btn.dataset.cat;
    document.querySelectorAll('#sku-cat-filters button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    renderSkuTable();
  });
});
document.getElementById('sku-sealed-only').addEventListener('change', renderSkuTable);

function recalcLandedCost(){
  const B = +document.getElementById('lc-basket').value || 901;
  const savPct = (+document.getElementById('lc-savpct').value || 0) / 100;
  const hand = +document.getElementById('lc-hand').value || 0;
  const deliv = +document.getElementById('lc-deliv').value || 0;
  const maxx = +document.getElementById('lc-maxx').value || 0;
  const coord = +document.getElementById('lc-coord').value || 0;

  const soloNoOne = B + 4*(hand + deliv);
  const soloOne = B + 4*hand;
  const manualShared = B + hand;
  const maxxShared = B + hand - maxx;
  const packSav = B * savPct;
  const bulkBuy = B - packSav + hand;
  const incPerStudent = (manualShared - bulkBuy) / 4;
  const netAfterCoord = incPerStudent - coord;
  const worthIt = netAfterCoord > 0;

  document.getElementById('landed-cost-out').innerHTML = `
    <table>
      <thead><tr><th>Baseline (4 Students)</th><th class="num">Total</th><th class="num">/ Student</th><th class="num">vs. Shared Cart</th></tr></thead>
      <tbody>
        <tr><td>1a. 4 Solo Orders (No Swiggy One)</td><td class="num">₹${soloNoOne.toFixed(0)}</td><td class="num">₹${(soloNoOne/4).toFixed(2)}</td><td class="num">+₹${((soloNoOne-manualShared)/4).toFixed(2)}</td></tr>
        <tr><td>1b. 4 Solo Orders (₹1 Swiggy One)</td><td class="num">₹${soloOne.toFixed(0)}</td><td class="num">₹${(soloOne/4).toFixed(2)}</td><td class="num">+₹${((soloOne-manualShared)/4).toFixed(2)}</td></tr>
        <tr style="background:#faf9f2;font-weight:700"><td>2. Manual Shared Cart (Singles)</td><td class="num">₹${manualShared.toFixed(0)}</td><td class="num">₹${(manualShared/4).toFixed(2)}</td><td class="num">Baseline</td></tr>
        <tr><td>3. Shared Cart + Existing Maxxsaver</td><td class="num">₹${maxxShared.toFixed(0)}</td><td class="num">₹${(maxxShared/4).toFixed(2)}</td><td class="num" style="color:#156546;font-weight:700">-₹${(maxx/4).toFixed(2)}</td></tr>
        <tr style="background:${worthIt?'#e4f2e9':'#fde8e8'}"><td><strong>4. Proposed Multipack Bulk Buy</strong></td><td class="num"><strong>₹${bulkBuy.toFixed(0)}</strong></td><td class="num"><strong>₹${(bulkBuy/4).toFixed(2)}</strong></td><td class="num"><strong>-₹${incPerStudent.toFixed(2)}</strong></td></tr>
      </tbody>
    </table>
    <div style="margin-top:10px;padding:10px 12px;border-radius:10px;font-size:13px;font-weight:700;background:${worthIt?'#e4f2e9':'#fde8e8'};color:${worthIt?'#145234':'#991b1b'}">
      ${worthIt
        ? `PASSES COORDINATION BAR: Net gain +₹${netAfterCoord.toFixed(2)}/student after ₹${coord} hassle (requires ${(savPct*100).toFixed(1)}% pack arbitrage).`
        : `FAILS COORDINATION BAR: Multipack saves only ₹${incPerStudent.toFixed(2)}/student vs. manual shared cart — net loss of -₹${Math.abs(netAfterCoord).toFixed(2)}/student after ₹${coord} coordination hassle!`}
    </div>`;
}
['lc-basket','lc-savpct','lc-hand','lc-deliv','lc-maxx','lc-coord'].forEach(id=>{
  document.getElementById(id).addEventListener('input', recalcLandedCost);
});

// =========================================================================
// 3. INTERACTIVE UNIT ECONOMICS ENGINE (MIRRORS build_models_and_scores.py)
// =========================================================================
function calcModel(key, p){
  if(key==='campus_bulk'){
    const addr = p.campuses * p.clubs_per_campus;
    const elig = addr * p.eligible_pct;
    const adopt = elig * p.adoption_pct;
    const active = adopt * p.activation_pct * p.retention_6m_pct;
    const orders = active * p.events_per_club_yr;
    const aov = p.avg_pax * p.price_per_pax;
    const grossGmv = orders * aov;
    const cannibGmv = grossGmv * p.cannibalisation_pct;
    const incGmv = grossGmv - cannibGmv;
    const revOrd = aov * p.take_rate_pct + p.xl_delivery_fee_charged;
    const varOrd = p.xl_fleet_cost + aov * p.pg_cost_pct + p.ops_support_per_order + aov * p.sla_refund_pct;
    const incenOrd = aov * p.incentive_pct;
    const cmOrd = revOrd - varOrd - incenOrd;
    const totalCm = (aov ? (incGmv/aov)*cmOrd : 0) - cannibGmv*0.033;
    const fixed = p.fixed_tech_ops_annual + p.campuses * p.fixed_campus_acct_mgmt;
    const ebitda = totalCm - fixed;
    const beOrders = cmOrd>0 ? fixed/cmOrd : Infinity;
    const beAdopt = (cmOrd>0 && elig>0) ? beOrders/(elig*p.activation_pct*p.retention_6m_pct*p.events_per_club_yr)*100 : null;
    return {active, orders, aov, incGmvCr:incGmv/1e7, cmOrd, cmPct:incGmv?(totalCm/incGmv*100):0, incCmCr:totalCm/1e7, fixedCr:fixed/1e7, ebitdaCr:ebitda/1e7, beAdopt};
  }
  if(key==='care_wallet'){
    const addr = p.campuses * p.students_per_campus;
    const elig = addr * p.outstation_eligible_pct;
    const adopt = elig * p.adoption_pct;
    const active = adopt * p.activation_pct * p.retention_6m_pct;
    const orders = active * p.wallet_orders_per_month * 12;
    const aov = p.blended_aov;
    const grossGmv = orders * aov;
    const incShare = 1 - p.cannibalisation_pct;
    const incGmv = grossGmv * incShare;
    const incOrders = orders * incShare;
    const revOrd = aov * p.blended_take_rate_pct;
    const varOrd = aov * p.blended_var_cost_pct;
    const incenOrd = aov * p.incentive_pct;
    const cmOrd = revOrd - varOrd - incenOrd;
    const floatInc = active * (p.monthly_load_inr * 0.45) * p.float_yield_pct;
    const pgSave = (grossGmv * p.cannibalisation_pct) * p.wallet_pg_saving_pct;
    const incenDrag = (orders * p.cannibalisation_pct) * incenOrd;
    const totalCm = incOrders * cmOrd + floatInc + pgSave - incenDrag;
    const fixed = p.fixed_tech_ppi_compliance_annual + p.campuses * p.fixed_campus_acq_annual;
    const ebitda = totalCm - fixed;
    const cmPerActive = active ? totalCm/active : 0;
    const beAdopt = (cmPerActive>0 && elig>0) ? (fixed/cmPerActive)/(elig*p.activation_pct*p.retention_6m_pct)*100 : null;
    return {active, orders, aov, incGmvCr:incGmv/1e7, cmOrd, cmPct:incGmv?(totalCm/incGmv*100):0, incCmCr:totalCm/1e7, fixedCr:fixed/1e7, ebitdaCr:ebitda/1e7, beAdopt};
  }
  if(key==='dineout_hours'){
    const addr = p.campuses * p.students_per_campus;
    const elig = addr * p.urban_walkable_eligible_pct;
    const adopt = elig * p.adoption_pct;
    const active = adopt * p.activation_pct * p.retention_6m_pct;
    const orders = (active * p.visits_per_student_mo * 12) / p.avg_group_size;
    const aov = p.price_per_head * p.avg_group_size;
    const grossGmv = orders * aov;
    const incShare = 1 - p.cannibalisation_pct;
    const incGmv = grossGmv * incShare;
    const incOrders = orders * incShare;
    const revOrd = aov * p.dineout_take_rate_pct;
    const varOrd = aov * p.pg_cost_pct + p.support_per_booking;
    const incenOrd = aov * p.incentive_pct;
    const cmOrd = revOrd - varOrd - incenOrd;
    const totalCm = incOrders * cmOrd - (grossGmv * p.cannibalisation_pct) * 0.035;
    const fixed = p.fixed_tech_annual + p.campuses * p.fixed_merchant_bd_per_campus;
    const ebitda = totalCm - fixed;
    const beOrders = cmOrd>0 ? fixed/cmOrd : Infinity;
    const denom = (elig*p.activation_pct*p.retention_6m_pct*p.visits_per_student_mo*12*incShare)/p.avg_group_size;
    const beAdopt = (cmOrd>0 && denom>0) ? (beOrders/denom)*100 : null;
    return {active, orders, aov, incGmvCr:incGmv/1e7, cmOrd, cmPct:incGmv?(totalCm/incGmv*100):0, incCmCr:totalCm/1e7, fixedCr:fixed/1e7, ebitdaCr:ebitda/1e7, beAdopt};
  }
  // instamart_bulk_killed
  const addr = p.campuses * p.students_per_campus;
  const elig = addr * p.hostel_eligible_pct;
  const adopt = elig * p.adoption_pct;
  const active = adopt * p.activation_pct * p.retention_6m_pct;
  const orders = (active / p.group_size) * p.orders_per_mo * 12;
  const aov = p.group_aov;
  const grossGmv = orders * aov;
  const incShare = 1 - p.cannibalisation_pct;
  const incGmv = grossGmv * incShare;
  const revOrd = aov * p.fmcg_gross_margin_pct + p.handling_fee;
  const varOrd = p.fulfilment_delivery_cost + aov * p.pg_shrinkage_pct;
  const incenOrd = aov * p.incentive_pct;
  const cmOrd = revOrd - varOrd - incenOrd;
  const totalCm = (orders * incShare) * cmOrd - (orders * p.cannibalisation_pct) * p.net_cannib_fee_margin_loss;
  const fixed = p.fixed_tech_annual + p.campuses * p.fixed_campus_promo;
  const ebitda = totalCm - fixed;
  return {active, orders, aov, incGmvCr:incGmv/1e7, cmOrd, cmPct:incGmv?(totalCm/incGmv*100):0, incCmCr:totalCm/1e7, fixedCr:fixed/1e7, ebitdaCr:ebitda/1e7, beAdopt:null};
}

const PARAM_LABELS = {
  care_wallet: [
    ['students_per_campus','Students / Campus',100], ['outstation_eligible_pct','Outstation Eligible (0-1)',0.05],
    ['adoption_pct','Adoption Rate (0-1)',0.01], ['retention_6m_pct','6-Mo Retention (0-1)',0.05],
    ['wallet_orders_per_month','Orders / Student / Mo',1], ['blended_aov','Blended AOV (₹)',20],
    ['cannibalisation_pct','Cannibalisation (0-1)',0.05], ['blended_take_rate_pct','Blended Take Rate (0-1)',0.005],
    ['blended_var_cost_pct','Variable Cost % (0-1)',0.005], ['incentive_pct','Swiggy Incentive % (0-1)',0.005],
  ],
  campus_bulk: [
    ['clubs_per_campus','Active Clubs / Campus',5], ['adoption_pct','Club Adoption (0-1)',0.05],
    ['retention_6m_pct','6-Mo Retention (0-1)',0.05], ['events_per_club_yr','Events / Club / Yr',1],
    ['avg_pax','Avg Pax / Event',5], ['price_per_pax','Price / Pax (₹)',10],
    ['take_rate_pct','B2B Take Rate (0-1)',0.01], ['xl_fleet_cost','XL Fleet Cost (₹)',25],
    ['cannibalisation_pct','Cannibalisation (0-1)',0.02], ['fixed_campus_acct_mgmt','Campus Onboarding (₹/yr)',1000],
  ],
  dineout_hours: [
    ['students_per_campus','Students / Campus',100], ['urban_walkable_eligible_pct','Urban Walkable Eligible',0.05],
    ['adoption_pct','Adoption Rate (0-1)',0.01], ['retention_6m_pct','6-Mo Retention (0-1)',0.05],
    ['visits_per_student_mo','Visits / Student / Mo',0.1], ['price_per_head','Fixed Menu Price (₹)',10],
    ['cannibalisation_pct','Cannibalisation (0-1)',0.05], ['dineout_take_rate_pct','Dineout Take Rate (0-1)',0.005],
    ['incentive_pct','Swiggy Cashback % (0-1)',0.005], ['fixed_merchant_bd_per_campus','Merchant BD / Campus (₹)',5000],
  ],
  instamart_bulk_killed: [
    ['students_per_campus','Students / Campus',100], ['adoption_pct','Adoption Rate (0-1)',0.01],
    ['retention_6m_pct','6-Mo Retention (0-1)',0.05], ['orders_per_mo','Group Orders / Mo',0.25],
    ['group_aov','Group Basket AOV (₹)',25], ['cannibalisation_pct','Cannibalisation (0-1)',0.05],
    ['fmcg_gross_margin_pct','FMCG Gross Margin (0-1)',0.005], ['fulfilment_delivery_cost','Pick/Pack + Rider Cost (₹)',5],
    ['net_cannib_fee_margin_loss','Fee/Margin Loss on Cannib (₹)',5], ['incentive_pct','Swiggy Incentive % (0-1)',0.005],
  ],
};

let activeModel = 'care_wallet';
let activeScen = 'base';
let activeScale = 100;
let liveParams = {...DATA.models.care_wallet.assumptions.base};

function loadEconPreset(){
  liveParams = {...DATA.models[activeModel].assumptions[activeScen], campuses: activeScale};
  renderEconInputs();
  renderEconOutputs();
}

function renderEconInputs(){
  const m = DATA.models[activeModel];
  document.getElementById('econ-title').textContent = m.name;
  document.getElementById('econ-vertical').textContent = m.vertical;
  const defs = PARAM_LABELS[activeModel];
  document.getElementById('econ-inputs').innerHTML = defs.map(([k,lbl,step])=>`
    <div class="inp-box">
      <label for="ep-${k}">${lbl}</label>
      <input type="number" id="ep-${k}" value="${liveParams[k]}" step="${step}">
    </div>
  `).join('');
  defs.forEach(([k])=>{
    document.getElementById('ep-'+k).addEventListener('input', e=>{
      liveParams[k] = +e.target.value;
      renderEconOutputs();
    });
  });
}

function renderEconOutputs(){
  const o = calcModel(activeModel, liveParams);
  const cmCls = o.incCmCr >= 0 ? 'pos' : 'neg';
  const ebCls = o.ebitdaCr >= 0 ? 'pos' : 'neg';
  document.getElementById('econ-outputs').innerHTML = `
    <div class="out-box"><small>Active Retained Units</small><strong>${Math.round(o.active).toLocaleString('en-IN')}</strong></div>
    <div class="out-box"><small>Annual Orders · AOV</small><strong>${Math.round(o.orders).toLocaleString('en-IN')} · ₹${Math.round(o.aov).toLocaleString('en-IN')}</strong></div>
    <div class="out-box"><small>Incremental GMV / Yr</small><strong>₹${o.incGmvCr.toFixed(2)} Cr</strong></div>
    <div class="out-box"><small>CM / Incremental Order</small><strong>${o.cmOrd>=0?'+':''}₹${o.cmOrd.toFixed(1)}</strong></div>
    <div class="out-box ${cmCls}"><small>Incremental Contribution</small><strong>${o.incCmCr>=0?'+':''}₹${o.incCmCr.toFixed(2)} Cr (${o.cmPct.toFixed(1)}%)</strong></div>
    <div class="out-box ${ebCls}"><small>Net EBITDA (after ₹${o.fixedCr.toFixed(2)} Cr Fixed)</small><strong>${o.ebitdaCr>=0?'+':''}₹${o.ebitdaCr.toFixed(2)} Cr</strong></div>
    <div class="out-box" style="grid-column:1/-1"><small>Break-Even Adoption (to cover Fixed Tech + Ops)</small><strong>${o.beAdopt ? o.beAdopt.toFixed(1)+'%' : 'Negative CM — Never Breaks Even'}</strong></div>
  `;

  // Dynamic ±25% Sensitivity Tornado
  const defs = PARAM_LABELS[activeModel].filter(([k])=>!k.startsWith('fixed_'));
  const swings = defs.map(([k,lbl])=>{
    const v = liveParams[k];
    if(!v) return {lbl, swing:0};
    const pLo = {...liveParams, [k]: v*0.75};
    const pHi = {...liveParams, [k]: (k.includes('pct') && v<1) ? Math.min(0.99, v*1.25) : v*1.25};
    const s = Math.abs(calcModel(activeModel, pHi).incCmCr - calcModel(activeModel, pLo).incCmCr);
    return {lbl, swing:s};
  }).sort((a,b)=>b.swing-a.swing).slice(0,5);
  const maxS = Math.max(...swings.map(x=>x.swing), 0.01);
  document.getElementById('econ-tornado').innerHTML = swings.map(x=>`
    <div class="tornado-row">
      <span>${x.lbl}</span>
      <div style="background:#eceee7;border-radius:6px;overflow:hidden"><div class="tornado-bar" style="width:${(x.swing/maxS)*100}%"></div></div>
      <strong style="text-align:right">±₹${x.swing.toFixed(2)} Cr</strong>
    </div>
  `).join('');

  // 10 / 100 / 1000 campus scaling curve
  const scales = [10,100,1000].map(c=>{
    const r = calcModel(activeModel, {...liveParams, campuses:c});
    return {c, gmv:r.incGmvCr, eb:r.ebitdaCr};
  });
  document.getElementById('econ-scaling').innerHTML = `
    <table><thead><tr><th>Scale</th><th class="num">Inc GMV</th><th class="num">Net EBITDA</th></tr></thead>
    <tbody>${scales.map(s=>`
      <tr><td><strong>${s.c.toLocaleString('en-IN')} Campuses</strong></td><td class="num">₹${s.gmv.toFixed(2)} Cr</td>
      <td class="num" style="font-weight:700;color:${s.eb>=0?'#145234':'#b42318'}">${s.eb>=0?'+':''}₹${s.eb.toFixed(2)} Cr</td></tr>
    `).join('')}</tbody></table>`;
}

document.querySelectorAll('#econ-model-btns button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    activeModel = btn.dataset.model;
    document.querySelectorAll('#econ-model-btns button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    loadEconPreset();
  });
});
document.querySelectorAll('#econ-scen-btns button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    activeScen = btn.dataset.scen;
    document.querySelectorAll('#econ-scen-btns button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    loadEconPreset();
  });
});
document.querySelectorAll('#econ-scale-btns button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    activeScale = +btn.dataset.scale;
    document.querySelectorAll('#econ-scale-btns button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    loadEconPreset();
  });
});

// =========================================================================
// 4. VALIDATION EXPERIMENT TABS & PRINT SUPPORT
// =========================================================================
document.querySelectorAll('#val-tabs button').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    const id = btn.dataset.tab;
    document.querySelectorAll('#val-tabs button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)));
    document.querySelectorAll('.tab-panel').forEach(p=>p.classList.toggle('active', p.id===id));
  });
});

let closedDetails = [];
window.onbeforeprint = ()=>{
  closedDetails = [...document.querySelectorAll('details:not([open])')];
  closedDetails.forEach(d=>d.open=true);
};
window.onafterprint = ()=>{
  closedDetails.forEach(d=>d.open=false);
};

// INIT ALL MODULES
renderSliders();
renderRanking();
renderCategorySummary();
renderSkuTable();
recalcLandedCost();
loadEconPreset();
</script>
</body>
</html>
'''

html_out = HTML_TEMPLATE.replace("__EMBED_JSON__", json.dumps(EMBED_DATA, separators=(",", ":")))
out_path = OUT_DIR / "swiggy-stress-test.html"
out_path.write_text(html_out)
print(f"Generated {out_path} ({len(html_out):,} bytes)")
