# Investment committee stress test: Swiggy Food for Thought 2.0

Prepared 20 December 2026, two days before the 22 December deadline. This is an independent review of `swiggy-campus.html` and `food-for-thought-research.md`. The original files were not modified.

**Evidence labels used throughout**
- **VERIFIED**: from a primary source, or from our own read-only Swiggy MCP calls.
- **PROXY**: a public number used in place of one Swiggy does not publish.
- **ASSUMPTION**: a hypothesis to test in the field.
- **UNKNOWN**: not found.

No campus research has been carried out yet. The adversarial panel offers analytical perspectives, not interviews. No order, booking, cart change or payment was made.

---

## 0. Verdict on one page

**Stop building Instamart Bulk Buy.** Its central claim is that multipacks save students money. That claim fails against live Instamart prices.
- We pulled 170 pack ladders where the same SKU comes in a small and a large pack.
- The median per-unit saving is **0%**, and 105 of the 170 are priced at exactly N times the single.
- The spend-weighted saving is **2.2%**.
- The page's ₹888 basket claims ₹144 of savings. Re-priced with observed pack discounts, it saves about **₹37**, roughly ₹9 per student, before anyone waits or splits a pack.

**Do not switch to Dineout Campus Hours.** The research doc favoured it, but four things count against it:
- Dineout already sells single dishes at accessible prices to younger diners through Steal Deals (Q2 FY27 shareholder letter).
- The 2025 winner already pitched social dine-out.
- In our NMIMS pull, 9 of 10 cafés were 3.5 km or more from campus.
- Most damaging: a ₹199 offer at a ₹400 venue earns Swiggy about **₹3 per booking** once 35% of bookings are diners who would have paid full price anyway. Swiggy's take goes negative above about 37% cannibalisation.

**Build, conditionally: Society Orders on idle kitchens.**
- **What it is:** a student committee sets head count, per-head budget and diet split. Swiggy assembles a multi-restaurant plan priced on restaurants' quiet 3-6 pm kitchens, routes it to the faculty coordinator for approval, delivers it in one drop and bills the society with a GST invoice.
- **Why the combination:** it keeps Campus Hours' only good insight (idle kitchens) and drops its fatal flaw, because students no longer have to travel. It also gives Society Orders the price mechanism it lacked.
- **Economics:** in the base case it makes **₹385 contribution per 50-head order** with no Swiggy subsidy, using the 7.7% Food CM proxy.
- **Weaknesses:** a single campus is a small market. The base case turns negative once a ₹20,000-a-year campus operating cost is charged, so the pitch must show self-serve onboarding.
- **Conditions:** it goes ahead only if receipts and quotes collected tonight pass the thresholds in §10.

**Backup: Last Call.** End-of-day bakery and café surplus sold on Dineout's Steal Deals rails.
- On our assumptions it is the best-modelled business: ₹31,000 per campus a year after operating costs, with merchants funding the discount.
- Both of its main drivers are unmeasured.
- It is only weakly student-specific, and judges will say "Too Good To Go".

---

## 1. Context reconstructed and verified

### Competition requirements (VERIFIED, official site read 20 Dec 2026)

| Item | Official wording or fact | Matches team docs? |
|---|---|---|
| Question | "What should Swiggy build next for India's college students?" | Yes |
| Business case | 70%, "a presentation of up to 5 slides" as PDF: Campus Insight, Proposed Solution, User Journey & Experience, Business Impact, Execution Plan (cost, dependencies, risks, success metrics) | Yes |
| Prototype | 30%: "a short video walkthrough of a functional or simulated prototype (preferably a webapp)". Judged on core journey, feasibility and how it "leverages the available Swiggy MCP capabilities". Production-ready not required | Yes |
| Research | At least one campus-level validation: survey, interviews, observation, small experiment or concept test | Yes |
| Team | 2-4 students from the same college. Every member must register for Swiggy Student Rewards | Student Rewards requirement was missing from the team docs |
| Dates | Submission 22 Dec 2026 (no time given), Round 1 result 31 Dec, finale 15 Jan 2027, all "subject to confirmation" | Yes. One secondary aggregator says 15 Dec; the official page says 22 Dec |
| Prizes | ₹1.5 lakh plus a PPI for the winner; ₹50,000 for the runner-up; ₹2,000 DineCash for each top-50 team | Not in team docs |
| Sharing | No public sharing without Swiggy's approval | Yes |
| Not stated | Video length, submission time of day, sub-weights within 70/30 | The ten sub-weights used here are provisional |

**Implication:** Swiggy states its scope as "food ordering, discovery and delivery; dining out; delivery and fulfilment; affordability, rewards and loyalty; campus occasions and group experiences; AI-led solutions". Instamart grocery is not named. It is still part of Swiggy's ecosystem and is not excluded, but Bulk Buy sits at the edge of the brief.

### Swiggy business facts used (VERIFIED, Q2 FY27 shareholder letter, quarter ending Sep 2026)

| Metric | Value |
|---|---|
| Food delivery contribution margin | 7.7% of GOV |
| Food delivery adjusted EBITDA | ₹341 Cr (3.4% of GOV) |
| Instamart contribution margin | -1.0% of GOV |
| Instamart AOV | ₹708 |
| Instamart orders per dark store per day | 1,192 |
| Instamart dark stores | 1,240 |
| Out-of-home GOV (Dineout + Scenes) | ₹1,508 Cr |
| Out-of-home adjusted EBITDA | ₹8 Cr |
| Monthly active Dineout restaurants | 66,000 |
| Toing | 2 of 3 users are new to Swiggy or long dormant; combined frequency about 25% higher |
| Dineout launches in 2026 | Steal Deals ("buy a single dish at an accessible price… cafés, bakeries and dessert shops… younger, impulse-led diners"), Digital Menu, Cine Dining |

**PROXY:** out-of-home revenue of about ₹131 Cr in the quarter (press) gives roughly **8.7% revenue per rupee of GOV**. We use that as a stand-in for Dineout's take. **UNKNOWN:** the Food delivery AOV and take rate are not in the extracted text, so they are not used.

### MCP capabilities and limits (VERIFIED from `builder.md` and the docs)
- **Instamart:** `search_products` returns variants with MRP, offer price and the maximum quantity allowed per order.
- **Food:** `search_menu` and `get_restaurant_menu` are read-only.
- **Dineout:** search, details and slots are read-only.
- **Food cart limits:** the cart is capped at **₹1,000** for builder clients, one restaurant per cart, no scheduled delivery in v1.
- **Production:** all calls hit production, so orders are real.
- **Implications for the demo:**
  - A 65-meal order cannot be placed through builder MCP. It must be simulated, which the rules allow.
  - Instamart's ₹99 minimum and fees cannot be read without changing a cart, so we did not read them.

### Where the two team documents disagree

The research doc recommends **off-peak restaurant tables**; the HTML page recommends **Instamart Bulk Buy**. Which is better supported?

- **Neither recommendation rests on evidence.** Both are labelled as judgements.
- **The research doc's own risk list is accurate**, and our checks confirm it:
  - Class timing clashes with off-peak hours.
  - Travel cost cancels the saving (9 of 10 cafés 3.5 km or more away).
  - Judges have already seen social dine-out.
- **The HTML's preference depends on a price assumption** (about 16% multipack savings) that our pull contradicts.
- **On balance, the research doc's analysis is better supported**, because it named its own failure modes correctly. **Its conclusion still does not survive:** Steal Deals and the cannibalisation arithmetic undercut it.
- **The HTML is right about one thing:** it moved away from a crowded field. It went in the wrong direction.

---

## 2. Classification of every idea

| Idea | What it really is | Verdict |
|---|---|---|
| Instamart Bulk Buy | Feature (price-comparison inside a shared cart) | **Kill** |
| Dineout Campus Hours | Product, but a discount on existing supply | **Pivot** into Society Orders |
| Events Society Orders | Standalone product (B2B2C) | **Pivot**: add idle-kitchen pricing, approvals and billing |
| Month End Stretch | Feature, already a Swiggy business (Toing, 99 Store) | **Kill** (keep the allowance-cycle insight for timing) |
| Hostel Pantry | Feature | **Kill** |
| Squad Cart | Feature, exists for Food | **Kill** |
| AI Ordering Agent | Interface or enabling infrastructure, exists | **Kill** as a pitch; use as the interface |
| Campus Batching | Operations infrastructure | **Defer**: strong business, poor pitch |
| Rewards, Streaks, Table Credits | Distribution and subsidy mechanism, exists | **Kill** |
| Split It | Feature, solved by UPI and Splitwise | **Kill** |
| Last Call | Standalone product on existing rails | **Validate** (backup) |

**Combinations tested**

| Combination | Assessment |
|---|---|
| Society Orders + Campus Hours' idle-kitchen pricing | Materially stronger. Each fixes the other's fatal flaw: price for Society Orders, travel and cannibalisation for Campus Hours. **Recommended.** |
| Bulk Buy + Squad Cart + Split It | Rejected. It adds coordination and payment features around a saving that does not exist. Sophistication without substance. |
| Last Call + Campus Hours | Rejected. Last Call works as pickup; adding table bookings brings the travel problem back. |
| Society Orders + Bill-to-College hospitality | Kept as the **scale-up path**, not the pitch. It is off-brief, because the end user is not a student. |

---

