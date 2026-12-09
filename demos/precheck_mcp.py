#!/usr/bin/env python3
"""Pre-trade check over MCP: symbol_spec + check_order for one order. Stdlib only. Information only, no order is placed.
Usage: precheck_mcp.py VENUE SYMBOL SIDE TYPE QTY [PRICE]      e.g. precheck_mcp.py okx BTC-USDT-SWAP buy limit 0.001 50000.05
Env: AIKIT_KEY=pc_... (optional prepaid key), AIKIT_MCP (default https://api.tradingcheckup.com/aikit/mcp)"""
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
def tool(name, args, sid):
    res, sid, ms = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}, sid)
    r = res.get("result", {}); return json.loads(r["content"][0]["text"]), ms
venue, symbol, side, otype, qty = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]); price = float(sys.argv[6]) if len(sys.argv) > 6 else None
init, sid, ms = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "aikit-examples", "version": "1.0"}}})
print(f"connected: {init['result']['serverInfo']['title']} v{init['result']['serverInfo']['version']} ({ms} ms)")
rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
spec, ms = tool("symbol_spec", {"venue": venue, "symbol": symbol}, sid); a = spec.get("answer", {})
if a.get("found"):
    s = a["spec"]; f0 = (spec.get("facts") or [{}])[0]
    print(f"symbol_spec {venue} {symbol} ({ms} ms): tick {s.get('tick_size')} | lot step {s.get('lot_step')} | min {s.get('min_order_size')}" + (f" | contract {s['contract_value']}" if s.get("contract_value") else ""))
    print(f"  source: {f0.get('source_url')}  read: {f0.get('read_at')}")
else: print(f"symbol_spec: {a.get('reason') or 'not covered'}")
order = {"venue": venue, "symbol": symbol, "side": side, "type": otype, "qty": qty}
if price is not None: order["price"] = price
chk, ms = tool("check_order", order, sid)
print(f"check_order ({ms} ms): {chk.get('result')} - {chk.get('summary')}")
for c in chk.get("checks", []):
    if c.get("status") == "fail":
        vp = c.get("values_that_pass") or {}; ve = c.get("venue_error") or {}
        print(f"  FAIL {c['rule_id'].split('.')[-1]}: {c.get('why')} -> venue answers {ve.get('code')} {str(ve.get('msg',''))[:60]} | pass: below {vp.get('nearest_below')} / above {vp.get('nearest_above')}")
    elif c.get("status") == "unknown": print(f"  ?    {c['rule_id'].split('.')[-1]}: {c.get('why')}")
snap = chk.get("rules_snapshot") or {}
print(f"rules as of {chk.get('rules_as_of')} | receipt {snap.get('receipt_id')} | verify: python3 verify_receipt.py {snap.get('receipt_id')}")
ft = chk.get("free_trial") or {}
if ft: print(f"free calls left today: {ft.get('calls_left_today')}")
