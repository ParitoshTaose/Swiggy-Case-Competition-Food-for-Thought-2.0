# Campus validation plan

Written 20 December 2026 for the 22 December submission. Nothing in this plan has been run yet.

The competition requires at least one campus validation (survey, interviews, observation, small experiment or concept test). This plan gives you the cheapest tests that could **disprove** each of the top three ideas. You can start tonight.

**Ground rules**

- **Evidence ranking:** collect behaviour first (receipts, past orders, timetables, real quotes, counts), then real choices at real prices. Stated enthusiasm comes last. Never ask "Would you use this?".
- **Reporting:** report the true sample size, including people who refused or did not reply. Say "n = 9 societies", not "societies say".
- **Consent:** get verbal consent before collecting anything. Do not record names, phone numbers or student IDs in the shared sheet; use codes (S1, O1, R1). Black out personal details on receipt photos.
- **Quotes and photos:** quote people verbatim and only with permission. Do not put photos of people in the deck.
- **Do not place real orders or bookings to "test"** (repository rule). Restaurant quotes are requests for prices, not orders.
- **Swiggy MCP:** read-only calls only, spaced out. We hit rate limits on 20 Dec.

---

## Timeline (team of 3-4)

| When | Person A | Person B | Person C (and D) |
|---|---|---|---|
| **Tonight, 3 h** (20 Dec) | **Test 1a:** get the society list; message 10-12 organisers for receipts | **Test 1b:** phone 5 restaurants for 60-meal quotes; log caterer contacts from receipts | **Test 3a:** collect 20 timetables. **Test 1c:** run the Swiggy menu pricing once the rate limit clears |
| **Tomorrow morning** (21 Dec) | Short interviews with the organisers who replied (15 min each) | Call back restaurants that didn't answer; ask 1-2 caterers for a matching quote | **Test 3b:** pull Dineout slots for venues within 2 km |
| **Tomorrow evening** | **Decision meeting** (below); start building the winner | **Test 2:** bakery closing counts, night 1 (only if Last Call is still alive) | Build prototype |
| **22 Dec** | Deck numbers from the evidence sheet | Bakery count, night 2 (if needed) | Record video; submit early |

### Decision rule (tomorrow evening)

1. **Society Orders passes every pass threshold:** build it.
2. **Society Orders hits any kill criterion:** build Last Call if Test 2 night 1 is promising. Otherwise build Society Orders anyway and present the failed threshold honestly as a risk.
3. **Never return to Bulk Buy.** Our 20 Dec Instamart pull already disproved its core saving.

---

## Test 1: Society Orders on idle kitchens (lead idea)

**Hypotheses**

- **H1 (frequency):** active societies hold four or more events with food a year.
- **H2 (pain):** organisers personally front money or wait more than 14 days for reimbursement, and need a GST invoice.
- **H3 (price):** restaurants within 3 km will quote a 60-meal 4 pm delivery within 15% of what societies last paid their caterer.

**Target participants**

| Group | Who | Target number |
|---|---|---|
| Organisers | Event heads and treasurers of student societies, committees and clubs | 8-12 societies |
| Restaurants | Restaurants within 3 km of campus | 5 |
| Caterers | The caterers named on the receipts | 1-2 |

**Recruitment**

- **Organisers:** get the student council's list of societies and their heads. Message heads directly. Ask for "the bill from your last event that had food". Offer to black out names.
- **Restaurants:** choose from the team's Swiggy Food search results near NMIMS: one thali or North Indian place, one South Indian, one café, one biryani, one "meal box" or cloud kitchen.

**Sample and limitations**

- 8-12 societies on one campus is a convenience sample. Active societies reply more, so frequency will be biased upward.
- 5 quotes show a price range, not a market average.
- Say all of this on the slide.

### 1a. Receipt and behaviour collection (organisers)

**Ask for:** a photo of the bill or invoice from the last event with food, plus the event date and head count.

**Interview script.** About 15 minutes. Past behaviour only; no pitching.

1. "Walk me through the last event your society held where you served food. What was it, when, and how many people ate?"
2. "Who chose the vendor? How did you find them? How many did you contact?"
3. "What did it cost per person? Can I see the bill?"
4. "Who paid the vendor, and how: society account, college, or someone's own money?"
5. "If someone paid personally, how much and how long until they were paid back? What did they have to submit?"
6. "Did the college or society need a GST invoice or quotation? What happened if you didn't have one?"
7. "Did the head count change after you ordered? What happened to the food or the cost?"
8. "Who approved the spend, and how long did that take?"
9. "How many events with food did your society hold last semester? Which ones?" Ask them to check their calendar or group chat.
10. "What, if anything, went wrong with the food at any of those events?"
11. "Have you ever ordered event food on Swiggy or Zomato? What happened?"