## 3-5. Teardowns, panel and idea-specific stress tests

The full first-principles teardown is in **Appendix A**, generated from the same data as the dashboard. For each idea it covers:
- problem reality, value, right to win and business viability
- a five-reason pre-mortem with warning signals
- all ten panel perspectives
- originality

The sections below are the idea-specific stress tests the brief asked for.

### 5.1 Instamart Bulk Buy: the deep test

**Method**
- **Data:** read-only `instamart/search_products` for 36 hostel staples at the team's saved NMIMS (Vile Parle West) address, 10:17-10:21 UTC on 20 Dec 2026.
- **Coverage:** 29 queries returned data. Seven were rate limited (bisleri water, britannia cake, coca cola, hide and seek, instant poha, mtr ready to eat, pringles).
- **Sample:** 752 in-stock variants across 405 products.
- **Two analyses:**
  - **Identical-SKU ladders** (`scripts/analyse_packs.py`): smallest versus largest pack of the same product, which is the HTML's "sealed multipack" mechanism.
  - **Brand families** (`scripts/analyse_families.py`): matches larger single packs listed as separate products, such as Good Day 200 g against the 827 g family pack. Name matching makes this one noisy, so treat it as an upper bound.
- **Caveat:** one dark store at one moment. Not a market dataset, as Swiggy's terms require.

**Results (VERIFIED, our data)**

| Measure | Identical-SKU ladders | Brand families (upper bound) |
|---|---|---|
| Comparable sets | 170 | 150 |
| Exactly 0% saving | 105 (62%) | n/a |
| Any saving above 0% | 63 (37%) | n/a |
| Saving of 10% or more | 20 (12%) | 44 (29%) |
| Median per-unit saving | **0.0%** | 1.65% |
| Mean | 2.7% | 7.5% |
| Spend-weighted (159 exact multiples) | **2.2%** | n/a |
| Big pack limited to 1-2 units per order | 120 of 156 | n/a |
| 10%+ families one student can buy alone (under ₹200) | n/a | 22 of 44 |

**Where savings exist**
- **Bulk household products:** Surf Excel Matic 1 L ₹265 against 3 L ₹554 (30%); Saffola oats 200 g against bulk; Tata Tea bulk.
- **Ready-to-drink and snack 3-packs:** about 10-16%, small rupee amounts (₹6-29).
- **Family packs:** Good Day Cashew 827 g at ₹147 against 200 g at ₹45 (about 21% per gram). One student can buy that alone.

**Where savings do not exist:** Maggi, cup noodles, Good Day multipacks, Colgate multipacks, eggs, Parle-G, Dark Fantasy multipacks and Tata Tea small packs. All are priced at exactly N times the single.

**Audit of the ₹888 basket and the ₹144 projected saving**

| Item | Page saving | Observed comparable | Observed saving |
|---|---|---|---|
| Noodles | ₹24 (14.3%) | Maggi 420 g: 2 × ₹79 against 420 g × 2 at ₹156 (1.3%) | ₹2 |
| Soap | ₹40 (16.7%) | Dettol Original 400 g ₹164 against 750 g ₹268 (12.8% per gram) | ₹31 |
| Biscuits | ₹30 (16.7%) | Good Day 200 g × 4 at ₹180 = 4 × ₹45 (0%) | ₹0 |
| Juice | ₹50 (16.7%) | Real Fruit Power 1 L × 2 at ₹231 against 2 × ₹117 (1.3%) | ₹4 |
| **Total** | **₹144 (16.2%)** | | **≈ ₹37 (4.1%)** |
| **Per person (÷4)** | **₹36** | | **≈ ₹9** |

**Assumptions that made the demonstration look favourable**
1. Every item has a multipack about 16% cheaper. The observed median is 0%.
2. Prices are "illustrative", yet all four line items save almost the same percentage, which looks engineered rather than observed.
3. The baseline is four separate orders. Roommates often already share one cart (to be tested), in which case pooling adds nothing.
4. Fees, the ₹99 minimum, MaxxSaver (an automatic discount above ₹999) and coupons are excluded.
5. Consumption is assumed equal, so splitting a pack causes no argument.
6. Per-order caps are ignored, though 120 of 156 big packs are capped at 1-2.
7. Waiting, coordinating, paying upfront and distributing cost nothing.
8. Whether the extra units are wanted is never asked: larger packs create unwanted inventory, such as a 5 kg detergent pack in a hostel room.

**Comparison with the alternatives** (base model: ₹1,000 basket, 4 students)

| Option | Student saving | Notes |
|---|---|---|
| 1. Individual purchases | Baseline | Each pays any per-order fees |
| 2. One manually shared cart (WhatsApp list) | Fee savings only (UNKNOWN; fees not readable without a cart change) | Already possible today with no product |
| 3. Existing offers (MaxxSaver at ₹999, coupons) | Up to ₹500 off at ₹999 or more (press, Apr 2025; current terms unverified) | Larger than any pack saving, and Swiggy-funded |
| 4. Offline kirana or D-Mart | UNKNOWN: no price evidence collected | Must be checked in the field before claiming anything |
| 5. Optimised multipack cart | ≈ 2.2% ≈ ₹5.50 per student per order, ≈ ₹50 a year | |

**Other questions from the brief**
- **Minimum viable group size:** about 1. The material savings are either family packs one person can buy, or household bulk (detergent) worth sharing only among people who already share a room.
- **Break-even coordination cost:** at ₹5.50 a person per order, 15 minutes of coordination breaks even at ₹22 an hour.
- **Who pays upfront and bears cancellation risk:** one student pays everything and chases the others, so the risk sits on that student.
- **Effect on Swiggy:**
  - Pooling removes orders, which cuts fee revenue.
  - Cheaper packs cut GOV.
  - Fewer drops save delivery cost.
  - Our model puts the net effect at roughly zero (₹3,300 a campus a year in the base case). Its sign depends on delivery cost per order, which Swiggy does not publish.
  - Swiggy gains nothing from students buying cheaper packs unless that brings new GOV from kiranas.

**The decisive question: would four students coordinate for this net saving?** **No.** At about ₹5.50 each per order, no rational group coordinates twice. The one pooling saving that matters is hitting a fee or MaxxSaver threshold. That saving is either Swiggy's own revenue or Swiggy-funded, and as "demand pooling" it is last year's winning idea.

