# Campus Bulk: team brief

Swiggy Food for Thought 2.0 · 21 December 2026 · **Submission is due tomorrow, 22 December** [R]

**Campus Bulk lets a student society order 30–150 meals without a student advancing the money.** A participating college pays through Swiggy from society funds. The kitchen gets one planned order during a quiet afternoon slot.

**Final design decision.** Faculty approves a bounded quote. Accounts then confirms the exact final spend. A changed order clears that confirmation. No confirmation means no order. The prototype simulates both roles. The proposed two-campus pilot must verify direct payment and invoice acceptance before bookings. See the [five-slide case](../submission/Campus-Bulk.html).

**Evidence so far: a survey of 93 people** at NMIMS Mumbai (45), SIBM Pune (25) and NMIMS Navi Mumbai (23), across 41 college and committee pairs. [S]

- **Payment is the main pain:** 63 of 93 (68%) paid personally or waited over 14 days for money.
- **Demand repeats:** the median is 7 events a year, and 78 of 93 (84%) reported 4 or more.
- **The size fits:** 67 of 93 (72%) reported 30 to 150 people.
- **Most ordering is offline:** 74 of 93 (80%) mainly use a caterer, canteen or restaurant directly.
- **Interest is high:** 71 of 93 (76%) said they are likely or very likely to use it. That is stated interest, not orders.

Say "of the 93 people we asked", not "students": we did not record roles or how people were chosen. **Still untested:** restaurant prices, quiet-hours capacity and whether colleges accept a platform invoice. Assumed values are in `assumptions.md`.

Separately, a team member with senior roles in several UG and PG clubs reports that good quotes for 30 to 150 people are hard to get, and that a soft-copy bill from a firm like Swiggy is easier to get approved. [T]

*Sources: [F] [original idea](concept/campus-bulk.html), [R] `food-for-thought-research.md`, [B] `../builder.md`, [C] and [G] the Claude Code and Gemini review folders in `../archive/`, [S] team survey, results in `survey-findings.md`, [T] team member's first-hand experience, 21 December, [M] Swiggy menus saved in `../swiggy-mcp/data/menu-*.json`, 21 December. "Assumed" marks a choice made in this brief that the team can change.*

## Step 1: The idea

An organiser describes the event once. Swiggy shows only kitchens that can handle it, with an all-in price. A faculty coordinator approves from a link. The food arrives in one drop, and the order closes with a bill in the society's name. [F]

**Why the price could work:** from about 3 to 6 pm, many restaurants are staffed but quiet. An extra order then may only need to cover ingredients, packaging, some labour and the platform fee. A kitchen might therefore offer a lower bulk price without Swiggy funding a discount. Restaurant quotes will tell us whether that is true. [F]

## Step 2: The brief

**Problem.** Organisers often pay from their own pocket and wait to be repaid. They also struggle to find affordable vendors, handle head-count changes and get a valid invoice.

| Top challenges reported [S] | Out of 93 |
|---|---|
| Paying from personal funds | 60 (65%) |
| Delayed reimbursement | 56 (60%) |
| Finding affordable vendors | 52 (56%) |
| Last-minute head-count changes | 48 (52%) |
| Getting a valid invoice | 45 (48%) |

**A GST invoice is a core need:** 59 of 93 (63%) say it is mandatory, and another 15 need one above a certain spend. [S]

| Who | What they need |
|---|---|
| **Organiser** (treasurer or event head), our main user | Food within budget, no personal spending, a bill the college accepts |
| **Approver** (faculty coordinator or accounts) | A clear quote and acceptable billing documents |
| **Restaurant** | Predictable bulk orders in quiet hours at a price that still pays |
| **Swiggy** | New orders that make money without a subsidy |

**What we are solving:** the organiser's cash burden, the paperwork, reliability, and unused kitchen time. [F]

**Why it is different.** Delivery and checkout for large orders already exist. The new part is the campus workflow: budget, capacity check, approval and society billing. The real competitor is the local caterer or canteen. [F]

## Step 3: The direction

**Approach:** show one event from start to finish, for one organiser, with one kitchen per order. [F]

| Step | What happens |
|---|---|
| 1. Plan | Organiser enters date, time, venue, head count, veg split and budget per head |
| 2. Match | Unsuitable kitchens are removed with a reason; 2 to 3 options remain |
| 3. Approve | Approver accepts or rejects from a link |
| 4. Lock | Update the count until 24 hours before delivery. Accounts must confirm funds for the final quote before locking |
| 5. Deliver | One scheduled drop with a status timeline |
| 6. Close | Invoice preview, clearly marked "not a tax invoice" |

A small restaurant panel sets time slots, capacity, notice, diet options and bulk price. Kitchens that qualify are ranked by price (40%), reliability (25%), distance (20%) and spare capacity (15%). These weights are untested. [F]

**In scope:** societies, clubs and fests; the organiser and approver journey; the restaurant panel; single-kitchen matching; read-only Swiggy menu data. [F]

**Out of scope:** real orders, payments or tax invoices; college credit; several kitchens per order; live GPS; Dineout and Instamart; AI as the main pitch. [F]

### Demo settings (assumed unless marked confirmed)