Do **not** describe the product until the end. If you do, record only reactions that come with a commitment, for example "Send it to me for our 9 Jan workshop".

**Evidence to capture.** One row per society in `evidence_society.csv`:

```
society_code,events_with_food_last_sem,last_event_date,heads,per_head_paid,vendor_type(caterer/canteen/restaurant/app),payment_method,who_paid(personal/society/college),personal_float_inr,reimbursement_days,gst_invoice_required(Y/N/unknown),approval_steps,headcount_change_pct,receipt_photo(Y/N),notes_verbatim
```

### 1b. Restaurant quotes (requests for a price only)

**Phone script**

> "Hi, I'm organising a student event at NMIMS. I'm asking for a price, not placing an order yet. Could you deliver 60 meals, 45 veg and 15 non-veg, at 4:30 pm on a weekday? What would you charge per head, including packaging and delivery? Would the price be different at 4 pm than at lunch? How much notice do you need? Can you give a GST invoice in the society's name? Do you take bulk orders through Swiggy or only directly?"

**Evidence to capture.** One row per restaurant in `evidence_quotes.csv`:

```
restaurant_code,distance_km,per_head_quote,includes_delivery(Y/N),offpeak_discount_offered(Y/N/amount),min_notice_hours,gst_invoice(Y/N),via_swiggy_possible(Y/N/unknown),max_meals_at_4pm,notes_verbatim
```

Ask one or two caterers from the receipts the same question for a like-for-like comparison.

### 1c. Price the same order from live Swiggy menus (read-only MCP)

Run these once the rate limit clears, at least 10 seconds apart:

```bash
ADDR=d4oqcp356qneac9jp280__ASN95ARXZpwJLgjQrahNrZ
python3 swiggy-mcp/swiggy.py call food search_menu '{"addressId":"'$ADDR'","query":"veg thali"}' --save so-thali
python3 swiggy-mcp/swiggy.py call food search_menu '{"addressId":"'$ADDR'","query":"meal box"}' --save so-mealbox
python3 swiggy-mcp/swiggy.py call food get_restaurant_menu '{"addressId":"'$ADDR'","restaurantId":"<id>"}' --save so-menu-<id>
```

Record the cheapest complete meal per restaurant: rice or roti, a main and a side. Never call `update_food_cart` or `place_food_order`.

### Success metrics and decision thresholds

| Metric | Pass | Kill |
|---|---|---|
| Median food events per society per year (last semester × 2) | ≥ 4 | < 2 |
| Restaurant quote vs caterer per head (median gap) | ≤ +15% | > +25% |
| Organisers who fronted money **or** waited more than 14 days | ≥ 50% | < 20% |
| GST invoice or quotation required for reimbursement | ≥ 50% of societies | Not required anywhere, **and** nobody fronts money |
| Restaurants willing to quote an off-peak price | ≥ 2 of 5 | 0 of 5 |
| College finance accepts a platform invoice (ask 1-2 faculty coordinators) | Yes or "with conditions" | Explicit no |

**Time and cost:** about 3 hours tonight plus 2 hours tomorrow. ₹0.

**Use in the deck:** these figures become the "Campus Insight" slide and the "Business Impact" inputs. They replace the ASSUMPTION rows `societies`, `events`, `heads`, `price` and `capture` in `swiggy-economics.csv`. Rerun:

```bash
python3 "Claude Code Review/scripts/economics_model.py" --from-csv "Claude Code Review/swiggy-economics.csv"
```

---

## Test 2: Last Call (backup idea)

**Hypotheses**

- **H1 (supply):** bakeries and cafés within 1.5 km have three or more sellable items left at closing on most nights.
- **H2 (merchant):** at least two would list them at about 50% off for pickup.
- **H3 (demand):** when students choose among real options at real prices, a meaningful share picks a surplus bag.

**Target participants**

| Group | Who | Target number |
|---|---|---|
| Venues | Bakeries and cafés within 1.5 km, from the team's Dineout pull and a walk | 6 |
| Students | Students near the hostel or gate between 8:30 and 10 pm | 20 |

**Sample and limitations**

- 2-3 nights of counts.
- The waste a merchant reports and the waste they actually throw away can differ.
- A choice task is not a purchase.

### 2a. Closing-time observation and merchant questions

**Visit:** 15 minutes before closing, on two different nights.

**Ask**

1. "What usually happens to items that don't sell by closing?"
2. "Roughly how many items were left last night, and the night before?"
3. "Do you already sell leftovers off cheaply or give them to staff?"
4. "How long are these items safe to sell after closing?"
5. "If students could prepay through Swiggy Dineout and collect a bag at closing, what would stop you listing?"