### 5.2 Dineout Campus Hours
- **Idle hours versus availability:** UNKNOWN for NMIMS. Weekday 3-5 pm is a common teaching block; test it with real timetables (§10).
- **Distance (VERIFIED, team's 20 Dec pull, 10 "cafe" results):**
  - Distances were 1.4, 3.6, 4.3, 4.5, 5.1, 5.2, 5.8, 5.9, 6.0 and 7.5 km.
  - Only Bayleaf Cafe in Juhu is within walking range.
  - The campus coordinates are approximate.
- **Existing offers (VERIFIED):** the listed cafés already show "Flat 20-25% off" or "10% cashback + 10% bank offers". Steal Deals exists. Student Rewards reportedly gives 20% off Dineout bills over ₹799 (2025 press; current terms unverified).
- **The ₹199 offer from the restaurant's side** (`ch_restaurant` in the model; editable in the dashboard). Inputs: food cost 33%, GST 5% included, Swiggy take 8.7% (PROXY), extra labour ₹15, normal spend ₹400 a head, 35% cannibalisation.

| Restaurant view | Contribution |
|---|---|
| Net price after GST | ₹189.50 |
| Truly incremental cover | **₹95** |
| Full-price cover it replaces | ₹205 |
| Blended per cover | **₹23** |

- **The ₹199 offer from Swiggy's side:**
  - Revenue per 3.5-head booking: about ₹61.
  - Take lost on a cannibalised booking: about ₹122.
  - **Contribution per booking: ₹3** after a ₹15 incentive.
  - Break-even adoption: 84% of eligible students, which is impossible.
  - Turns negative above about 37% cannibalisation.
- **Group formation and no-shows:** UNKNOWN. The research doc's 2025 entries cite travel as the top hassle (BITS Hyderabad, 13 responses, so weak).
- **Merchant willingness to run a fixed-price menu:** UNKNOWN; call five merchants.
- **Distinctness from the 2025 winner:** low. "Social dine-out ecosystem" plus at least five public 2.0 prototypes with group dine-out (research doc §6).

### 5.3 Events Society Orders (and the pivot)
- **Event frequency, procurement, vendor relationships, negotiated prices, invoices:** all UNKNOWN. These are the core of the validation plan. Don't guess them; collect receipts.
- **Stress test of the 65-meal, ₹100-a-head example:**
  - **Price:** in the team's Food pull near NMIMS, restaurant "cost for two" runs ₹350-600, or ₹175-300 a head. ₹100 delivered is implausible from list menus at lunch peak. It needs bulk or off-peak pricing, which is why the pivot adds the idle-kitchen mechanism.
  - **Order cap:** 65 × ₹100 = ₹6,500, which exceeds the ₹1,000 builder cart cap. The demo must simulate the order; a real launch would use Swiggy's XL or catering flow.
  - **Timing:** "by 4 pm" needs scheduled delivery, which Food MCP v1 lacks.
  - **Diet split:** 15 vegetarian meals out of 65 is easy across multiple restaurants (up to 5 per order in the app, launched 2024).
  - **Last-minute RSVP changes** need a head-count lock, for example 24 hours before.
- **Kitchen capacity:** one kitchen producing 65 meals at 4 pm is plausible off-peak but unverified. Ask the restaurants.
- **Can Swiggy beat direct vendor relationships?** Not on relationship or credit. It can compete on:
  - convenience
  - the invoice and approval workflow
  - removing personal cash float
  - variety

  Only if price is within about 15%.

### 5.4 Month End Stretch
- **The arithmetic:** ₹800 ÷ 14 meals = **₹57 a meal**. That is below Toing (₹99-149) and the 99 Store (₹99), and leaves nothing for Food delivery.
- **What a kettle allows:** instant noodles, oats, bread, peanut butter and ready-to-drink items. Example from our data:
  - Maggi 280 g at ₹60 (4 portions)
  - Saffola oats 1.3 kg at ₹227
  - Pintola peanut butter 1 kg at ₹388

  Roughly ₹700 buys a week of monotonous carbohydrates with little protein, with nothing fresh and no fridge.
- **Fees and minimums:** Instamart's ₹99 minimum and handling fees take another 2-5% (press-reported).
- **The mess:** most hostel students already pay for one, which undermines the premise.
- **Commercially:** the idea asks Swiggy to help users spend less. Toing already captures that demand with Swiggy's own success metric (new and dormant users). **Kill.** Keep "allowance cycle" as a timing insight.

### 5.5 Hostel Pantry
Five problems, none of which goes away after the novelty wears off:
- Manual upkeep falls on whoever cares most.
- Offline buys from the canteen and kirana make the list wrong within days.
- Roommates turn over each semester.
- Consumption is unequal.
- A refill nudge duplicates `your_go_to_items`.

**Kill.**

### 5.6 Remaining ideas

| Idea | Duplication | Incentive abuse | Operational dependency | Payment friction | Food safety | Behaviour change | Feature or business |
|---|---|---|---|---|---|---|---|
| Squad Cart | Food group ordering exists (2024) | Low | Per-SKU caps | Someone pays first | n/a | Low | Feature |
| AI Agent | Swiggy already in ChatGPT and Claude | n/a | LLM errors on prices | n/a | n/a | Low | Interface |
| Campus Batching | 2025 winner; four or more 2.0 rivals | Low | Gate access, rider pooling | n/a | Cold food | Students must wait | Infrastructure; real business |
| Rewards and Streaks | Exists (Student Rewards, Campus Streaks) | High (fake squads) | Funding | n/a | n/a | Lasts only while the credit does | Subsidy |
| Split It | UPI, Splitwise | n/a | n/a | Is the problem itself | n/a | Low | Feature |
| Last Call | Replate, Good to Grab (India), Too Good To Go | Medium (regulars waiting) | Merchant listing discipline | Prepaid via Dineout | **High**: needs hold-time rules | Pickup trip | Small product on existing rails |

---

## 6. Quantitative model

**Files**
- `swiggy-economics.csv`: the editable model.
- `scripts/economics_model.py`: recomputes it. Edit the ASSUMPTION rows, then run `--from-csv`.
- The dashboard runs the same formulas, checked by `scripts/test_dashboard.js`.

**Approach**
- Units are INR per campus per academic year.
- Each vertical uses a different economic engine:

| Vertical | Engine | Basis |
|---|---|---|
| Food (Society Orders) | Contribution as a % of GOV | 7.7% CM (PROXY) |
| Dineout (Campus Hours) | Take-rate revenue less trade-down from full-price diners | 8.7% take (PROXY) |
| Dineout rails (Last Call) | Take-rate revenue on merchant-funded GOV | 8.7% take (PROXY) |
| Instamart (Bulk Buy) | Fee loss, delivery cost saved, margin lost on cheaper packs, CM on new GOV | Instamart CM -1% (VERIFIED) |

**Results**

| Idea | Pessimistic | Base | Optimistic | Per unit (base) | Break-even |
|---|---|---|---|---|---|
| Society Orders | -₹40,303 | **-₹11,335** (+₹8,665 before campus ops) | ₹1,03,050 | ₹385 per order | 52 orders a campus a year = 13.8 events per society at 25% capture |
| Campus Hours | -₹25,816 | **-₹13,577** (+₹1,423 before ops) | ₹1,97,632 | ₹3 per booking | 84% adoption of eligible students |
| Last Call | -₹16,472 | **₹31,430** | ₹3,91,440 | ₹8.40 per bag | 1.1 bags per venue a day |
| Bulk Buy (Swiggy) | -₹73 | ₹3,341 | ₹1,37,376 | Students save ₹5.50 per order | n/a |

**At scale** (base contribution × campuses; central fixed costs ignored)

| Idea | 10 campuses | 100 campuses | 1,000 campuses |
|---|---|---|---|
| Society Orders | -₹1.1 lakh | -₹11 lakh | -₹1.1 Cr |
| Campus Hours | -₹1.4 lakh | -₹14 lakh | -₹1.4 Cr |
| Last Call | ₹3.1 lakh | ₹31 lakh | ₹3.1 Cr |

The optimistic cases reach ₹10 Cr (Society Orders), ₹20 Cr (Campus Hours) and ₹39 Cr (Last Call) a year at 1,000 campuses. **Every one of these ideas is small next to Swiggy's ₹341 Cr quarterly Food EBITDA.** The pitch must sell a capability and a channel, not a profit line.

**Top three sensitivities** (each input moved from pessimistic to optimistic, the rest held at base)

| Idea | Drivers in order |
|---|---|
| Society Orders | Campus ops cost (₹30k swing) → capture share → events per society |
| Campus Hours | Cannibalisation → ops cost → Swiggy-funded incentive |
| Last Call | Venues listing → bags per venue a day → take rate |
| Bulk Buy | Orders replaced per pooled order → adoption → delivery cost saved |

**What must be true for Society Orders to be profitable**
- **Variable cost:** campus operating cost under about ₹8,000 a year, meaning self-serve onboarding run through existing ambassadors, or
- **Volume:** more than 50 orders per campus a year (for example 15 societies × 6 events × 55% capture).
- **No subsidy:** the price must reach parity with caterers without Swiggy money. Each ₹100 of incentive per order removes a quarter of the per-order contribution.

**Verified, proxy and assumed inputs**
- **Verified:** CM 7.7%, Instamart CM -1%, pack savings and caps.
- **Proxy:** Dineout take 8.7%, normal café spend ₹400, Instamart fees.
- **Assumed:** everything else, labelled in the CSV.
- **Not used:** no internal Swiggy metric was available or invented.

---

## 7. Originality

Full table with links in the dashboard (§06). Key items:

| Existing product | Date | Effect on our ideas |
|---|---|---|
| Swiggy Group Ordering | 2024 | Squad Cart and Split It already exist for Food |
| Multi-restaurant ordering (up to 5) | Oct 2024 | Adjacent to Society Orders |
| Swiggy XL EV fleet | Oct 2024 | Adjacent to Society Orders |
| Zomato Large Order Fleet (up to 50 people) | 16 Apr 2024 | Competitor for Society Orders |
| Swiggy for Work, Bill to Company | Nov 2025 | Corporate only; the campus billing gap is **unverified novelty** |
| Student Rewards | May 2025 | Rewards exist |
| Campus Streaks (4,800 campuses) | Sep 2025 | Rewards exist |
| Toing | Sep 2025 | Month End is covered |
| 99 Store | Jul 2025 | Month End is covered |
| MaxxSaver | Apr 2025 | Bulk Buy's real saving is already automated |
| Zepto SuperSaver | 2025 | Competitor value mode |
| Steal Deals | Q2 FY27 | Overlaps Campus Hours; rails for Last Call |
| Swiggy in ChatGPT and Claude | 2025-26 | AI Agent exists |
| Replate, Good to Grab, Too Good To Go | Various | Last Call precedent |

**Classification**

| Status | Ideas |
|---|---|
| Already exists | Squad Cart (Food), Rewards and Streaks, Month End (Toing), AI Agent, Split It |
| Exists in an adjacent product | Society Orders (XL, multi-restaurant, Bill-to-Company), Hostel Pantry (reorder) |
| Existing mechanism applied to a new segment | Bulk Buy (multipacks, MaxxSaver), Last Call (Too Good To Go on Steal Deals) |
| Already exists or prior winner | Campus Hours (Steal Deals, 2025 winner), Campus Batching (2025 winner) |
| Meaningfully differentiated, novelty unverified | The approval, budget and society-billing layer of Society Orders |

The 30-second dismissal and strongest response for each idea are in Appendix A.

**Not verified:**
- Full public 2.0 submissions beyond the 13 listed in the research doc.
- The 2025 runner-up and IIM Bangalore ideas.
- Reddit and YouTube.
- Whether any 2.0 team pitches society or institutional procurement. None of the 13 rival descriptions in the research doc mentions it, but we did not open those repos, and that sample leans towards group ordering.

---

## 8. Overlooked opportunities

We set every proposal aside and mapped needs across the student lifecycle:

| Moment | Need | Already served by |
|---|---|---|
| Moving in | Setting up a room in a new city | Amazon, parents |
| Hostel living | Shared essentials | Instamart |
| Mess dissatisfaction | A cheap alternative meal | Toing, 99 Store |
| Late night | Food after the mess shuts | Late Night Eats (offices), 2025 entries |
| Exams | Late-night delivery | Delivery is slow, and gates are closed |
| Allowance cycle | Money runs out at month end | Toing |
| Group purchases | Splitting a shared order | Group order, UPI |
| Events and student organisations | Bulk food, budgets, approvals, invoices | **Nothing campus-specific** |
| Delivery restrictions | Riders can't reach rooms | Nothing |
| Festivals | Party orders | Multi-restaurant ordering |
| Internships and relocation | Settling into a new city for a few months | Nothing |

Five opportunities follow, scored on the same rubric (Appendix A):

1. **Bill-to-College hospitality.** This one needs no discount, no group coordination and no AI. Departments and placement cells order meals on a college account. Clean economics, but the end user is not a student, so it is off-brief. **Treat it as Society Orders' scale-up path.**
2. **Freshers' move-in kit.** A strategic fit, because Swiggy prizes new users. It cannot be validated in December and retention is unknown. **Validate later.**
3. **Mess-off nights.** Already pitched in 2025 (Smart Meal Hours) and 2026 (Campus Mode). **Kill.**
4. **Gate drop points.** A real pain, but ops and capex, and pitched before. **Defer.**
5. **Internship relocation.** Thin and seasonal. **Kill.**

None of the new ideas beats the recommended pivot on probability of winning. That is a result, not a reluctance to promote new ideas.

---

## 9. Scoring framework

**Weights:** the provisional 70/30 breakdown from the brief (official at the top level, provisional below).

**Uncertainty bands:** evidence confidence sets a band of ±4 (High), ±7 (Medium) or ±10 (Low) points on the total.

**Appendix B** has the raw score table. The dashboard explains each score and its reasoning.

**Robustness:** we re-ranked under six weightings:
- Provisional 70/30
- Business-only 85/15
- Prototype-heavy 50/50
- Evidence-first
- Sceptical judge (differentiation ×2, unit economics ×1.5)
- Equal weights

**Society Orders on idle kitchens leads under all six**, scoring 64.7-72.4. Last Call is the closest rival from a different idea family, 5-10 points behind. Campus Hours takes third place only under prototype-heavy weights, because its MCP demo is the easiest.

**Caveats on the scores**
- The weights do not change the winner, but the scores are our judgement. Society Orders (61-75) overlaps with Last Call (50-70), so the field tests decide.
- What would change the scores:
  - receipts showing frequent events (up)
  - caterer price gaps (down)
  - bakery waste counts (Last Call up or down)

**Fatal flaws that a high total cannot offset**

| Idea | Fatal flaw |
|---|---|
| Bulk Buy | No saving |
| Campus Hours | Swiggy contribution about zero or negative above 37% cannibalisation |
| Month End | Toing exists |
| Rewards | Exists |
| Squad Cart | Exists |
| Campus Batching | Prior winner (competition-specific) |
| Society Orders | Conditional: price gap or invoice refusal |
| Last Call | Conditional: surplus volume or food safety |

**Four rankings**

| Lens | 1 | 2 | 3 |
|---|---|---|---|
| Probability of winning | Society Orders (pivot) | Last Call | Campus Hours |
| Real-world business | Campus Batching | Last Call | Society Orders |
| Can validate before 22 Dec | Bulk Buy (done, and failed) | Society Orders | Campus Hours |
| Long-term strategic potential | Society Orders → institutional channel | Campus Batching | Bill-to-College |

---

## 10. Validation experiments

These are summarised here. Full scripts, recruitment, sample sizes, limitations and evidence capture are in `swiggy-validation-plan.md`.

| | Society Orders | Last Call | Campus Hours |
|---|---|---|---|
| Central assumption | Societies hold frequent food events, and restaurants can quote near caterer prices | Bakeries have sellable surplus nightly, and students collect it | Students are free when kitchens are idle, nearby, and incremental |
| Cheapest disproof | 8+ real receipts plus 5 restaurant quotes plus a live Swiggy menu price | 3 nights of closing-time counts at 6 venues plus a real-price choice task | 20 timetables plus live Dineout slots plus 15 past-behaviour interviews |
| Pass | Median ≥4 food events per society a year; quote gap ≤15%; ≥50% of organisers fronted money or waited more than 14 days | ≥3 venues with ≥3 sellable items a night; ≥2 willing to list | ≥40% free twice a week at 3-5 pm; ≥3 venues within 1.5 km; under 30% already eat out there at full price |
| Kill | Median under 2 events, gap over 25%, or finance refuses platform invoices | Under 2 venues, or items unsafe to hold | Any one threshold missed |
| Time and cost | 3 h, ₹0 | 2 evenings, ≤₹300 | 3 h, ₹0 |

---

## 11. Deliverables

All new files are in this folder (`Claude Code Review/`):

| File | What it holds |
|---|---|
| `swiggy-stress-test.html` | Interactive dashboard; standalone, offline, printable |
| `swiggy-stress-test.md` | This memo |
| `swiggy-economics.csv` | Editable model |
| `swiggy-validation-plan.md` | Field plan |
| `scripts/` | Pull, analysis, model, build and tests |
| `data/` | Raw Instamart pulls, derived CSVs and the failed-call log |

---

## 12. Final verdict

1. **Build today:** Society Orders on idle kitchens, provided §10's receipt and quote thresholds pass by tonight. If they fail, build Last Call.
2. **Strongest underlying business:** Campus Batching, because it cuts delivery cost on existing high-volume campus orders without subsidy. It cannot be modelled without internal data, and it is last year's winning idea. Of the ideas we could model, Last Call has the best base-case unit economics.
3. **Most likely to win:** Society Orders on idle kitchens. Its insight is campus-specific, it is clear of the 2025 entries and the 13 public 2.0 rivals we found, it needs no subsidy, it can be proven with receipts in 48 hours, and it gives a clean MCP demo.
4. **Looks impressive but collapses:** Instamart Bulk Buy. A polished calculator built on a 16% saving that turns out to be a median of 0%.
5. **Most underrated:** Last Call. It runs on Swiggy's newest Dineout rails, the merchant funds the discount, and its economics are the best we modelled.
6. **Strongest argument against the recommendation:**
   - It is small: base contribution is negative after campus operating costs, and even the optimistic case is about ₹10 Cr a year at 1,000 campuses.
   - Organisers buy rarely, and caterers bring relationships, credit and serving staff that Swiggy does not.
   - A judge can ask: "Why would Swiggy build enterprise billing for a ₹7,000 order that happens six times a year?"
7. **Evidence that would reverse it:** five restaurant quotes for 60 meals at 4 pm coming back more than 25% above what the society actually paid its caterer last time. Swiggy would then be a convenience premium, not a solution. Switch to Last Call.
8. **Validate in the next three hours:**
   - Collect 8+ society food receipts from last semester (vendor, heads, per-head price, who paid, days to reimbursement, GST invoice required?).
   - Phone 5 restaurants within 3 km for a 60-meal 4 pm quote.
   - Price the same order from live Swiggy menus once the rate limit clears.
9. **Stop immediately:**
   - the Bulk Buy calculator and its ₹888 basket
   - Hostel Pantry, Month End, Rewards and Split It
   - any further AI-agent framing as differentiation
   - re-researching group dine-out
10. **If every existing idea is weak:** they mostly are. The replacement is the Society Orders pivot, which is a recombination of two existing ideas, with Bill-to-College as its scale path.

### Recommended idea: Society Orders on idle kitchens

**One-sentence pitch.** Swiggy Society Orders lets a student committee feed 30-150 people within a fixed per-head budget, using restaurants' idle afternoon kitchens, a faculty-approval link and a GST invoice billed to the society. Organisers stop fronting money, and Swiggy wins unsubsidised, high-value orders it never sees today.

**Target user.**
- **Primary:** the event head or treasurer of a student society or committee.
- **Secondary:** the faculty coordinator who approves spend.

**Core insight (hypothesis until receipts are in).** The pain in campus event food is not finding food. It is the money and the paperwork:
- a fixed per-head budget
- a personal cash float
- a GST invoice for reimbursement
- an approval chain
- head counts that change on the day

Restaurants, meanwhile, have idle kitchens in exactly the 3-6 pm window when most campus events eat.

**Why Swiggy.**
- It has restaurant breadth and multi-restaurant checkout.
- It has an XL bulk fleet.
- It already has Bill-to-Company billing rails in Swiggy for Work.
- It already reaches campuses through Student Rewards and Campus Streaks (3,500-4,800 campuses).

Caterers can't offer variety or invoices at scale, and WhatsApp can't handle approvals or billing.

**Why now.**
- Swiggy has shipped every component (XL fleet 2024, multi-restaurant 2024, Bill-to-Company 2025). Only the campus wrapper is missing.
- Swiggy's Q2 FY27 letter shows it is actively opening new occasions on idle restaurant capacity (Steal Deals, Cine Dining).
- The GST Council has proposed cutting GST on delivery from 18% to 5%, which would lower delivered cost.

**Business model.**
- Standard commission and fees on incremental GOV that today goes to offline caterers.
- The restaurant funds the off-peak price, so Swiggy funds no discount.
- Contribution is about ₹385 per 50-head order at the 7.7% Food CM proxy.
- Break-even needs low-touch campus operations or about 50 orders per campus a year.

**Minimum viable prototype.**
- A web app reading cached, real Food MCP results:
  - `search_menu` for meal boxes, thalis and veg options near campus
  - `get_restaurant_menu` for prices
  - `fetch_food_coupons`, read-only
- A budget optimiser that splits the order across at most 5 restaurants to hit the per-head price and the veg/non-veg split.
- An approval link and a GST-invoice mock-up.
- A clearly labelled "simulated placement" step. The real cart would exceed the ₹1,000 builder cap, and the demo must never place an order.

**90-second demo storyline**
| Time | Shows |
|---|---|
| 0-10 s | A real WhatsApp message from an organiser (with permission) and the receipt from last month's event: ₹X a head, paid personally, reimbursed after Y days |
| 10-30 s | The organiser enters 65 people, ₹120 a head, 15 veg, 4:30 pm |
| 30-55 s | Live MCP results: three plans across nearby restaurants, each with per-head cost against budget and an "off-peak kitchen" price marked as a proposed restaurant offer |
| 55-70 s | The faculty coordinator approves by link; a GST invoice is generated in the society's name |
| 70-85 s | Head count drops to 58 before cutoff; quantities and invoice update |
| 85-90 s | Results slide: receipts collected, quotes against caterer, contribution per order |

**Five-slide submission narrative**
1. **Campus insight:** the money and paperwork problem in campus event food, with receipt evidence (n, per-head prices, float and reimbursement days).
2. **Solution:** Society Orders: budget-first planning, off-peak kitchen pricing, approval and invoice.
3. **User journey:** organiser → faculty → restaurant → one delivery → invoice; plus the restaurant's view of the 4 pm slot.
4. **Business impact:**
   - Incremental GOV from caterers.
   - Contribution per order, ops break-even, and scale at 10, 100 and 1,000 campuses, stated honestly.
   - The channel value: the first institutional account inside a campus, extending to Bill-to-College.
5. **Execution plan:**
   - Pilot at 3 campuses, 10 restaurants each.
   - Metrics: quote gap, repeat orders per society, on-time rate, reimbursement days.
   - Dependencies: scheduled bulk orders, society billing.
   - Risks and kill criteria.

**Ten hardest judge questions, with evidence-backed answers**

| # | Question | Answer (and what evidence must back it) |
|---|---|---|
| 1 | How often do societies actually order food? | Answer with the receipt count and the society list from §10. If the median is under 4 events a year, say so and show Bill-to-College as the volume lever. |
| 2 | Why not use a caterer? | Show the quote comparison. Swiggy wins only within about 15% of the caterer price; its edges are variety, no cash float, invoices and approval. |
| 3 | Swiggy already has XL and multi-restaurant ordering. What's new? | Budget-first planning, approval, society billing and off-peak pricing. None exists for campuses (Bill-to-Company is corporate-only). |
| 4 | Why would restaurants discount? | The 3-6 pm kitchen is idle. Our model shows a truly incremental cover is worth about ₹95 to a restaurant, against ₹23 for a dine-in discount diluted by trade-down. Back this with quotes. |
| 5 | Is this a business or a feature? | Contribution of about ₹385 per order with no subsidy. Base case negative after campus ops; it needs self-serve operations. Admit it is small: the value is the institutional channel. |
| 6 | What about Zomato's Large Order Fleet? | Delivery can be copied; the billing and approval relationship with the society is the switching cost. Weak but real. |
| 7 | Will colleges accept platform invoices? | Ask two finance offices or faculty coordinators before submission, and report what they say verbatim, with permission. |
| 8 | How do you handle head-count changes and no-shows? | A head-count lock 24 hours before, a ±10% buffer, and itemised invoices. |
| 9 | Food safety and timing at 4 pm? | One XL drop, packaged meals, restaurant hygiene ratings shown, and a time slot agreed in advance. Scheduled bulk delivery is a dependency Swiggy must confirm. |
| 10 | Where is MCP in this? | Live `search_menu` and `get_restaurant_menu` power the plans. Placement is simulated because the builder cart cap is ₹1,000 and orders are real. |

---

## Limitations and failed verification

- **Rate limits:** seven Instamart queries, the Dineout `get_available_slots` call for Bayleaf Cafe and the Food `search_menu` call for "veg thali" were rate limited (HTTP 429) and not retried further.
- **Instamart fees:** handling, small-cart and delivery fees could not be read without `update_cart`, which changes state, so fee figures come from Feb 2026 press reports and are unverified.
- **Shareholder letter extraction:** the text extraction missed some table rows (Food AOV, out-of-home revenue), so those are not used, apart from the labelled revenue proxy.
- **Instamart pricing:** one dark store at one moment; prices and offers change hourly.
- **Campus coordinates:** NMIMS's coordinates are approximate, so distances are approximate.
- **Scores and verdicts:** all are judgements; the validation plan exists to overturn them.

---

## Appendix A. Idea teardowns (generated from scripts/ideas.py)

### Society Orders on idle kitchens

*Combination (Society Orders + Campus Hours insight)* · **Product** · verdict **Build** · evidence confidence Medium · score 68/100 (±7)

**Concept.** A society organiser sets head count, per-head budget and diet split; Swiggy builds a multi-restaurant plan priced on restaurants' idle 3-6 pm kitchens, routes it to the faculty coordinator for approval, delivers in one XL drop and issues a GST invoice billed to the society.

**Fatal flaw.** Conditional: dies if restaurant bulk quotes sit more than 25% above the caterer price organisers paid last time, or if the college will not reimburse against a platform GST invoice.

**Problem reality.** Committees feed 30-150 people several times a semester on a fixed per-head budget. The organiser phones caterers, pays out of pocket or chases an advance, then needs a GST invoice to be reimbursed. Most intense for treasurers and event heads; triggered by workshops, orientations, guest lectures, fests. Today: a known caterer or canteen, cash or UPI, paper bill. Pain: personal cash float, reimbursement delay, no-shows and diet changes. Student-specific because the budget, approval chain and reimbursement are institutional. Disproved if receipts show fewer than two food events per society per year or if organisers never front money.

**Value proposition.** Organiser saves 1-3 hours of calling and stops floating ₹5,000-10,000 (both to be measured). Coordination falls on one person, not a group, so a drop-out changes the head count, not the order. Works without any discount if the price matches the caterer. Second and tenth use come from the society's recurring calendar and saved menus.

**Swiggy's right to win.** Swiggy already has the rails: restaurant breadth, multi-restaurant carts (up to 5, 2024), an XL bulk fleet (Oct 2024) and Bill-to-Company in Swiggy for Work (Nov 2025). Missing is the campus wrapper: budgets, approvals and society billing. WhatsApp plus a caterer solves the food; it does not solve invoicing, float or approvals. Zomato's Large Order Fleet (Apr 2024) could copy the delivery; the institutional billing relationship is the moat, and it is weak.

**Business viability.** Revenue is commission and fees on GOV that today goes to offline caterers, so it is largely incremental. Restaurants fund the off-peak price because the kitchen is idle. Model: ₹385 contribution per 50-head order at a 7.7% Food CM proxy, but ~52 orders per campus a year are needed to cover a ₹20,000 campus cost (base case is negative after ops; positive before ops). Survives without promotion only if price parity holds. 10 campuses = pilot; 1,000 campuses needs self-serve onboarding, not ambassadors.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Caterers undercut restaurant menus once serving staff are included | Quote gap above 15% in the first 20 RFQs |
| Too few events per society | Fewer than 3 orders per active society in the first semester |
| Colleges reject platform invoices for reimbursement | Any finance office refusal in pilot colleges |
| Late or cold bulk deliveries at 4 pm | On-time rate under 95% in first 30 drops |
| Restaurants decline off-peak pricing | Fewer than 3 of 10 nearby kitchens accept the RFQ |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Is this big enough? Needs evidence it extends to institution hospitality budgets. |
| CFO | Contribution per campus is negative after ops in base case; show self-serve cost. |
| Product | Low frequency: prove repeat from society calendars. |
| Instamart ops | Not an Instamart idea; no inventory risk. |
| Restaurant partner | Idle-kitchen bulk at 4 pm is attractive if prepaid and scheduled. |
| Student | Organisers care; attendees do not see Swiggy at all. |
| Campus admin | Wants approval, invoices, food-safety accountability: this helps them. |
| Engineering | Food MCP caps carts at ₹1,000 and has no scheduling: demo must simulate placement. |
| Judge | Distinct from 2025 entries and 13 public 2026 rivals; needs receipts as proof. |
| Rival team | Could match it with a caterer marketplace pitch; our edge is real receipts and quotes. |

**Originality:** Exists in an adjacent product. 30-second dismissal: "Swiggy already does bulk with XL fleet and multi-restaurant carts." Best response: Those deliver food; none handles per-head budgets, faculty approval or society billing, and Bill-to-Company is corporate-only.

### Events Society Orders (as proposed)

*HTML shortlist #3* · **Product** · verdict **Pivot** · evidence confidence Medium · score 63/100 (±7)

**Concept.** 65 workshop meals by 4 pm, 15 veg, at ₹100 each, with menu comparison, RSVP updates and an invoice.

**Problem reality.** Same as the pivot. The ₹100 per head example is the weak point: Swiggy restaurant list prices near NMIMS run ₹350-600 for two in our Food pull, so ₹100 delivered likely needs bulk or off-peak pricing that the original idea does not explain.

**Value proposition.** As above, minus a price mechanism. Without one the organiser saves effort but may pay more than the caterer.

**Swiggy's right to win.** Same rails. Weaker because nothing explains why a restaurant would hit ₹100.

**Business viability.** Positive per order, ops-sensitive; see the pivot.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Price cannot reach ₹100 delivered | Median menu price for a full veg meal above ₹130 |
| RSVP churn wrecks quantities | Head count changes above 15% after cutoff |
| One kitchen cannot make 65 meals by 4 pm | Restaurant declines or splits orders |
| Invoices not accepted | Finance office refusal |
| Low frequency | Under 3 orders per society per semester |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Fine, but where is the price mechanism? |
| CFO | ₹100 per head leaves ~₹8 contribution per head at 7.7%; fine if no subsidy. |
| Product | Repeat depends on calendar. |
| Instamart ops | n/a |
| Restaurant partner | ₹100 at peak lunch is unattractive. |
| Student | Organisers interested; price decides. |
| Campus admin | Positive if invoices work. |
| Engineering | ₹1,000 cart cap; scheduled delivery absent. |
| Judge | Original enough; example price looks invented. |
| Rival team | Would attack the ₹100 number. |

**Originality:** Exists in an adjacent product. 30-second dismissal: "Zomato and Swiggy already do bulk orders." Best response: Answer with the pivot's budget, approval and invoice workflow.

### Last Call

*HTML 'research later'* · **Product** · verdict **Validate** · evidence confidence Low · score 60/100 (±10)

**Concept.** Bakeries and cafés near campus list end-of-day surplus as a Dineout Steal Deal for pickup after the mess closes; students pay ~50% of shelf value.

**Fatal flaw.** Conditional: dies if nearby bakeries have under ~1 sellable surplus bag a day each, or if food-safety liability for surplus is unacceptable to Swiggy.

**Problem reality.** Merchants discard unsold baked goods daily (to be measured); students are hungry and price-sensitive after the mess closes. Weakly student-specific: anyone near a bakery benefits. Disproved if merchants report near-zero waste or already sell it off at a discount.

**Value proposition.** Student saves ~₹60-100 per bag against shelf value; no coordination; works without Swiggy subsidy because the merchant funds the discount from goods that would be thrown away. Repeat depends on reliability of supply.

**Swiggy's right to win.** Swiggy's Q2 FY27 letter says Steal Deals sells single dishes and targets cafés, bakeries and younger impulse diners: the rails exist. Replate and Good to Grab do this in Hyderabad and Bengaluru at small scale. Zomato could copy quickly.

**Business viability.** Pure take on merchant-funded GOV, ₹8-10 per bag at an 8.7% take proxy. Base model ₹31,000 per campus a year after ops, entirely driven by venues and bags per day, both unmeasured. Cannibalisation of full-price regulars is the main revenue risk.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Surplus too small or unpredictable | Listings under 1 bag per venue-day |
| Regulars wait for discounts | Full-price evening sales drop at listing venues |
| Food-safety complaint | Any illness report |
| Pickup distance kills demand | Sell-through under 60% |
| Merchants churn after novelty | Under 50% of venues listing in week 4 |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Sustainability story, but tiny GOV per bag. |
| CFO | Merchant-funded, no subsidy: good. Small absolute. |
| Product | Supply reliability drives retention. |
| Instamart ops | n/a |
| Restaurant partner | Recovers revenue on sunk cost; fears cannibalisation. |
| Student | Likes cheap food; dislikes surprise contents and trips. |
| Campus admin | Neutral; off-campus pickup. |
| Engineering | Steal Deals may not be exposed in MCP; demo via Dineout search/details. |
| Judge | "That's Too Good To Go." |
| Rival team | Easy to copy; differentiation is Steal Deals rails. |

**Originality:** Existing mechanism applied to a new segment. 30-second dismissal: "Too Good To Go, Replate and Good to Grab already exist." Best response: None on a national dining platform in India; Steal Deals rails launched in 2026 make it near-zero build for Swiggy.

### Dineout Campus Hours

*HTML shortlist #2; research doc favourite* · **Product** · verdict **Pivot** · evidence confidence Medium · score 52/100 (±7)

**Concept.** Fixed-price menus (₹199 a head) in restaurants' quiet 3-5 pm hours, searchable by free time and group size.

**Fatal flaw.** Cannibalisation: at a ₹400 normal spend, Swiggy's revenue per booking turns negative once more than ~37% of ₹199 bookings would have happened anyway. Also overlaps Steal Deals and the 2025 winner.

**Problem reality.** Students want affordable group outings; restaurants have empty afternoon tables. But students are in class 3-5 pm on weekdays, and in our NMIMS pull 9 of 10 cafés were 3.5-7.5 km away. The research doc's own risks (class timing, travel) are not resolved.

**Value proposition.** ₹100-200 saved per head against normal spend, but a 30-60 minute round trip in Mumbai traffic and group scheduling. Without a discount there is no product.

**Swiggy's right to win.** Dineout already runs flat 20-25% offers on the cafés we pulled, Student Rewards reportedly gives 20% off Dineout bills over ₹799, and Steal Deals (Q2 FY27) sells single dishes at accessible prices to younger diners. Little is left to own.

**Business viability.** Swiggy earns ~₹61 on a 3.5-head ₹199 booking at an 8.7% take proxy, but loses ~₹122 of take on every booking that would have been full price. Base model: ₹3 per booking, negative after ops; break-even adoption 84% of eligible students. Restaurant contribution falls from ₹95 per incremental cover to ₹23 blended once cannibalisation is included.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Class timetables clash with 3-5 pm | Under 20% of bookings on weekdays |
| Regular diners trade down to ₹199 | Share of bookers with prior full-price Dineout history above 35% |
| Travel kills the saving | Median booking distance above 2 km |
| Groups no-show | No-show above 15% |
| Restaurants exit after one month | Slot inventory falls week on week |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Social dining is the 2025 winner's turf. |
| CFO | Discount on existing demand; contribution near zero. |
| Product | Group scheduling drop-off. |
| Instamart ops | n/a |
| Restaurant partner | Idle tables attractive; cannibalisation and staff costs not. |
| Student | Cheap but far, and clashes with class. |
| Campus admin | Neutral (off campus). |
| Engineering | Best MCP fit: search, details, slots are all read-only and live. |
| Judge | "Last year's winner plus Steal Deals." |
| Rival team | At least five public 2.0 prototypes include group dine-out. |

**Originality:** Already exists / adjacent. 30-second dismissal: "Dineout already has offers, Student Rewards and Steal Deals; the 2025 winner pitched social dine-out." Best response: Only defensible as the idle-kitchen pricing mechanism, which works better delivered (see Society Orders).

### Freshers' move-in kit

*New: overlooked opportunity* · **Distribution** · verdict **Validate** · evidence confidence Low · score 52/100 (±10)

**Concept.** Hostel-specific move-in lists (what the hostel allows, what seniors say you need) delivered by Instamart on move-in day, as the acquisition moment for new students.

**Problem reality.** Every year new students arrive in an unfamiliar city with a shopping list (bucket, extension cord, bedding, snacks). Once a year per student; intense for 1-2 weeks. Today: parents, local market, Amazon in advance.

**Value proposition.** Saves a market trip in an unfamiliar city; the value is convenience, not discount.

**Swiggy's right to win.** Swiggy values new-to-platform users (Toing's success metric in the Q2 FY27 letter is 2 of 3 users new or dormant). Instamart now sells non-grocery. Amazon and Flipkart dominate planned purchases.

