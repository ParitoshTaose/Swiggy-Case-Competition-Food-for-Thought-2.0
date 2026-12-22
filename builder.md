# Swiggy MCP builder guide

How to connect to Swiggy's MCP servers and pull data for the Food for Thought 2.0 prototype. Everything below was checked against the live endpoints and the official docs on 20 Dec 2026.

**If you are an agent, read this file first. Don't browse the Swiggy docs.** A full offline copy is in `swiggy-mcp/docs/`; grep it (see §8).

## 1. Quick start

```bash
bash swiggy-mcp/setup.sh               # once: Claude Code config, docs, sign-in, schemas, smoke test
python3 swiggy-mcp/swiggy.py status    # signed in?
python3 swiggy-mcp/swiggy.py call food get_addresses
```

Sign-in is your Swiggy phone number plus an OTP, entered in the browser. The token lasts 5 days and refreshes on its own; after 30 idle days you sign in again.

There are two ways to use Swiggy:

| Route | When to use it | How |
|---|---|---|
| **A. Claude Code MCP tools** | Exploring by chat ("find pizza dineout near IIT Bombay") | Servers are already in `.mcp.json`. In Claude Code run `/mcp`, choose each `swiggy-*` server and pick **Authenticate**. Tools then show up as `mcp__swiggy-dineout__search_restaurants_dineout` and so on. |
| **B. `swiggy.py` CLI** | Scripted pulls, saving JSON for the prototype or deck, using few tokens | `python3 swiggy-mcp/swiggy.py call <server> <tool> '<json>' --save name` |

Route B prints compact JSON and can write it to `swiggy-mcp/data/`, so later sessions read files instead of calling the servers again.

## 2. Servers

| Server | `swiggy.py` name | URL | Tools | Location input |
|---|---|---|---|---|
| Food delivery | `food` | https://mcp.swiggy.com/food | 20 | `addressId` from `get_addresses` |
| Instamart grocery | `instamart` / `im` | https://mcp.swiggy.com/im | 17 | `addressId` (`selectedAddressId` in `update_cart`) |
| Dineout tables | `dineout` | https://mcp.swiggy.com/dineout | 11 | `latitude` and `longitude`; saved addresses are not used |
| Scenes events | `scenes` | https://mcp.swiggy.com/scenes | 15 | `get_saved_locations` |

- **Transport:** Streamable HTTP with JSON-RPC. It is stateless.
- **Auth:** OAuth 2.1 with PKCE and Dynamic Client Registration. There is no API key. One token works for all four servers.
- **Discovery:** `https://mcp.swiggy.com/.well-known/oauth-authorization-server`
- **Environment:** Production by default, so orders and bookings are **real**.
- **Staging:** `https://mcp-staging.swiggy.com` holds seeded data and places no real orders. It does not resolve until Swiggy approves your access. When you have access, run `SWIGGY_MCP_BASE=https://mcp-staging.swiggy.com python3 swiggy-mcp/swiggy.py ...`.

## 3. CLI reference (`swiggy-mcp/swiggy.py`)

It uses only the Python standard library and runs on Python 3.9+ with nothing to install.

```bash
python3 swiggy-mcp/swiggy.py login | logout | status
python3 swiggy-mcp/swiggy.py tools dineout [-v]      # params; * = required; [ORDER]/[writes] flagged
python3 swiggy-mcp/swiggy.py snapshot                # full schemas -> swiggy-mcp/tools/<server>.json
python3 swiggy-mcp/swiggy.py docs                    # refresh swiggy-mcp/docs/llms*.txt
python3 swiggy-mcp/swiggy.py call <server> <tool> '<json args>' [--save NAME] [--raw] [--yes]
```

- **Output:** Prints `structuredContent` by default, or the JSON parsed from the first text block (Dineout and Scenes return it that way). `--raw` prints the full MCP envelope.
- **Safety:** Order, booking, cart and address tools exit unless you pass `--yes` (list in §6).
- **Secrets:** The token is stored in `~/.swiggy-mcp/token.json` (chmod 600), outside the project. Never commit it or paste it.
- **Errors:** A 401 triggers one automatic refresh and retry. A 419 means sign in again. A 429 means you are rate limited; wait for `Retry-After`.

**Before you call a tool you haven't used,** check its parameters with `jq '.[] | select(.name=="TOOL") | .inputSchema' swiggy-mcp/tools/<server>.json`. If `tools/` is empty, run `snapshot`. Read the live schema rather than trusting a hard-coded parameter list, including this file's.

## 4. Recipes for the competition

These are read-only unless marked. **Our campus defaults** (setup verified 20 Dec 2026 with live calls):

