// Browser port of prototype/logic.py and the state rules in prototype/server.py.
// Money is in whole paise, so totals are exact. State lives in this viewer's browser.

class Bad extends Error {}

// Python's round(): halves go to the even neighbour.
function pyRound(x) {
  const f = Math.floor(x), d = x - f;
  if (Math.abs(d - 0.5) < 1e-9) return f % 2 === 0 ? f : f + 1;
  return Math.round(x);
}
const clone = (v) => JSON.parse(JSON.stringify(v));
const pad = (n) => String(n).padStart(2, "0");
const isoDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
let now = () => new Date();   // replaceable in tests

// ---- logic.py ----
function buffered(heads, pct) { return Math.floor((heads * (100 + pct) + 99) / 100); }

function quote(kitchen, heads, rules) {
  const unit = pyRound(kitchen.bulk_price * 100);
  const total = unit * heads;
  const delivery = Math.min(rules.delivery_fee * 100, Math.floor(total * 100 / (100 + rules.delivery_gst_pct)));
  const delivery_gst = pyRound(delivery * rules.delivery_gst_pct / 100);
  const inclusive = total - delivery - delivery_gst;
  const food = pyRound(inclusive * 100 / (100 + rules.food_gst_pct));
  return { heads, bulk_price: unit, food, food_gst: inclusive - food, delivery, delivery_gst, total, per_head: unit };
}

function eventTime(event) {
  const [y, m, d] = event.date.split("-").map(Number), [h, min] = event.time.split(":").map(Number);
  return new Date(y, m - 1, d, h, min);
}
const fmtNum = (n) => String(n);

function reasonsOut(k, event, rules, at) {
  const out = [], heads = event.heads, need = buffered(heads, rules.buffer_pct);
  if (k.capacity < need) out.push(`Capacity is ${k.capacity} meals; ${need} needed (${heads} people plus ${rules.buffer_pct}%)`);
  if (event.veg && !k.veg) out.push("No veg option");
  if (heads > event.veg && !k.nonveg) out.push("No non-veg option");
  if (!(k.slot_start <= event.time && event.time <= k.slot_end)) out.push(`Slot is ${k.slot_start} to ${k.slot_end}; event is at ${event.time}`);
  const hours = (eventTime(event) - at) / 3600000;
  if (hours < k.notice_hours) out.push(`Needs ${k.notice_hours} hours' notice; the event is ${Math.max(0, Math.trunc(hours))} hours away`);
  if (k.distance_km > rules.range_km) out.push(`${fmtNum(k.distance_km)} km away; the limit is ${rules.range_km} km`);
  const q = quote(k, heads, rules);
  if (q.total > pyRound(event.budget * 100) * heads) out.push(`All-in price is ₹${(q.per_head / 100).toFixed(2)} a head; the budget is ₹${fmtNum(event.budget)}`);
  return out;
}

function match(kitchens, event, rules, at) {
  const ok = [], no = [];
  for (const k of kitchens) {
    const why = reasonsOut(k, event, rules, at);
    (why.length ? no : ok).push({ ...clone(k), quote: quote(k, event.heads, rules), reasons: why });
  }
  ok.sort((a, b) => a.quote.total - b.quote.total || a.distance_km - b.distance_km);
  return [ok, no];
}

// ---- server.py ----
const RULES = SEED.rules;
let S = {};

function reset() {
  const event = clone(SEED.event), today = now();
  let date = new Date(today.getFullYear(), 10, 12);
  const tomorrow = new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1);
  if (date <= tomorrow) date = new Date(today.getFullYear() + 1, 10, 12);
  event.date = isoDate(date);
  S = { event, kitchens: clone(SEED.kitchens), planned: false, chosen: null, quote: null,
        approval: { status: "none" }, funded: false, locked: false, delivered: 0, delayed: false, rating: null };
}

function clearOrder() {
  Object.assign(S, { chosen: null, quote: null, approval: { status: "none" }, funded: false, locked: false, delivered: 0, delayed: false, rating: null });
}

function number(value, low, high, name, whole = true) {
  const n = typeof value === "number" ? value : (typeof value === "string" && value.trim() !== "" ? Number(value) : NaN);
  if (!Number.isFinite(n)) throw new Bad(`${name} must be a number`);
  if (!(low <= n && n <= high) || (whole && n !== Math.trunc(n)))
    throw new Bad(`${name} must be ${whole ? "a whole number " : ""}from ${low} to ${high}`);
  return whole ? n : Math.round(n * 100) / 100;
}

