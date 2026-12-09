#!/usr/bin/env python3
"""Minimal MCP (streamable HTTP) client for AIKIT - stdlib only. Keyless = 10 cheap calls/day per conversation.
Paid: Authorization: Bearer pc_... . Same server is what Claude / Cursor / VS Code / n8n connect to (see mcp_config/)."""
import json, time, urllib.request, urllib.error, sys, os
URL = "https://api.tradingcheckup.com/aikit/mcp"
HD = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "aikit-examples/1.0"}
if os.environ.get("AIKIT_KEY"): HD["Authorization"] = "Bearer " + os.environ["AIKIT_KEY"]
sid = None
def rpc(method, params, _id):
    global sid
    hd = dict(HD);
    if sid: hd["Mcp-Session-Id"] = sid
    rq = urllib.request.Request(URL, data=json.dumps({"jsonrpc": "2.0", "id": _id, "method": method, "params": params}).encode(), headers=hd, method="POST")
    t = time.time()
    try:
        with urllib.request.urlopen(rq, timeout=60) as r: b = r.read().decode(); h = dict(r.headers); code = r.status
    except urllib.error.HTTPError as e: b = e.read().decode(); h = dict(e.headers); code = e.code
    sid = sid or h.get("Mcp-Session-Id") or h.get("mcp-session-id")
    if b.startswith("event:") or "\ndata:" in b: b = [l[5:].strip() for l in b.splitlines() if l.startswith("data:")][-1]
    return code, json.loads(b or "{}"), round((time.time() - t) * 1000)
code, j, ms = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "aikit-examples", "version": "1.0"}}, 1)
print(f"initialize HTTP {code} {ms} ms -> server {(j.get('result') or {}).get('serverInfo')}")
rpc("notifications/initialized", {}, None) if False else None
code, j, ms = rpc("tools/list", {}, 2)
tools = (j.get("result") or {}).get("tools", []); print(f"tools/list HTTP {code} {ms} ms -> {len(tools)} tools: {', '.join(t['name'] for t in tools)}")
code, j, ms = rpc("tools/call", {"name": "symbol_spec", "arguments": {"venue": "okx", "symbol": "BTC-USDT-SWAP"}}, 3)
res = j.get("result") or {}; txt = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
print(f"tools/call symbol_spec HTTP {code} {ms} ms isError={res.get('isError')}\n{txt[:900]}")
code, j, ms = rpc("tools/call", {"name": "check_order", "arguments": {"venue": "okx", "symbol": "BTC-USDT-SWAP", "side": "buy", "type": "limit", "qty": 0.001, "price": 50000.05}}, 4)
res = j.get("result") or {}; txt = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
print(f"tools/call check_order HTTP {code} {ms} ms isError={res.get('isError')}\n{txt[:900]}")
