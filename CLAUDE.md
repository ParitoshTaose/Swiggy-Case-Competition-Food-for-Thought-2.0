# Swiggy Food for Thought 2.0

- Before any Swiggy MCP work (connecting, calling tools, pulling data, building the prototype), read `builder.md`. Don't re-research the Swiggy docs online; grep `swiggy-mcp/docs/llms-full.txt` instead.
- Prefer `python3 swiggy-mcp/swiggy.py call ... --save NAME` and read the saved JSON in `swiggy-mcp/data/` rather than repeating calls.
- Never place orders or bookings (`place_food_order`, `checkout`, `book_table`, `confirm_order`, `place_event_order`) without the user confirming in this conversation.
- Competition research notes: `case/food-for-thought-research.md`.