**Business viability.** One-off basket, possibly large; value is the acquired user's lifetime, which we cannot estimate without internal retention data.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Parents buy at home before arrival | Low baskets in week 1 |
| Hostel lists vary too much | Curation cost per hostel |
| Seasonality | Activity concentrated in 3 weeks |
| Amazon cheaper for durables | Basket mix skewed to snacks |
| No retention | Month-2 repeat under baseline |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Acquisition story fits strategy. |
| CFO | Need retention data we lack. |
| Product | One-time; retention unproven. |
| Instamart ops | Non-grocery assortment depth at dark stores. |
| Restaurant partner | n/a |
| Student | Useful once. |
| Campus admin | Could share official lists. |
| Engineering | Search and cart via MCP are easy. |
| Judge | Fresh angle. |
| Rival team | Can't validate in December: no move-in happening. |

**Originality:** Unverified novelty. 30-second dismissal: "It's just a curated collection." Best response: It is: the value is timing the acquisition moment, which needs retention evidence we lack.

### Campus Batching

*HTML 'defer'* · **Infrastructure** · verdict **Defer** · evidence confidence Low · score 49/100 (±10)

**Concept.** Group campus orders into 10-minute delivery windows at the gate.

**Fatal flaw.** Competition-specific: it is the 2025 winner's demand-pooling idea and at least four public 2.0 rivals pitch it.