function clock(value, name) {
  if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(String(value))) throw new Bad(`${name} must be a time`);
  return String(value);
}

function deadline() { return new Date(eventTime(S.event) - RULES.cutoff_hours * 3600000); }

const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
function fmtDeadline(d) { // "%d %b, %I:%M %p"
  const h = d.getHours() % 12 || 12;
  return `${pad(d.getDate())} ${MON[d.getMonth()]}, ${pad(h)}:${pad(d.getMinutes())} ${d.getHours() < 12 ? "AM" : "PM"}`;
}
const minutes = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
const hhmm = (m) => { m = ((m % 1440) + 1440) % 1440; return pad(Math.floor(m / 60)) + ":" + pad(m % 60); };

function view() {
  const [ok, no] = match(S.kitchens, S.event, RULES, now());
  const timeline = clone(SEED.timeline);
  let offset = minutes(S.event.time) - minutes("16:30");
  timeline[timeline.length - 1].text = "Delivered at " + S.event.venue;
  timeline.forEach((item, i) => {
    if (S.delayed && i === timeline.length - 1) offset += 15;
    item.time = hhmm(minutes(item.time) + offset);
  });
  return clone({ ...S, late: now() >= deadline(), deadline: fmtDeadline(deadline()), rules: RULES, matches: ok, rejected: no,
    timeline, invoice: SEED.invoice, approver: SEED.approval.approver });
}

function plan(b) {
  if (S.locked) throw new Bad("Start over to plan a new event.");
  const heads = number(b.heads, 30, 150, "Head count");
  const veg = number(b.veg, 0, heads, "Veg meals");
  const budget = number(b.budget, 1, 2000, "Budget", false);
  const at = clock(b.time, "Event time");
  const ds = String(b.date);
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(ds);
  const dt = m && new Date(+m[1], m[2] - 1, +m[3]);
  if (!m || dt.getMonth() !== m[2] - 1 || dt.getDate() !== +m[3]) throw new Bad("Pick a valid date");
  const venue = String(b.venue ?? "").trim().slice(0, 80);
  if (!venue) throw new Bad("Enter a venue");
  const title = String(b.title ?? S.event.title).trim().slice(0, 80);
  if (!title || eventTime({ date: ds, time: at }) <= now()) throw new Bad("Enter an event name and a future date and time.");
  Object.assign(S.event, { title, heads, veg, budget, time: at, date: ds, venue });
  S.planned = true;
  clearOrder();
}

function choose(b) {
  const [ok] = match(S.kitchens, S.event, RULES, now());
  const k = ok.find((k) => k.id === b.id);
  if (S.locked || !S.planned || !k) throw new Bad("That kitchen does not qualify for this event");
  clearOrder();
  // The chosen kitchen is copied, so later panel edits cannot change a quote already sent.
  Object.assign(S, { chosen: k, quote: k.quote, approval: { status: "pending" } });
}

function approve(b) {
  if (S.approval.status !== "pending") throw new Bad("There is no quote waiting for approval");
  if (b.decision === "approve") {
    if (eventTime(S.event) <= now()) throw new Bad("The event has passed.");
    const late = now() >= deadline();
    if (late && !b.exception) throw new Bad("The 24-hour deadline passed. Reload to review the exception.");
    const q = S.quote;
    S.approval = { status: "approved", exception: late, per_head: q.per_head, total: q.total, heads: q.heads };
  } else if (b.decision === "reject") {
    S.approval = { status: "rejected", reason: String(b.reason ?? "").trim().slice(0, 200) || "No reason given" };
  } else throw new Bad("Choose approve or reject");
}

function headcount(b) {
  if (S.approval.status !== "approved" || S.locked) throw new Bad("Head count can change only after approval and before the order is locked");
  const heads = number(b.heads, 30, 150, "Head count");
  const event = { ...S.event, heads, veg: number(b.veg, 0, heads, "Veg meals") };
  const why = reasonsOut(S.chosen, event, RULES, now());
  if (why.length) throw new Bad("This kitchen cannot take the change. " + why.join(". "));
  const q = quote(S.chosen, heads, RULES);
  if (event.heads === S.event.heads && event.veg === S.event.veg) return;
  Object.assign(S, { event, quote: q, funded: false });
  S.approval = { status: "pending", again: "The meal request changed" };
}