| Setting | Value | Basis |
|---|---|---|
| Campus | NMIMS, Vile Parle West | Confirmed by the team [T] |
| Event | 65 people at 4:30 pm, 15 of them veg | [F], confirmed [T]. 51 to 75 people and 3 to 6 pm were the most common answers [S]. The survey did not ask about veg split |
| Budget | ₹165 per head, all-in | Survey median [S], within the ₹150 to ₹170 range [T]. 41 of 93 spend less, so include a cheaper snack option. Not a restaurant quote |
| Kitchen range | 3 km | Earlier validation plan [C] |
| Capacity buffer | 10% above head count | [F] asks for a buffer but gives no number |
| Approval | Covers the per-head price and up to 10% more people | Lets the demo go from 65 to 70 without a second approval |

## What Swiggy MCP can really do

| Part of the flow | Status |
|---|---|
| Nearby restaurants, rating, distance, open or closed | **Real.** `search_restaurants`; biryani and thali searches are saved in `../swiggy-mcp/data/` |
| Dishes, menu prices, veg label | **Real.** `get_restaurant_menu`; first page of 3 menus saved [M] |
| Spare capacity, bulk price, notice period | **Simulated.** Swiggy MCP does not provide these |
| All-in price | **Simulated.** Menu prices leave out the final bill, and we will not touch the cart |
| Reliability | **Show "new".** A star rating is not an on-time record |
| Approval, society payment, invoice | **Mocked.** There is no MCP tool for these |
| Scheduled bulk delivery and tracking | **Mocked.** Food has no scheduled delivery, and builder orders are capped at ₹1,000 [B] |

At ₹165 a head, 65 meals cost ₹10,725, far above that cap. The demo must never place an order.

**Demo data:** a small hand-written set, labelled "simulated" on screen: one event, five made-up kitchens, one head-count change, one approval, one delivery timeline and one invoice preview. This replaces the generator-discriminator step. Use made-up kitchen names for simulated prices and capacity (confirmed) [T].

**Timing:** 3 to 6 pm is where we start, not the whole market. 45 of 93 (48%) want delivery then. [S]

### Real menu prices near NMIMS [M]

Listed prices before delivery, taxes and fees. They are not bulk quotes.

| Restaurant | Distance | Example | Listed price per head |
|---|---|---|---|
| Dabba Garam (veg items on the saved page) | 3 km | Pack of 5 small thalis, ₹849 | about ₹170 |
| BOX8 | 1.3 km | Any 2 comfort meals, ₹359 | about ₹180 |
| BOX8 | 1.3 km | Chicken dum biryani thali | ₹329 |
| Nothing But Chicken | 0.9 km | Chicken shawarma roll | ₹159 |
| Nothing But Chicken | 0.9 km | Boneless chicken dum biryani | ₹360 |

**What this means:** ₹165 is near list price for a simple veg meal or a roll. A full chicken meal at about ₹330 to ₹360 would need roughly half off before fees, so the demo menu should be a simple meal or snack box unless a restaurant quotes otherwise.

## How it meets the judging criteria

The business case is 70% and the prototype 30%. [R]

| What judges need | Our answer | Status |
|---|---|---|
| Campus insight | Paying upfront, slow reimbursement and invoices | **Survey of 93 done [S]; restaurant and faculty input missing** |
| Solution and user journey | The six steps above | Ready |
| Business impact | New orders that now go to caterers | **Weak: modelled only** |
| Execution plan | Hand-run pilot at 2 to 3 campuses, then about 10 if it works [F] | Drafted |
| Prototype and MCP use | Real restaurant and menu data in the Match step | Search and menu data saved |

**The numbers are a risk.** The team's base case loses about ₹11,000 per campus a year. It needs about 52 orders per campus to break even but expects about 22. [C] Present these as model outputs and show how self-serve sign-up would lower the cost.

## What would change the plan

These thresholds come from [F].

| Check | Go ahead | Stop or change | Result so far |
|---|---|---|---|
| Food events per society each year | 4 or more | Under 2: switch ideas | **Pass:** median 7 [S] |
| Organisers who paid upfront or waited over 14 days | 50% or more | Under 20%: rethink the value | **Pass:** 63 of 93 (68%) [S] |
| Restaurant quote compared with the last caterer | Up to 15% higher | Over 25% higher: drop the quiet-hours price claim | Not tested. Assumed ₹157 all-in, about 10% above a ₹143 caterer price (`assumptions.md`) |
| Restaurants (of 5) offering a quiet-hours price | 2 or more | None: drop that claim | Not tested. Assumed 15% off, 80 meals a slot, 24 hours' notice (`assumptions.md`) |
| College accepts a platform invoice | Yes, or with conditions | No: do not promise society billing | Not tested. Assumed yes, with conditions (`assumptions.md`) |

## Before submitting

- Get quotes from up to 5 restaurants and speak to one finance or faculty contact. Report the true number who answered.
- The survey source is accepted. Keep the workbook private because it contains names.
- Confirm the team has 2 to 4 members from one college [R], all registered for Swiggy Student Rewards [C].
- Export the HTML deck as a five-page PDF for the official form and record the prototype walkthrough. [R]
- Check claims about existing Swiggy and Zomato products before using them. [F]
- Do not share the prototype or materials publicly without Swiggy's approval. [R]