**Problem reality.** Late, cold deliveries and gate-only handoff; real and frequent on residential campuses.

**Value proposition.** Lower delivery cost and possibly lower fees; students wait for a window.

**Swiggy's right to win.** Only Swiggy has the order flow and rider network; nobody else can batch its orders.

**Business viability.** Delivery is the largest variable cost in Food contribution, so batching many existing orders is the biggest real-world lever here, but it needs internal cost data and ops pilots.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Students won't wait | Window opt-in below 30% |
| Gate congestion | Handoff time rises |
| Restaurant prep misaligned | Wait at restaurant rises |
| Savings not passed on | No fee drop visible |
| Admin bans riders gathering | Security complaints |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Strategic, but ops not product. |
| CFO | Strong if cost per order data supports it. |
| Product | Waiting is a cost. |
| Instamart ops | n/a |
| Restaurant partner | Neutral. |
| Student | Wants speed. |
| Campus admin | Gate management issue. |
| Engineering | Can't demo with MCP: no dispatch API. |
| Judge | "That's last year's winner." |
| Rival team | Crowded. |

**Originality:** Existing mechanism / prior winner. 30-second dismissal: "Demand pooling won in 2025." Best response: None strong for this competition.

### Mess-off nights

*New: overlooked opportunity* · **Feature** · verdict **Kill** · evidence confidence Low · score 48/100 (±10)

