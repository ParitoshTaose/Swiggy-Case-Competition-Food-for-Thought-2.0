# Swiggy Food for Thought 2.0 — Executable Campus Validation Plan (Dec 20–22, 2026)

**Purpose:** Run the fastest, cheapest, most decisive behavioural experiments capable of **disproving** the central assumptions behind our Top 3 contenders before writing a single line of final prototype code.  
**Core Rule:** **Zero leading questions** (never ask *"Would you use an app that..."* or *"Do you like this idea?"*). Measure **observed past behaviour, real receipts, actual order histories, real invoices, actual timetables, and live micro-commitments**. Never fabricate participants, quotes, or responses; report exact actual sample sizes (`n`) and limitations in the submission deck.

---

## Rapid Decision Timeline (56 Hours Remaining)

| Window | Owner Split (2–4 Team Members) | Concrete Deliverable | Hard Gate |
|---|---|---|---|
| **20 Dec · 4:00 – 7:00 PM (Next 3 Hours)** | **Pair A:** Experiment 1 (`Swiggy Care Wallet` — 15 student order audits + 10–12 parent calls)<br>**Pair B:** Experiment 2 (`Swiggy Campus Bulk` — 6–10 club treasurer invoice audits + 3 local caterer/restaurant quotes) | Raw evidence log: redacted order-split tallies, parent call outcomes, real club catering invoices | **7:00 PM BINDING GO/NO-GO:** Lock #1 build choice (`Care Wallet` vs `Campus Bulk`). Only run Experiment 3 (`Dineout Campus Hours`) if *both* fail! |
| **20 Dec · 7:30 – 10:00 PM** | **Full Team:** Synthesize primary data into Slide 1 & Slide 4 numbers; wireframe chosen MVP | Final 5-slide outline + locked MCP data contract | Confirm all numbers reconcile with `swiggy-economics.csv` |
| **21 Dec · 9:00 AM – 6:00 PM** | **Build Lead:** Web app prototype wired to live read-only Swiggy MCP + cached fallback<br>**Research Lead:** Run 5 live think-aloud usability tests on campus with real students/treasurers | Working demo + 5 recorded usability friction points | Fix top 2 UX confusions; verify MCP rate-limit caching |
| **21 Dec · 6:00 – 10:00 PM** | **Full Team:** Finalize 5-slide PDF deck (70% weight) | Draft PDF checked for arithmetic & citations | Every chart clearly labels `[Observed n=X]`, `[Verified]`, or `[Model]` |
| **22 Dec · 9:00 AM – 5:00 PM** | Record 60–90s demo video (clearly labeling any simulated checkout steps), cross-check submission portal cutoff, export PDF, submit early | Final PDF + Video submitted | Confirm team name & leader email match registration |

---

## Experiment 1: `Swiggy Care Wallet` (Parent-Funded Weekly-Drip Allowance & Exam Care Packs)

### 1.1 Central Falsifiable Hypothesis
> Outstation hostel/PG students experience measurable Week 3–4 food-spend drop-off and split ≥40% of their online food/grocery spend across Zomato/Blinkit/Zepto; **AND** a meaningful share of parents + students will opt into a **privacy-shielded** weekly-drip Swiggy Money allowance or one-tap Exam Care Pack over plain UPI.