function checkDeadline() {
  if (now() >= eventTime(S.event)) throw new Bad("The event has passed.");
  if (now() >= deadline() && !S.approval.exception) {
    Object.assign(S, { funded: false, approval: { status: "pending", again: "The approval expired" } });
    throw new Bad("Approval expired. Reload for faculty review.");
  }
}

function fund(b) {
  if (S.approval.status !== "approved" || S.locked) throw new Bad("Faculty must approve the quote first.");
  checkDeadline();
  if (b.total !== S.quote.total) throw new Bad("The quote changed. Reload and check the final amount.");
  S.funded = true;
}

function lock() {
  if (!S.funded) throw new Bad("Accounts must confirm society funds first.");
  if (S.approval.status !== "approved" || S.locked) throw new Bad("The quote must be approved before it can be locked");
  checkDeadline();
  S.locked = true;
}

function advance(b) {
  if (!S.locked || S.delivered >= SEED.timeline.length) throw new Bad("There is no further delivery update");
  if (S.delivered === SEED.timeline.length - 1 && b.otp !== "4821") throw new Bad("Enter the four-digit demo code to confirm handover.");
  S.delivered += 1;
}

function kitchen(b) {
  const k = S.kitchens.find((k) => k.id === b.id);
  if (!k) throw new Bad("Unknown kitchen");
  const next = { capacity: number(b.capacity, 0, 500, "Capacity"), notice_hours: number(b.notice_hours, 0, 168, "Notice"),
    bulk_price: number(b.bulk_price, 1, 2000, "Bulk price", false), slot_start: clock(b.slot_start, "Slot start"),
    slot_end: clock(b.slot_end, "Slot end"), veg: b.veg === true, nonveg: b.nonveg === true };
  if (next.slot_start >= next.slot_end) throw new Bad("The slot must end after it starts");
  Object.assign(k, next);
}

function template(b) {
  if (b.large) {
    if (S.locked) throw new Bad("Start over to change the event.");
    reset();
    Object.assign(S.event, { heads: 120, veg: 70 });
    // The separate 120-person mockup needs a larger slot with the buffer.
    S.kitchens[0].capacity = 132;
  } else {
    if (S.delivered !== SEED.timeline.length) throw new Bad("Finish the event first.");
    const event = { ...S.event }, [y, m, d] = event.date.split("-").map(Number);
    event.date = isoDate(new Date(y, m - 1, d + 7));
    clearOrder();
    Object.assign(S, { event, planned: false });
  }
}

function unavailable() {
  if (!S.chosen || S.locked) throw new Bad("Choose an unlocked quote first.");
  for (const k of S.kitchens) if (k.id === S.chosen.id) k.capacity = 0;
  clearOrder();
}

function delay() {
  if (!S.locked || S.delivered >= SEED.timeline.length) throw new Bad("No delivery in progress.");
  S.delayed = true;
}

function rate(b) {
  if (S.delivered !== SEED.timeline.length) throw new Bad("Delivery is pending.");
  S.rating = number(b.rating, 1, 5, "Rating");
}

const ACTIONS = { template, rate, unavailable, delay, fund, plan, choose, approve, headcount, lock, advance, kitchen, reset: () => reset() };

// ---- storage: one demo per browser, shared between its tabs ----
const KEY = "campus-bulk-demo-v1";
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch {} window.claude?.hot?.snapshot?.(() => ({ S })); }
function load(data) {
  let saved = data && data.S;
  if (!saved) try { saved = JSON.parse(localStorage.getItem(KEY)); } catch {}
  if (saved && saved.event && saved.kitchens) S = saved; else reset();
  // A demo left from an earlier visit whose event has since passed starts over.
  if (eventTime(S.event) <= now() && S.delivered < SEED.timeline.length) reset();
}

// The same contract as the local server: returns the view, or throws Bad with a message to show.
function call(name, body = {}) {
  if (name === "state") return view();
  if (!ACTIONS[name]) throw new Bad("Not found");
  try { ACTIONS[name](body); } finally { save(); }
  return view();
}