**Concept.** Push campus-specific menus when the mess is closed or serving its least-liked meal.

**Problem reality.** Mess closures and disliked menus are predictable demand spikes.

**Value proposition.** Better timing, not a new value.

**Swiggy's right to win.** Swiggy can do this today with targeting; Toing and 99 Store already cover price.

**Business viability.** Marketing optimisation; small incremental GOV.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Notification fatigue | Opt-out rate |
| Mess calendars unavailable | Data coverage |
| Already targeted | No lift vs control |
| Price, not timing, binds | Low conversion |
| Copyable | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Feature. |
| CFO | Small lift. |
| Product | Fine. |
| Instamart ops | n/a |
| Restaurant partner | More orders. |
| Student | Already orders then. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | Hungry Birds (2025) and Campus Mode (2026) pitched it. |
| Rival team | Crowded. |

**Originality:** Exists in prior entries. 30-second dismissal: "Smart Meal Hours, 2025." Best response: None.

### Squad Cart (shared Instamart cart)

*HTML 'build on'* · **Feature** · verdict **Kill** · evidence confidence High · score 46/100 (±4)

**Concept.** Shared cart by link for Instamart.

**Fatal flaw.** Group ordering already exists for Food (2024); students already share one Instamart account or forward a list.

**Problem reality.** Duplicate purchases and splitting; mild.

