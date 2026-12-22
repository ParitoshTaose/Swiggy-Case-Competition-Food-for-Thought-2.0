#!/usr/bin/env python3
"""Swiggy MCP command-line client. Standard library only, Python 3.9+.

  python3 swiggy-mcp/swiggy.py login                 # phone + OTP in browser, once per 30 days
  python3 swiggy-mcp/swiggy.py status                # token state
  python3 swiggy-mcp/swiggy.py tools dineout         # tool names + params
  python3 swiggy-mcp/swiggy.py snapshot              # save every tool schema to swiggy-mcp/tools/
  python3 swiggy-mcp/swiggy.py call food get_addresses
  python3 swiggy-mcp/swiggy.py call dineout search_restaurants_dineout \
      '{"latitude":12.97,"longitude":77.59,"query":"pizza"}' --save pizza
  python3 swiggy-mcp/swiggy.py docs                  # download full docs for offline grep
  python3 swiggy-mcp/swiggy.py logout

Tools that place orders, book tables or change carts/addresses refuse to run
without --yes. Output is JSON on stdout; --save NAME also writes swiggy-mcp/data/NAME.json.
"""
import argparse
import base64
import hashlib
import http.server
import json
import os
import secrets
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

BASE = os.getenv("SWIGGY_MCP_BASE", "https://mcp.swiggy.com")  # staging: https://mcp-staging.swiggy.com (after approval)
SERVERS = {"food": "/food", "instamart": "/im", "im": "/im",
           "dineout": "/dineout", "scenes": "/scenes"}
HERE = Path(__file__).resolve().parent
STATE = Path(os.getenv("SWIGGY_MCP_HOME", Path.home() / ".swiggy-mcp"))
TOKEN_FILE = STATE / "token.json"
CLIENT_FILE = STATE / "client.json"
PORT = int(os.getenv("SWIGGY_MCP_PORT", "8765"))
REDIRECT = f"http://localhost:{PORT}/callback"
SCOPE = "mcp:tools mcp:resources mcp:prompts"
PROTOCOL = "2025-06-18"

# Real-world side effects. Orders and bookings are not safe to retry blindly.
PLACES_ORDER = {"place_food_order", "checkout", "book_table", "confirm_order",
                "place_event_order"}
MUTATES = {"create_address", "delete_address", "update_food_cart", "update_cart",
           "flush_food_cart", "clear_cart", "apply_food_coupon", "create_cart",
           "create_event_cart", "add_gift_pack_to_cart"}


class AuthError(Exception):
    pass


def save_private(path, data):
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))
    os.chmod(path, 0o600)


def load(path):
    return json.loads(path.read_text()) if path.exists() else None


