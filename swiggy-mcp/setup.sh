#!/usr/bin/env bash
# One-time setup for Swiggy MCP. Safe to re-run.
#   bash swiggy-mcp/setup.sh            # Claude Code (this project) + docs + CLI login
#   bash swiggy-mcp/setup.sh --desktop  # also print the Claude Desktop config
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$DIR")"
cd "$ROOT"

echo "== 1. Register the 4 Swiggy servers with Claude Code (project scope -> .mcp.json)"
if command -v claude >/dev/null; then
  for pair in food:food instamart:im dineout:dineout scenes:scenes; do
    name="swiggy-${pair%%:*}"; path="${pair##*:}"
    if claude mcp get "$name" >/dev/null 2>&1; then
      echo "   $name already added"
    else
      claude mcp add --transport http --scope project "$name" "https://mcp.swiggy.com/$path"
    fi
  done
  echo "   Next: open Claude Code here, run /mcp, pick each swiggy-* server -> Authenticate (phone + OTP)."
else
  echo "   claude CLI not found; skipping."
fi

echo "== 2. Download builder docs for offline grep"
python3 "$DIR/swiggy.py" docs

echo "== 3. Sign the standalone CLI in (browser opens: phone + OTP)"
if python3 "$DIR/swiggy.py" status | grep -q "^Signed in"; then
  python3 "$DIR/swiggy.py" status
else
  python3 "$DIR/swiggy.py" login
fi

echo "== 4. Snapshot every tool schema to swiggy-mcp/tools/"
python3 "$DIR/swiggy.py" snapshot

echo "== 5. Smoke test: your saved addresses"
python3 "$DIR/swiggy.py" call food get_addresses --save addresses | head -40

if [[ "${1:-}" == "--desktop" ]]; then
  cat <<'JSON'

== Claude Desktop: merge into ~/Library/Application Support/Claude/claude_desktop_config.json, then restart
{
  "mcpServers": {
    "swiggy-food":      { "command": "npx", "args": ["mcp-remote", "https://mcp.swiggy.com/food"] },
    "swiggy-instamart": { "command": "npx", "args": ["mcp-remote", "https://mcp.swiggy.com/im"] },
    "swiggy-dineout":   { "command": "npx", "args": ["mcp-remote", "https://mcp.swiggy.com/dineout"] },
    "swiggy-scenes":    { "command": "npx", "args": ["mcp-remote", "https://mcp.swiggy.com/scenes"] }
  }
}
JSON
fi
echo "Done. See builder.md for recipes."
