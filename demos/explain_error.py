#!/usr/bin/env python3
"""Explain a venue error over MCP (explain_trading_error). Stdlib only. Usage: explain_error.py VENUE "pasted error text"
e.g. explain_error.py binance "-1013 Filter failure: LOT_SIZE"   |   explain_error.py mt5 "10014 Invalid volume in the request"
Env: AIKIT_KEY=pc_... (optional), AIKIT_MCP (default https://api.tradingcheckup.com/aikit/mcp)"""
import json, os, sys, time, urllib.request
URL = os.environ.get("AIKIT_MCP", "https://api.tradingcheckup.com/aikit/mcp"); KEY = os.environ.get("AIKIT_KEY", "")
def rpc(body, sid=None):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "aikit-examples/1.0"}
    if KEY: h["Authorization"] = "Bearer " + KEY
    if sid: h["Mcp-Session-Id"] = sid
    t = time.time()
    with urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), h), timeout=60) as r:
        raw = r.read().decode(); sid = r.headers.get("Mcp-Session-Id") or sid
    txt = "\n".join(l[5:].strip() for l in raw.splitlines() if l.startswith("data:")) if "data:" in raw else raw
    return (json.loads(txt) if txt.strip() else {}), sid, int((time.time() - t) * 1000)
venue, text = sys.argv[1], " ".join(sys.argv[2:])
init, sid, _ = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "aikit-examples", "version": "1.0"}}})
rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
res, sid, ms = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "explain_trading_error", "arguments": {"venue": venue, "text": text}}}, sid)
ans = json.loads(res["result"]["content"][0]["text"])
print(f"explain_trading_error {venue} ({ms} ms): found={ans.get('found')} first code seen: {ans.get('first')}")
for m in ans.get("matches", [])[:2]:
    print(f"\n{m.get('venue')} {m.get('code')} {m.get('name')}  [{m.get('match')}, {m.get('section')}]")
    print(f"  meaning: {m.get('meaning')}")
    for c in (m.get("likely_causes") or [])[:3]: print(f"  cause:   {c}")
    for s in (m.get("fix_steps") or [])[:3]: print(f"  fix:     {s}")
    print(f"  source:  {m.get('source_url')}  (read {m.get('read_at')})  receipt {m.get('receipt_id')}")
if not ans.get("matches"): print("  not covered: this code is not in the platform's official list we hold; AIKIT does not guess.")