**Value proposition.** Minutes saved; no rupees beyond threshold effects.

**Swiggy's right to win.** Swiggy could ship it; it's a feature.

**Business viability.** Fewer, larger orders: fee revenue down, delivery cost down; roughly neutral.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Low usage | Under 2% of carts shared |
| Payment friction | Unpaid shares |
| One person pays anyway | Settlement rate |
| Fee loss | Orders per user drop |
| Copyable | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Feature. |
| CFO | Neutral to negative. |
| Product | Low. |
| Instamart ops | Cart caps per SKU bind. |
| Restaurant partner | n/a |
| Student | WhatsApp a list. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | "Exists for Food." |
| Rival team | Five public rivals pitch shared carts. |

**Originality:** Exists in an adjacent product. 30-second dismissal: "Swiggy launched group ordering in 2024." Best response: None.

### Instamart Bulk Buy

*HTML first choice* · **Feature** · verdict **Kill** · evidence confidence High · score 44/100 (±4)

**Concept.** Roommates enter quantities; Swiggy switches to sealed multipacks and shows each share.

**Fatal flaw.** The saving barely exists. In 170 identical-SKU pack ladders pulled live on 20 Dec 2026 the median per-unit saving is 0% and the spend-weighted saving 2.2%; 120 of 156 big packs are capped at 1-2 per order.

**Problem reality.** Assumed: students overpay by buying singles. Observed: most Instamart multipacks of noodles, biscuits, toothpaste, cup noodles and eggs are priced at exactly N times the single. Real savings sit in detergent, tea and oats bulk packs, bought monthly, and in larger family packs one student can buy alone.

**Value proposition.** Base case ₹5.50 per student per pooled order (₹1,000 basket × 2.2% ÷ 4), about ₹50 a year. The HTML's ₹36 per person rests on a 16% saving assumption about 7x what we observed.

**Swiggy's right to win.** None special: Instamart already prices multipacks and runs MaxxSaver (auto discount above ₹999, Apr 2025). Students already share a cart informally.

**Business viability.** Pooling removes orders (fee revenue) and moves spend to cheaper packs (GOV and margin). Model: roughly neutral for Swiggy (₹3,300 a campus a year base) and depends on delivery cost saved, which is unpublished.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Savings too small to notice | Median shown saving under ₹10 a person |
| Group never forms twice | Repeat pooled order under 20% |
| Per-order caps break the cart | SKU limit errors |
| Fee and GOV loss | Orders per user fall |
| Splitting hassle | Unsettled shares |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Not strategic. |
| CFO | Reduces orders and GOV; negative-to-neutral. |
| Product | No second use for ₹5. |
| Instamart ops | Per-SKU caps (often 1-2 units) block multipacks; split distribution unhygienic for loose items. |
| Restaurant partner | n/a |
| Student | Would not coordinate for ₹5. |
| Campus admin | n/a |
| Engineering | Easy: search_products returns variants and prices. |
| Judge | "Multipacks aren't cheaper." |
| Rival team | Any rival with a price check kills it. |

**Originality:** Existing mechanism applied to a new segment. 30-second dismissal: "Your own data show a 0% median saving." Best response: None. Use the finding as evidence of rigour, not as the product.

### Month End Stretch

*HTML secondary* · **Feature** · verdict **Kill** · evidence confidence Medium · score 44/100 (±7)

**Concept.** Stretch ₹800 across seven days of breakfasts and dinners with only a kettle.

**Fatal flaw.** Swiggy already built the business: Toing (₹99-149 meals; 2 of 3 users new or dormant, Q2 FY27) and the 99 Store.

**Problem reality.** Allowance runs out at month end: real and recurring. But ₹800 for 14 meals is ₹57 a meal, below Toing and the 99 Store, and with a kettle only it means instant noodles, oats, bread and peanut butter. Most hostel students have a mess for these meals.

**Value proposition.** Budget discipline; nutrition poor; Instamart minimum ₹99 and fees eat the budget.

**Swiggy's right to win.** Toing already is Swiggy's answer to value-seeking students.

**Business viability.** Explicitly reduces spend; benefit only if it retains users who would otherwise leave, which Toing already targets.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Users spend less | GOV per user falls |
| Novelty fades | Week-2 use |
| Mess covers meals | Low uptake in hostels |
| Toing cheaper | Switching |
| Nutrition complaints | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Toing exists. |
| CFO | Spend reduction. |
| Product | Interesting insight on allowance cycle. |
| Instamart ops | Small baskets. |
| Restaurant partner | n/a |
| Student | Real pain; mess is cheaper. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | "That's Toing." |
| Rival team | Easy to beat. |

**Originality:** Already exists. 30-second dismissal: "Swiggy launched Toing in 2025." Best response: Keep the allowance-cycle timing insight for Toing marketing.

### AI Ordering Agent

*HTML 'use for search'* · **Infrastructure** · verdict **Kill** · evidence confidence High · score 43/100 (±4)

**Concept.** Natural-language group ordering with explicit checks.

**Fatal flaw.** Swiggy already runs ordering inside ChatGPT and Claude through its MCP servers; AI is the interface, not the product.

**Problem reality.** Search friction for complex requests; modest.

**Value proposition.** Minutes.

**Swiggy's right to win.** Swiggy already ships it.

**Business viability.** Enabler only.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Novelty | Repeat |
| Hallucinated prices | Error rate |
| No new demand | No GOV lift |
| Cost per query | n/a |
| Copyable | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Already done. |
| CFO | No incremental revenue. |
| Product | Nice UX. |
| Instamart ops | n/a |
| Restaurant partner | n/a |
| Student | Use the app. |
| Campus admin | n/a |
| Engineering | Easy with MCP. |
| Judge | "MCP is not differentiation." |
| Rival team | Every rival has an agent. |

**Originality:** Already exists. 30-second dismissal: "Swiggy is already in ChatGPT and Claude." Best response: Use the agent as the interface of the recommended idea, not the pitch.

### Split It

*HTML 'keep shares'* · **Feature** · verdict **Kill** · evidence confidence High · score 42/100 (±4)

**Concept.** Itemised shares, payment links and a ledger.

**Fatal flaw.** UPI and Splitwise solve it for free; no revenue.

**Problem reality.** Chasing money after group orders: real but solved.

**Value proposition.** Minutes.

**Swiggy's right to win.** None.

**Business viability.** None.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Already solved | Low use |
| Payment links ignored | Settlement |
| No revenue | n/a |
| Disputes | n/a |
| Copyable | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Feature. |
| CFO | No revenue. |
| Product | Fine. |
| Instamart ops | n/a |
| Restaurant partner | n/a |
| Student | Splitwise. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | "Exists in five rivals." |
| Rival team | Commodity. |

**Originality:** Already exists. 30-second dismissal: "Splitwise." Best response: None.

### Gate drop points

*New: overlooked opportunity* · **Infrastructure** · verdict **Defer** · evidence confidence Low · score 42/100 (±10)

**Concept.** Staffed or locker drop points at hostel gates for food and Instamart.

**Problem reality.** Riders cannot enter many campuses; students walk to the gate and wait.

