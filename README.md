# Campus Bulk

**Bulk meal ordering for college societies on Swiggy.** A team entry for the Swiggy Food for Thought 2.0 case competition.

## The problem

Student societies regularly order food for 30–150 people, and the organiser usually pays out of pocket and waits to be repaid. In a survey of 93 society members at NMIMS Mumbai, SIBM Pune and NMIMS Navi Mumbai:

- 68% had paid personally or waited more than 14 days to be reimbursed
- 72% said their events had 30–150 attendees, and the median was 7 events a year
- 80% ordered mainly offline, from a caterer, canteen or restaurant directly
- 63% said a GST invoice was mandatory

## The idea

An organiser describes the event once: date, venue, headcount, veg split and budget per head. Campus Bulk shows only the kitchens that can handle the order, with an all-in quote. A faculty coordinator approves the quote, accounts confirms the final spend, and the college pays from society funds through Swiggy. The food arrives in one delivery during the kitchen's quiet afternoon hours, and the society gets a bill in its own name.

## Prototype

The demo follows one 65-person TechFest order from start to finish: find kitchens, compare quotes, get approval, confirm funds, lock the order, track delivery and view the invoice.

- **Hosted:** a static version runs in the browser. Your progress is stored in your browser only.
- **Local:** a Python server with the same flow, plus restaurant search and menu results saved from the [Swiggy MCP](https://mcp.swiggy.com/builders/).

### Run locally

You need Python 3.9 or later. There are no other dependencies.

```sh
python3 prototype/server.py
```

Then open <http://127.0.0.1:8420>. To run the tests:

```sh
cd prototype && python3 -B -m unittest test_flow
```

See [prototype/README.md](prototype/README.md) for a step-by-step walkthrough.

## Repository layout

| Path | Contents |
|---|---|
| [`prototype/`](prototype/) | The app: local server (`server.py`, `logic.py`), static frontend and the hosted build |
| [`submission/`](submission/) | Final presentation and slide decks |
| [`case/`](case/) | Team brief, survey findings, assumptions and the anonymised survey responses |
| [`swiggy-mcp/`](swiggy-mcp/) | A small command-line client for the Swiggy MCP and the saved results the prototype uses |
| [`archive/`](archive/) | Earlier ideas and analyses, kept for reference |

## Disclaimer

This is a student concept. It is not made or endorsed by Swiggy. Prices, capacity, approvals, tracking and invoices in the demo are illustrative. The app cannot place orders, take payments or issue tax invoices.