```bash
LAT=19.1035 LNG=72.8371                                  # NMIMS, Vile Parle West (approx.; Dineout results came back 1.4-6 km away)
ADDR=d4oqcp356qneac9jp280__ASN95ARXZpwJLgjQrahNrZ        # saved "Collehe" (NMIMS) address, for Food/Instamart
```
Other saved address ids are in `swiggy-mcp/data/addresses.json`. Without an `addressId`, Swiggy asks which address you mean (`needsUserClarification`).

### Dineout: group table near campus (fits the off-peak tables idea)
```bash
S() { python3 swiggy-mcp/swiggy.py "$@"; }    # shortcut; works in zsh and bash
S call dineout search_restaurants_dineout "{\"latitude\":$LAT,\"longitude\":$LNG,\"query\":\"pizza\"}" --save dineout-search
#   response: restaurants[] {name, locality, distance, costForTwo, rating, ...}, total, nextOffset
#   pagination: pass nextOffset back as "offset"
S call dineout get_restaurant_details "{\"restaurantId\":\"<id>\",\"latitude\":$LAT,\"longitude\":$LNG}" --save dineout-details
S call dineout get_available_slots "{\"restaurantId\":\"<id>\",\"date\":\"2026-12-22\",\"latitude\":$LAT,\"longitude\":$LNG}" --save dineout-slots
#   returns 7 days of slots, grouped breakfast/lunch/dinner; deals[].isFree, availableInventory, soldOut
```
**Booking makes a real reservation.** For a free deal: `book_table {restaurantId, slotId, itemId, reservationTime, guestCount (1-20), latitude, longitude} --yes`. A paid deal goes `create_cart (cartType "DEAL_TICKET_PURCHASE")` → `book_table` with `paymentMethod "UPI"`, `intentApp` and `cartKey` → poll `check_payment_status` → `confirm_order`. Dineout has no cash option. Follow up with `get_booking_status {orderId}`.

### Food delivery: what students can order near a hostel
```bash
S call food get_addresses --save addresses                       # pick an addressId
S call food search_restaurants '{"addressId":"'$ADDR'","query":"biryani"}' --save food-search
#   response: restaurants[] {id, name, cuisines, avgRating, costForTwo, areaName}, dishes[], nextOffset. Names ending "(Ad)" are sponsored.
S call food get_restaurant_menu '{"addressId":"'$ADDR'","restaurantId":"<r>"}' --save menu
S call food search_menu '{"latitude":'$LAT',"longitude":'$LNG',"query":"thali","vegFilter":1}'   # dish search; addressId also works; page with offset
S call food fetch_food_coupons '{"addressId":"'$ADDR'","restaurantId":"<r>"}'
```
These calls change state: `update_food_cart {addressId, restaurantId, restaurantName, cartItems:[{menu_item_id, quantity}]}` sets the entire cart, not a delta. `get_food_cart {addressId, restaurantName}` reads it back. **`place_food_order` places a real order.**

### Instamart: hostel snacks and essentials
```bash
S call instamart search_products '{"addressId":"'$ADDR'","query":"maggi"}' --save im-search
S call instamart your_go_to_items '{"addressId":"'$ADDR'"}'
```

### Scenes: campus events and outings
`search_events`, `discover_events`, `get_events_collection`, `get_event_details` and `list_event_shows` are read-only. `get_saved_locations` gives the location input. Check the parameters in `tools/scenes.json`.

### Order history: real behaviour data from your own account
`food get_food_orders`, `instamart get_orders`, `food get_food_order_details {orderId}`

## 5. Hard limits

- **Cart cap:** ₹1000 on Food orders from builder clients.
- **Payment:** Food pays by cash on delivery in this flow, and `fetch_food_coupons` returns only COD coupons. A separate UPI recipe exists. Dineout uses UPI or free bookings. Instamart takes COD or UPI and has a ₹99 minimum.
- **No scheduled delivery** on Food in v1.
- **One restaurant per Food cart.** Switching restaurant empties it. Instamart carts are tied to an address.
- **India only.** Dineout covers 50+ cities.
- **Not idempotent:** `place_food_order`, `checkout`, `book_table` and `place_event_order`. After a timeout, **check order or booking status before retrying**. Never blind-retry.
- **Rate limits:** There are per-user and global caps with no published numbers. Poll `track_*` no more than once every 10 s. Open servers one after another, not in parallel.
- **Errors:** Food and Instamart return `{"success":false,"error":{"message":...}}`. Dineout and Scenes put the error in the first text block. Dineout examples: `SLOT_UNAVAILABLE`, `RESTAURANT_NOT_BOOKABLE`, `BOOKING_WINDOW_CLOSED`.