**Value proposition.** Minutes per order; safety.

**Swiggy's right to win.** Ops; admin access is the moat.

**Business viability.** Cost centre unless it lowers delivery time cost.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Admin refuses | Approvals |
| Lockers unused | Utilisation |
| Theft | Complaints |
| Capex | Payback |
| Copyable | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Ops. |
| CFO | Capex. |
| Product | Good UX. |
| Instamart ops | Possible for IM. |
| Restaurant partner | n/a |
| Student | Wants it. |
| Campus admin | Control and safety. |
| Engineering | No MCP surface. |
| Judge | Nightingale, Mindforge, CampusRun pitched variants. |
| Rival team | Crowded. |

**Originality:** Exists in prior entries. 30-second dismissal: "Student runners and campus hubs were pitched in 2025." Best response: None.

### Internship relocation

*New: overlooked opportunity* · **Distribution** · verdict **Kill** · evidence confidence Low · score 41/100 (±10)

**Concept.** Starter bundle for students moving to a new city for internships.

**Problem reality.** Two-month moves; real but brief and not campus-based.

**Value proposition.** Convenience.

**Swiggy's right to win.** Weak.

**Business viability.** Small.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Too seasonal | n/a |
| Hard to target | n/a |
| Low basket | n/a |
| No retention | n/a |
| Off-brief | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Niche. |
| CFO | Small. |
| Product | Seasonal. |
| Instamart ops | n/a |
| Restaurant partner | n/a |
| Student | Useful once. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | Weak campus link. |
| Rival team | Ignorable. |

**Originality:** Unverified novelty. 30-second dismissal: "Not a campus problem." Best response: None.

### Bill-to-College hospitality

*New: overlooked opportunity (no discount, no group, no AI)* · **Product** · verdict **Validate** · evidence confidence Low · score 54/100 (±10)

**Concept.** Institutional accounts so departments and placement cells order recruiter meals, seminar lunches and guest refreshments on a college invoice.

**Problem reality.** Departments buy hospitality through quotes and petty cash; placement weeks need reliable meals for recruiters. Not a student pain directly.

**Value proposition.** Procurement time; compliance.

**Swiggy's right to win.** Swiggy for Work already has Bill-to-Company; extend to colleges.

**Business viability.** Unsubsidised B2B GOV; procurement rules may require tenders.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Tender rules | Procurement refusals |
| Low volume | Orders per account |
| Slow sales cycle | Months to first order |
| Off-brief (not students) | Judge feedback |
| Caterer incumbency | Win rate |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Natural B2B extension. |
| CFO | Clean economics. |
| Product | Not student-facing. |
| Instamart ops | n/a |
| Restaurant partner | Good daytime orders. |
| Student | Indifferent. |
| Campus admin | Positive if compliant. |
| Engineering | Same Food MCP path. |
| Judge | Off-brief risk. |
| Rival team | Few would pitch it. |

**Originality:** Exists in an adjacent product. 30-second dismissal: "That's Swiggy for Work." Best response: Treat as the scale-up path of Society Orders, not a separate pitch.

### Rewards, Streaks and Table Credits

*HTML 'defer'* · **Distribution** · verdict **Kill** · evidence confidence High · score 39/100 (±4)

**Concept.** Squads earn Dineout credit for off-peak bookings.

**Fatal flaw.** Student Rewards (2025) and Campus Streaks (4,800 campuses, Sep 2025) already exist; all value is subsidy.

**Problem reality.** None new.

**Value proposition.** Subsidy.

**Swiggy's right to win.** Exists.

**Business viability.** Pure discount spend.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| Subsidy-driven | Retention after credit ends |
| Abuse | Fake squads |
| Exists | n/a |
| Cost | n/a |
| No differentiation | n/a |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Exists. |
| CFO | Pure cost. |
| Product | Short-lived lift. |
| Instamart ops | n/a |
| Restaurant partner | Who funds it? |
| Student | Takes the credit, leaves. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | "Campus Streaks." |
| Rival team | Everyone pitches loyalty. |

**Originality:** Already exists. 30-second dismissal: "Campus Streaks and Student Rewards." Best response: None.

### Hostel Pantry

*HTML secondary* · **Feature** · verdict **Kill** · evidence confidence Medium · score 37/100 (±7)

**Concept.** Shared room-essentials list with weekly refill suggestions.

**Fatal flaw.** Manual inventory decays within weeks; offline buys make it wrong; 'your go-to items' already handles reorder.

**Problem reality.** Running out of shared items; low pain.

**Value proposition.** Minutes.

**Swiggy's right to win.** Reorder already exists.

**Business viability.** Small.

**Pre-mortem: why it was shut down six months after launch**

| Failure | Earliest warning signal |
|---|---|
| List goes stale | Edits per week fall |
| Offline purchases | Mismatch |
| Roommate turnover | Semester churn |
| Unequal consumption | Disputes |
| Notification fatigue | Opt-outs |

**Adversarial panel (analytical perspectives, not interviews)**

| Perspective | Strongest objection / evidence needed |
|---|---|
| CEO | Feature. |
| CFO | Small. |
| Product | Novelty. |
| Instamart ops | n/a |
| Restaurant partner | n/a |
| Student | Won't maintain it. |
| Campus admin | n/a |
| Engineering | Easy. |
| Judge | "Shared shopping list." |
| Rival team | Commodity. |

**Originality:** Exists in an adjacent product. 30-second dismissal: "Any shared list app." Best response: None.


---

## Appendix B. Raw scores (provisional 70/30 rubric)

| # | Idea | Type | Verdict | Confidence | Problem severity and frequency /12 | Evidence of demand /12 | Incremental business impact /15 | Unit economics /12 | Differentiation and strategic advantage /10 | Scalability and operational feasibility /9 | Demonstrability of core value /10 | Technical feasibility /8 | User experience /6 | Ability to validate in time /6 | Total /100 | Range |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Society Orders on idle kitchens | Product | **Build** | Medium | 8 | 6 | 8 | 8 | 7 | 6 | 8 | 7 | 5 | 5 | **68** | 61-75 |
| 2 | Events Society Orders (as proposed) | Product | **Pivot** | Medium | 8 | 6 | 7 | 6 | 6 | 6 | 7 | 7 | 5 | 5 | **63** | 56-70 |
| 3 | Last Call | Product | **Validate** | Low | 6 | 4 | 8 | 9 | 6 | 6 | 7 | 5 | 5 | 4 | **60** | 50-70 |
| 4 | Bill-to-College hospitality | Product | **Validate** | Low | 6 | 3 | 7 | 7 | 6 | 5 | 6 | 6 | 5 | 3 | **54** | 44-64 |
| 5 | Dineout Campus Hours | Product | **Pivot** | Medium | 6 | 5 | 4 | 3 | 2 | 5 | 8 | 8 | 5 | 6 | **52** | 45-59 |
| 6 | Freshers' move-in kit | Distribution | **Validate** | Low | 6 | 3 | 6 | 5 | 6 | 5 | 6 | 7 | 5 | 3 | **52** | 42-62 |
| 7 | Campus Batching | Infrastructure | **Defer** | Low | 7 | 5 | 9 | 8 | 2 | 5 | 4 | 3 | 4 | 2 | **49** | 39-59 |
| 8 | Mess-off nights | Feature | **Kill** | Low | 6 | 4 | 4 | 4 | 2 | 6 | 6 | 7 | 5 | 4 | **48** | 38-58 |
| 9 | Squad Cart (shared Instamart cart) | Feature | **Kill** | High | 5 | 3 | 3 | 3 | 2 | 7 | 7 | 6 | 5 | 5 | **46** | 42-50 |
| 10 | Instamart Bulk Buy | Feature | **Kill** | High | 4 | 2 | 2 | 2 | 4 | 6 | 6 | 8 | 4 | 6 | **44** | 40-48 |
| 11 | Month End Stretch | Feature | **Kill** | Medium | 6 | 3 | 2 | 3 | 1 | 6 | 6 | 7 | 5 | 5 | **44** | 37-51 |
| 12 | AI Ordering Agent | Infrastructure | **Kill** | High | 3 | 2 | 3 | 3 | 1 | 7 | 7 | 7 | 6 | 4 | **43** | 39-47 |
| 13 | Split It | Feature | **Kill** | High | 5 | 4 | 1 | 2 | 1 | 7 | 6 | 6 | 5 | 5 | **42** | 38-46 |
| 14 | Gate drop points | Infrastructure | **Defer** | Low | 7 | 4 | 6 | 5 | 2 | 4 | 4 | 3 | 4 | 3 | **42** | 32-52 |
| 15 | Internship relocation | Distribution | **Kill** | Low | 4 | 2 | 4 | 4 | 5 | 5 | 5 | 6 | 4 | 2 | **41** | 31-51 |
| 16 | Rewards, Streaks and Table Credits | Distribution | **Kill** | High | 3 | 3 | 3 | 2 | 0 | 8 | 5 | 6 | 5 | 4 | **39** | 35-43 |
| 17 | Hostel Pantry | Feature | **Kill** | Medium | 4 | 2 | 3 | 3 | 3 | 4 | 5 | 6 | 4 | 3 | **37** | 30-44 |

Uncertainty range = total ± band from evidence confidence (High 4, Medium 7, Low 10). Re-rank under other weights in the dashboard.