### 1.2 Target Participants, Recruitment & Sample Size
- **Side A (Students):** **15–20 outstation hostel/PG students** (not living with parents) who order food or groceries ≥2×/week. Recruit via hostel corridors, mess queues, and library study rooms (avoid recruiting only close friends to reduce courtesy bias).
- **Side B (Parents):** **10–12 parents** of outstation college students (recruit via team members' non-immediate extended network, alumni/senior student parents, or asking interviewed students to dial their parent for a 3-minute speakerphone check).
- **Explicit Sample Limitations to Disclose in Deck:** Single-campus urban/semi-urban convenience sample (`n=15–20` students, `n=10–12` parents); urban private-university pocket money may exceed Tier-2 public college averages; short 3-hour window tests stated commitment + micro-action rather than 90-day retention.

### 1.3 Exact Non-Leading Interview Scripts

**Student Script (5 minutes, face-to-face — open their actual apps with permission):**
1. *"Walk me through the last time your monthly allowance ran low before the month ended. What date was it, and what did you eat for the next 3 days?"*
2. *"Can we look at the last 10 food or quick-commerce orders across your phone (Swiggy, Zomato, Blinkit, Zepto) — just the app name and date, no personal details?"* *(Record exact Swiggy share vs competitor share, and Week 1–2 vs Week 3–4 order count!)*
3. *"How do your parents currently send you money for food/living? Have they ever ordered food or groceries directly to your hostel for you? Tell me about the last time."*
4. *"If your parents offered to add ₹3,000/month into a Swiggy Money balance that unlocks ₹750 every Monday—**where they CANNOT see what items or restaurants you order**, only that the weekly balance unlocked—how would you react vs asking for ₹3,000 straight to your bank UPI?"*
5. **Probing autonomy objection:** *"What would make you immediately say 'no way' to a parent-funded food wallet?"*

**Parent Script (4 minutes, phone call):**
1. *"How do you currently send monthly living/food money to [child's name]? Do you send it once a month or in chunks? Why?"*
2. *"Tell me about the last time you worried about whether [child] was eating properly or running short of money before month-end (for example, during exams or illness). What did you do?"*
3. *"Have you ever tried ordering groceries, fruits, or food on Swiggy/Blinkit to their hostel from home? What happened?"*
4. *"Suppose instead of transferring ₹3,500 once a month to their bank account, you could auto-load ₹3,500 into a Swiggy Money food & grocery allowance that releases ₹875 every Monday (you don't see every burger they buy, so they keep their privacy, and it can only be spent on Swiggy Food & Instamart). Would you switch ₹3,500 of their allowance to that, add ₹1,000 extra on top, or stick strictly to bank UPI? Why?"*

### 1.4 Behavioural Micro-Experiment (Beyond Talk)
- **Test A (Student Real-App Audit):** Tally actual last-10-order app split across all 15 students (`Swiggy Food`, `Instamart`, `Zomato`, `Blinkit`, `Zepto`). This measures **real cannibalisation vs share-shift headroom** without guessing!
- **Test B (Live "Send Care Pack" Fake-Door / WhatsApp Concierge Test):** Show 10 students a realistic 1-screen WhatsApp share card (*"Exam Week Care Pack — ₹499 Instamart fruits/coffee/oats/snacks to my hostel, pay via UPI"*). Ask: *"Would you forward this exact card to your parent right now (or during your next exam week)?"* Count how many actually tap/save or say they'd send a specific SKU mix — and note every objection verbatim.

### 1.5 Success Metrics, Decision Thresholds & Kill Criteria
- **Time Required:** 3 hours (4:00 – 7:00 PM today) · **Estimated Cost:** ₹0.
- **Evidence to Capture:** Anonymized tally sheet of last-10-order app split (`n=15`), Week 1–2 vs Week 3–4 order counts, verbatim student/parent quotes (with consent), exact acceptance counts.
- **GO Threshold:**
  - Observed competitor share (Zomato + Blinkit + Zepto) **≥35%** of students' last 10 orders (proving real share-shift headroom); **AND**
  - **≥50% of students (≥8/15)** accept privacy-shielded weekly-drip or Exam Care Pack top-up without autonomy rejection; **AND**
  - **≥40% of parents (≥4/10)** prefer weekly-drip Swiggy Money or Care Pack top-ups over plain UPI for at least part of monthly food spend.
- **HARD KILL CRITERIA (Pivot immediately to `Swiggy Campus Bulk` at 7:00 PM):**
  - **<35% of students** accept even with Privacy Shield (autonomy rejection is fatal); **OR**
  - **<35% of parents** see any reason to use Swiggy Money over plain UPI; **OR**
  - Observed Swiggy share is already **>80%** (meaning cannibalisation would exceed 80%, breaking unit economics).

---

## Experiment 2: `Swiggy Campus Bulk` (Refined Society & Club Event Orders)

### 2.1 Central Falsifiable Hypothesis
> College societies, technical clubs, and event committees run ≥4 catered events/year spending **≥₹140/person** (₹6,000–₹25,000/order), suffer acute friction with vendor reliability and GST-invoice college reimbursement, and would switch to a self-serve Swiggy Bulk portal even without 30-day offline credit.

### 2.2 Target Participants, Recruitment & Sample Size
- **Target:** **8–10 active club treasurers, general secretaries, or fest hospitality/logistics heads** across diverse societies (tech/coding clubs, cultural committees, placement cell, E-Cell, sports/debate societies).
- **Recruitment:** Direct walk-ins to student activity rooms / club WhatsApp groups on campus today.
- **Limitations:** Single-college procurement rules (reimbursement policies vary across autonomous vs state universities; some campuses mandate empanelled campus caterers only).

### 2.3 Exact Non-Leading Interview Script (6 minutes + Artifact Collection)
1. *"Tell me about the last event your club ordered food or refreshments for (date, headcount, veg/non-veg split)."*
2. *"Can you show me the actual bill, invoice, or WhatsApp vendor quote from that event (we will redact vendor/personal names)?"* *(Record: exact total ₹, headcount, exact ₹/person, whether GST invoice was required, and who paid upfront!)*
3. *"Walk me through how you found that vendor, locked the final headcount, and got reimbursed by college accounts. Where did things go wrong or waste the most time?"*
4. *"How many days after the event did the reimbursement hit the treasurer's bank account? Would your club ever pay upfront via UPI if an instant GST tax invoice in the college's name was generated automatically?"*
5. *"What happened the last time a vendor delivered late, got the veg/non-veg count wrong, or refused a last-minute +10 headcount change?"*

### 2.4 Behavioural Experiment (Live Quote-Off)
- Take **3 real past club event bills** collected today (e.g., 50–80 pax workshop/hackathon meals).
- Build a **real live Swiggy Food / Instamart equivalent menu quote** (using Swiggy MCP + published B2B bulk margin math: restaurant menu bulk-discounted 15% + 12% Swiggy bulk take rate + ₹250 XL Fleet).
- Show the treasurer the side-by-side comparison (*Offline Caterer Bill vs. Swiggy Campus Bulk Quote + GST Invoice + Live XL Tracking*) and ask: *"For your NEXT scheduled event in January, would you let us send this exact Swiggy quote to your faculty advisor / committee WhatsApp group to compare against your usual vendor?"* Count concrete opt-ins (sharing event date + headcount).

### 2.5 Success Metrics, Decision Thresholds & Kill Criteria
- **Time Required:** 3 hours (4:00 – 7:00 PM today) · **Estimated Cost:** ₹0.
- **Evidence to Capture:** 6–10 anonymized past event data rows (date, event type, pax, ₹/pax, payment mode, reimbursement lag, GST required Y/N, photos of redacted receipts/quotes).
- **GO Threshold:**
  - Median observed historical spend **≥₹140/pax** on at least 50% of club/hackathon/placement events; **AND**
  - **≥60% of clubs** report formal GST-invoice reimbursement friction OR vendor reliability failures; **AND**
  - **≥50% of clubs** already pay upfront via UPI/cash and claim reimbursement (meaning Swiggy doesn't need to extend risky 30-day B2B credit!).
- **HARD KILL CRITERIA:**
  - Median historical spend is **<₹120/pax** across nearly all events (Swiggy commissions cannot beat ₹80 local halwais); **OR**
  - **>70% of clubs** are strictly mandated by campus administration to use an exclusive on-campus canteen/empanelled caterer; **OR**
  - **>70% of clubs** require 30-day post-event institutional credit and refuse upfront UPI payment.

---

## Experiment 3: `Dineout Campus Hours` (Backup Only — Run ONLY If Both Exp 1 & Exp 2 Fail)

### 3.1 Central Falsifiable Hypothesis
> Enough restaurants **within 2 km** of campus experience empty afternoon slots (3:00–5:30 PM) and are willing to offer a **fixed ₹199–₹219 menu** on Dineout; **AND** students have ≥90-minute free gaps during those exact hours without prohibitive travel cost.

### 3.2 Target Participants, Recruitment & Sample Size
- **Side A (Students):** **15 students** across 3+ departments/batches (inspecting their **actual printed/PDF weekly class timetable**).
- **Side B (Restaurants):** **5 walk-in casual cafes/restaurants within 1.5–2.0 km** of campus gate (speaking directly to the floor manager or owner between 3:00–5:00 PM — observing actual live table occupancy!).
- **Limitations:** Single urban campus (NMIMS Vile Parle West has denser nearby cafes than remote residential IITs/NITs; passing here still does NOT prove nationwide residential campus scalability).

### 3.3 Exact Non-Leading Interview Scripts
- **Student Timetable Audit (3 min):** *"Can I check your actual Monday–Friday class timetable? Mark every 90+ minute gap between 12 PM and 6 PM. Where did you eat lunch/snacks during your last 3 campus outings, how did you travel there, and how much did each person pay including auto/cab?"*
- **Restaurant Manager Walk-In (4 min, conducted AT 3:30 PM while counting empty tables!):** *"We're studying campus dining near [College]. Right now it's 3:30 PM — roughly what % of your tables are full on weekday afternoons 3–5 PM? If Swiggy Dineout brought prepaid groups of 4+ college students during those exact hours on a restricted 3-item combo menu, what is the lowest per-person price you could profitably offer after a ~7.5% Dineout fee?"*

### 3.4 Behavioural Observation
- Physically count **occupied vs total tables** at all 5 restaurants between 3:30–4:30 PM (hard observed occupancy data!).
- Record exact walking time + Uber/auto fare from campus gate to each venue.

### 3.5 Decision Thresholds & Kill Criteria
- **Time Required:** 2.5 hours · **Estimated Cost:** ₹0 (walking/local transit ≤₹100).
- **GO Threshold:** ≥3 of 5 nearby restaurants (<2 km) have >50% empty tables at 3:30–4:30 PM AND quote a viable fixed menu **≤₹220/person**; AND ≥50% of students have ≥2 weekday 90-min free windows matching those hours.
- **HARD KILL CRITERIA:** <2 of 5 nearby managers willing to price ≤₹220/person, OR observed travel cost >₹40/person round-trip, OR <30% student timetable overlap.

---

## Anti-Bias Fieldwork Checklist (Verify Before Recording Any Finding)

- [ ] Did we inspect **real artifacts** (app order history, UPI split, actual club invoices, real timetables, live empty-table counts) instead of relying on "yes, sounds cool"?
- [ ] Did we record **negative/hostile responses** verbatim? (Judges trust a deck that says *"6 of 15 students rejected parental visibility, which is why we engineered Privacy Shield"* 10× more than a fake *"93% loved our idea!"* survey.)
- [ ] Did we strip all personally identifiable information (names, phone numbers, vendor phone numbers, student IDs) from every screenshot and tally sheet?
- [ ] Are exact sample sizes (`n=X`) and methodology limits explicitly printed on Slide 1 of the submission PDF?