## 6. Side-effect tools (CLI needs `--yes`)

- **Real order or booking:** `place_food_order`, `checkout`, `book_table`, `confirm_order`, `place_event_order`
- **Changes cart or account:** `update_food_cart`, `update_cart`, `flush_food_cart`, `clear_cart`, `apply_food_coupon`, `create_cart`, `create_event_cart`, `add_gift_pack_to_cart`, `create_address`, `delete_address`

Never let an agent call the first group without a human confirming the cart and total.

## 7. Competition rules that affect MCP use

- **Scoring:** The prototype is 30% of the score, and **use of Swiggy MCP is assessed**. Show real MCP calls in the demo video (search → details → slots is a safe, read-only path). A simulated flow is allowed.
- **Production access:** Apply at http://mcp.swiggy.com/builders/access/ (developer form). Approval moves you to staging first, then to production after 48 h of a working staging integration. Enterprise review takes 4+ weeks, so don't count on approval before the 22 Dec deadline. Read-only calls to your own account work without approval.
- **Swiggy's terms forbid:** scraping beyond the APIs, competitive benchmarking, resharing access, hiding the Swiggy brand, and misrepresenting prices or times. Keep pulls small and purpose-driven, and don't present MCP pulls as a market dataset.
- **Public sharing:** The prototype and materials need Swiggy's approval before going public. Don't commit `swiggy-mcp/data/` or tokens to a public repo.
- **Support:** builders@swiggy.in. New redirect URIs are also requested by email.

## 8. Looking things up without burning tokens

```bash
D=swiggy-mcp/docs/llms-full.txt                     # ~650 KB, the whole docs site
grep -n "^# " $D | less                             # page titles with line numbers
grep -n -i "book_table" $D | head                   # then: sed -n 'START,ENDp' $D
grep -i "dineout" swiggy-mcp/docs/llms.txt          # index: one line per page, with URLs
```
For any single page, add `.md` to its URL, for example `https://mcp.swiggy.com/builders/docs/reference/dineout/book_table.md`.

Other docs pages: building an agent with the Anthropic, OpenAI or LangGraph SDKs (`/builders/docs/build/`), UPI payment (`build/recipes/pay-with-upi.md`) and the error reference (`reference/errors`).

## 9. Code for a web-app prototype

The MCP SDK exists for Python (`pip install mcp`, needs Python ≥3.10) and TypeScript (`@modelcontextprotocol/sdk`).

```py
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
import json, pathlib
token = json.loads((pathlib.Path.home()/".swiggy-mcp/token.json").read_text())["access_token"]
async with streamablehttp_client("https://mcp.swiggy.com/dineout",
                                 headers={"Authorization": f"Bearer {token}"}) as (r, w, _):
    async with ClientSession(r, w) as s:
        await s.initialize()
        res = await s.call_tool("search_restaurants_dineout", {"latitude": 19.13, "longitude": 72.91, "query": "cafe"})
```

**Keep the token on the server.** Never ship it in browser JavaScript. For a demo, the simplest setup is a small backend that calls `swiggy.py` or the SDK, or a front end that reads cached JSON from `swiggy-mcp/data/`.

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `Not signed in` | `python3 swiggy-mcp/swiggy.py login` |
| Port 8765 busy during login | `SWIGGY_MCP_PORT=8799 python3 swiggy-mcp/swiggy.py login`. This registers a new redirect automatically. |
| `invalid_grant` or 419 | Delete `~/.swiggy-mcp/token.json`, then log in again |
| Claude Code doesn't show `swiggy-*` tools | Approve the project `.mcp.json` servers, then `/mcp` → Authenticate. Check with `claude mcp list`. |
| Empty search results | Wrong city or coordinates, or a location Swiggy doesn't serve. Dineout needs lat/lng; Food needs a valid `addressId`. |
| A tool or parameter name doesn't work | Names can change, with 6 months' notice. Run `snapshot` again and read `tools/<server>.json`. |

## File layout

```
builder.md                 this guide
.mcp.json                  Claude Code server config (project scope)
swiggy-mcp/swiggy.py       CLI client (OAuth, tools, call, snapshot, docs)
swiggy-mcp/setup.sh        one-time setup, safe to re-run (--desktop prints Claude Desktop JSON)
swiggy-mcp/docs/           offline copy of Swiggy builder docs
swiggy-mcp/tools/          live tool schemas (after snapshot)
swiggy-mcp/data/           saved call results (--save)
~/.swiggy-mcp/             OAuth client + token (private, outside the project)
```