**Observe:** with permission, count the visible unsold items at closing.

**Evidence to capture.** One row per venue per night in `evidence_lastcall.csv`:

```
venue_code,distance_km,night,items_left_count,items_safe_to_hold(Y/N/hours),current_practice(discard/staff/discount/donate),would_list(Y/N/conditions),notes_verbatim
```

### 2b. Choice task with real prices

**Show a card with three real options for tonight's dinner:**

| Option | What | Price | Distance |
|---|---|---|---|
| A | Mess or canteen meal | actual price | 0 km |
| B | A Toing or 99 Store meal delivered to the gate | real price from the app | 0 km |
| C | Surplus bag from [real bakery] | 50% of the counted shelf value | actual distance; pickup by 9:30 pm |

**Ask:** "Which would you pick tonight, and why?"

Record the choice and the reason. The task is not leading: there is no description of a product, only options.

### Success metrics and decision thresholds

| Metric | Pass | Kill |
|---|---|---|
| Venues with ≥ 3 sellable items on both nights | ≥ 3 | < 2 |
| Venues willing to list | ≥ 2 | 0 |
| Students choosing option C | ≥ 25% of n | < 10% |
| Safe holding time after closing | ≥ 1 hour | Not safe to hold |

**Time and cost:** two evenings of about 1.5 hours each. Up to ₹300 for buying one bag to check what is in it.

---

## Test 3: Dineout Campus Hours (check before killing outright)

Run this only if the team still wants to argue for Campus Hours. It is the fastest test, because the MCP slots call is live data.

**Hypotheses**

- **H1:** at least 40% of students are free in the 3-5 pm window at least twice a week.
- **H2:** at least 3 suitable venues are within 1.5 km.
- **H3:** fewer than 30% of likely users already eat out at those venues at full price. Above that, the ₹199 offer mostly cannibalises existing spend.

**Target participants:** 20 students from different years and programmes (timetables), and 15 of them for a short behaviour interview.

**Recruitment:** class WhatsApp groups. Ask for a screenshot of the weekly timetable.

**Sample and limitations:** a convenience sample. Timetables vary by programme.

### 3a. Timetable mapping

Count weekdays with no class between 3 and 5 pm for each student. Record this in `evidence_timetables.csv`:

```
student_code,programme,year,free_3to5_days_per_week
```

### 3b. Live slot pull (read-only)

For up to 5 venues within 2 km, pull live slots, one call at a time:

```bash
python3 swiggy-mcp/swiggy.py call dineout search_restaurants_dineout '{"latitude":19.1035,"longitude":72.8371,"query":"cafe"}' --save ch-search
python3 swiggy-mcp/swiggy.py call dineout get_available_slots '{"restaurantId":"<id>","date":"2026-12-23","latitude":19.1035,"longitude":72.8371}' --save ch-slots-<id>
```

Record:

- slot availability between 3 and 5 pm
- any existing deals or Steal Deals
- distance

### 3c. Past-behaviour interview (5 minutes)

1. "When did you last eat at a café or restaurant near campus with friends? Where, what time, how many of you?"
2. "Roughly what did you each pay?"
3. "How did you get there, and how long did it take?"
4. "Did you use any offer or app? Which?"
5. "In the last month, how many times did you eat out near campus?"

### Success metrics and decision thresholds

| Metric | Pass | Kill |
|---|---|---|
| Students free 3-5 pm at least twice a week | ≥ 40% | < 20% |
| Suitable venues within 1.5 km with 3-5 pm slots | ≥ 3 | ≤ 1 |
| Share already eating out at these venues at full price monthly | < 30% | > 40% (cannibalisation makes Swiggy's take negative above about 37%) |

**Time and cost:** about 3 hours. ₹0.

---

## Optional (20 minutes): confirm the Bulk Buy kill with real behaviour

Ask 10 hostel students to open their own Swiggy Instamart order history, without sharing it, and tell you:

- how many of their last three orders were shared with a roommate
- whether any of those orders included a multipack bought to split

**What it shows:** if most already share one cart, pooling adds nothing and the counterfactual of four separate orders is wrong. This supports the "why we dropped our first idea" line in the deck. It is a strong signal of rigour, but optional.

---

## What to put on the slides

- **Every number with its n and its method:** "n = 9 societies, receipts" or "5 phone quotes, 20-21 Dec".
- **Failures as well as passes.** Judges reward rigour.
- **Simulated prototype steps labelled as simulated.**
- **Never** present our 20 Dec Instamart snapshot as a market dataset. It is one dark store at one time, pulled for a stated purpose.