def post_json(url, body, headers=None):
    req = urllib.request.Request(url, json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Accept": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        detail = err.read().decode(errors="replace")[:500]
        raise RuntimeError(f"HTTP {err.code} from {url}: {detail}") from None


# ---------- OAuth 2.1 + PKCE + dynamic client registration ----------

def register_client():
    client = load(CLIENT_FILE)
    if client and REDIRECT in client.get("redirect_uris", []):
        return client
    client = post_json(f"{BASE}/auth/register", {
        "client_name": "swiggy-mcp-cli", "redirect_uris": [REDIRECT],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"], "token_endpoint_auth_method": "none", "scope": SCOPE})
    save_private(CLIENT_FILE, client)
    return client


def login(_args=None):
    client = register_client()
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    url = f"{BASE}/auth/authorize?" + urllib.parse.urlencode({
        "response_type": "code", "client_id": client["client_id"], "redirect_uri": REDIRECT,
        "code_challenge": challenge, "code_challenge_method": "S256",
        "state": state, "scope": SCOPE})
    result = {}

    class Callback(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" in query or "error" in query:
                result.update({k: v[0] for k, v in query.items()})
            ok = "code" in query and query.get("state", [""])[0] == state
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h2>Swiggy MCP: signed in. You can close this tab.</h2>" if ok
                             else b"<h2>Sign-in failed. Check the terminal.</h2>")

        def log_message(self, *_):
            pass

    server = http.server.HTTPServer(("127.0.0.1", PORT), Callback)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Opening browser for Swiggy sign-in (phone + OTP).\nIf it does not open, visit:\n{url}\n",
          file=sys.stderr)
    webbrowser.open(url)
    deadline = time.time() + 300
    while not result and time.time() < deadline:
        time.sleep(0.3)
    server.shutdown()
    if "code" not in result:
        sys.exit(f"Sign-in did not complete: {result or 'timed out after 5 minutes'}")
    if result.get("state") != state:
        sys.exit("State mismatch; aborting.")
    token = post_json(f"{BASE}/auth/token", {
        "grant_type": "authorization_code", "code": result["code"],
        "code_verifier": verifier, "redirect_uri": REDIRECT, "client_id": client["client_id"]})
    store_token(token)
    print(f"Signed in. Token saved to {TOKEN_FILE}", file=sys.stderr)


def store_token(token):
    token["expires_at"] = time.time() + int(token.get("expires_in", 432000)) - 60
    old = load(TOKEN_FILE) or {}
    token.setdefault("refresh_token", old.get("refresh_token"))
    save_private(TOKEN_FILE, token)


def refresh():
    token, client = load(TOKEN_FILE), load(CLIENT_FILE) or {}
    if not token or not token.get("refresh_token"):
        raise AuthError("Not signed in. Run: python3 swiggy-mcp/swiggy.py login")
    try:
        new = post_json(f"{BASE}/auth/token", {"grant_type": "refresh_token",
                                               "refresh_token": token["refresh_token"],
                                               "client_id": client.get("client_id")})
    except RuntimeError as err:
        raise AuthError(f"Refresh failed ({err}). Run: python3 swiggy-mcp/swiggy.py login")
    store_token(new)
    return new["access_token"]


def access_token():
    token = load(TOKEN_FILE)
    if not token:
        raise AuthError("Not signed in. Run: python3 swiggy-mcp/swiggy.py login")
    if time.time() >= token.get("expires_at", 0):
        return refresh()
    return token["access_token"]


def logout(_args=None):
    token = load(TOKEN_FILE)
    if token:
        try:
            post_json(f"{BASE}/auth/logout", {}, {"Authorization": f"Bearer {token['access_token']}"})
        except RuntimeError as err:
            print(f"Server logout: {err}", file=sys.stderr)
        TOKEN_FILE.unlink()
    print("Signed out locally.", file=sys.stderr)


def status(_args=None):
    token = load(TOKEN_FILE)
    if not token:
        print("Not signed in.")
        return
    left = token.get("expires_at", 0) - time.time()
    print(f"Signed in. Access token valid for {left / 3600:.1f} h (auto-refreshes). File: {TOKEN_FILE}")


# ---------- MCP over Streamable HTTP (JSON-RPC) ----------

class MCP:
    def __init__(self, server):
        if server not in SERVERS:
            sys.exit(f"Unknown server '{server}'. Choose: food, instamart, dineout, scenes")
        self.url = BASE + SERVERS[server]
        self.session = None
        self.next_id = 0
        self.initialize()

    def rpc(self, method, params=None, notify=False, retried=False):
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        if not notify:
            self.next_id += 1
            body["id"] = self.next_id
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream",
                   "MCP-Protocol-Version": PROTOCOL,
                   "Authorization": f"Bearer {access_token()}"}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, json.dumps(body).encode(), headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                self.session = resp.headers.get("Mcp-Session-Id") or self.session
                raw = resp.read().decode()
                kind = resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as err:
            detail = err.read().decode(errors="replace")[:500]
            if err.code == 401 and not retried:
                refresh()
                return self.rpc(method, params, notify, retried=True)
            if err.code == 419:
                raise AuthError("Session revoked. Run: python3 swiggy-mcp/swiggy.py login")
            if err.code == 429:
                raise RuntimeError(f"Rate limited; retry after {err.headers.get('Retry-After', '?')} s")
            raise RuntimeError(f"HTTP {err.code}: {detail}") from None
        if notify or not raw.strip():
            return None
        message = self.parse(raw, kind, body["id"])
        if "error" in message:
            raise RuntimeError(f"MCP error: {json.dumps(message['error'])}")
        return message.get("result")

    @staticmethod
    def parse(raw, kind, want):
        if "text/event-stream" not in kind:
            return json.loads(raw)
        for event in raw.split("\n\n"):
            data = "\n".join(line[5:].lstrip() for line in event.splitlines()
                             if line.startswith("data:"))
            if data:
                msg = json.loads(data)
                if msg.get("id") == want:
                    return msg
        raise RuntimeError(f"No response with id {want} in event stream")

    def initialize(self):
        self.rpc("initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                                "clientInfo": {"name": "swiggy-mcp-cli", "version": "1.0"}})
        self.rpc("notifications/initialized", notify=True)

    def tools(self):
        tools, cursor = [], None
        while True:
            result = self.rpc("tools/list", {"cursor": cursor} if cursor else {})
            tools += result.get("tools", [])
            cursor = result.get("nextCursor")
            if not cursor:
                return tools

    def call(self, name, arguments):
        return self.rpc("tools/call", {"name": name, "arguments": arguments})


def tool_data(result):
    """structuredContent first, else parse the JSON in the first text block (Dineout/Scenes)."""
    if result.get("structuredContent") is not None:
        return result["structuredContent"]
    for block in result.get("content", []):
        if block.get("type") == "text":
            try:
                return json.loads(block["text"])
            except ValueError:
                return block["text"]
    return result


def emit(data, save=None):
    text = json.dumps(data, indent=2, ensure_ascii=False)
    print(text)
    if save:
        out = HERE / "data" / f"{save}.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Saved {out}", file=sys.stderr)


def cmd_tools(args):
    for tool in MCP(args.server).tools():
        schema = tool.get("inputSchema", {})
        required = set(schema.get("required", []))
        params = ", ".join(f"{k}{'*' if k in required else ''}:{v.get('type', '?')}"
                           for k, v in schema.get("properties", {}).items())
        flag = " [ORDER]" if tool["name"] in PLACES_ORDER else \
               " [writes]" if tool["name"] in MUTATES else ""
        print(f"{tool['name']}{flag}({params})")
        if args.verbose:
            print(f"    {(tool.get('description') or '').strip()[:400]}\n")


def cmd_snapshot(_args):
    out = HERE / "tools"
    out.mkdir(exist_ok=True)
    for server in ["food", "instamart", "dineout", "scenes"]:
        try:
            tools = MCP(server).tools()
        except (RuntimeError, urllib.error.URLError) as err:
            print(f"{server}: {err}", file=sys.stderr)
            continue
        (out / f"{server}.json").write_text(json.dumps(tools, indent=2, ensure_ascii=False))
        print(f"{server}: {len(tools)} tools -> {out / (server + '.json')}", file=sys.stderr)


def cmd_call(args):
    try:
        arguments = json.loads(args.json) if args.json else {}
    except ValueError as err:
        sys.exit(f"Arguments must be a JSON object: {err}")
    if (args.tool in PLACES_ORDER or args.tool in MUTATES) and not args.yes:
        kind = "places a REAL order/booking" if args.tool in PLACES_ORDER else "changes your cart/account"
        sys.exit(f"Refusing: {args.tool} {kind}. Re-run with --yes if you mean it.")
    result = MCP(args.server).call(args.tool, arguments)
    if result.get("isError"):
        print("Tool returned an error:", file=sys.stderr)
    emit(result if args.raw else tool_data(result), args.save)


def cmd_docs(_args):
    out = HERE / "docs"
    out.mkdir(exist_ok=True)
    for name in ["llms.txt", "llms-full.txt"]:
        with urllib.request.urlopen(f"{BASE}/builders/{name}", timeout=60) as resp:
            (out / name).write_bytes(resp.read())
        print(f"Saved {out / name}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login").set_defaults(fn=login)
    sub.add_parser("logout").set_defaults(fn=logout)
    sub.add_parser("status").set_defaults(fn=status)
    sub.add_parser("snapshot", help="save all tool schemas").set_defaults(fn=cmd_snapshot)
    sub.add_parser("docs", help="download builder docs").set_defaults(fn=cmd_docs)
    p = sub.add_parser("tools", help="list a server's tools")
    p.add_argument("server")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(fn=cmd_tools)
    p = sub.add_parser("call", help="call a tool")
    p.add_argument("server")
    p.add_argument("tool")
    p.add_argument("json", nargs="?", help="arguments as a JSON object")
    p.add_argument("--save", metavar="NAME", help="also write swiggy-mcp/data/NAME.json")
    p.add_argument("--raw", action="store_true", help="print the full MCP result envelope")
    p.add_argument("--yes", action="store_true", help="allow order/cart/address side effects")
    p.set_defaults(fn=cmd_call)
    args = parser.parse_args()
    try:
        args.fn(args)
    except AuthError as err:
        sys.exit(str(err))
    except (RuntimeError, urllib.error.URLError) as err:
        sys.exit(f"Error: {err}")


if __name__ == "__main__":
    main()
