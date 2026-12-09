#!/usr/bin/env python3
"""AIKIT REST with `requests` - keyless free tier, no sign-up (10 cheap calls/day per address; code checks 3/day).
Paid: AIKIT_KEY=pc_... (prepaid credits, 1 credit = US$0.01 per successful call, US$5 = 500, US$15 = 2,000, valid 3 years).
Every answer carries the official source URL, the date it was read and a signed receipt id.
Information only, not financial advice. Nothing here places an order."""
import os, sys, time, json, requests

API = "https://api.tradingcheckup.com"
S = requests.Session()
S.headers["User-Agent"] = "aikit-examples/1.0"          # internal tag for our own runs; use your app name
if os.environ.get("AIKIT_KEY"):
    S.headers["Authorization"] = "Bearer " + os.environ["AIKIT_KEY"]

def call(method, path, **kw):
    t = time.time(); r = S.request(method, API + path, timeout=30, **kw); ms = round((time.time() - t) * 1000)
    try: body = r.json()
    except ValueError: body = {"raw": r.text[:200]}
    return r.status_code, body, ms, r.headers

def main():
    out = {}
    # 1 coverage (free)
    st, b, ms, _ = call("GET", "/v1/aikit/venues")
    venues = (b.get("answer") or {}).get("venues", {})
    print(f"[venues] HTTP {st} {ms} ms: {len(venues)} venues -> {', '.join(venues)}"); out["venues"] = {"http": st, "ms": ms, "n": len(venues)}

    # 2 symbol rules (1 credit)
    st, b, ms, _ = call("GET", "/v1/aikit/symbol", params={"venue": "binance", "symbol": "BTCUSDT"})
    ans = b.get("answer") or b
    spec = ans.get("spec") or {}
    if st == 200:
        print(f"[symbol_spec] HTTP {st} {ms} ms: binance BTCUSDT ->", json.dumps({k: spec[k] for k in list(spec)[:6]}, default=str)[:300])
        print("   first fact source:", ((ans.get("facts") or [{}])[0].get("source_url") or "")[:90], "read_at", (ans.get("facts") or [{}])[0].get("read_at"))
    else:
        print(f"[symbol_spec] HTTP {st} {ms} ms: {b.get('status')}: {str(b.get('message'))[:140]}")
        print("   -> REST symbol/error/facts need a key (free trial key or prepaid); keyless REST covers venues + order-check + public-key. MCP keyless covers all cheap tools 10/day.")
    out["symbol_spec"] = {"http": st, "ms": ms, "keys": list(spec)[:8]}

    # 3 error code (1 credit)
    st, b, ms, _ = call("POST", "/v1/aikit/error", json={"venue": "mt5", "code": "10014"})
    ans = b.get("answer") or b
    print(f"[explain_error] HTTP {st} {ms} ms: mt5 10014 ->", (ans.get("name") or ans.get("meaning") or b.get("status") or json.dumps(ans)[:160]))
    out["explain_error"] = {"http": st, "ms": ms}

    # 4 pre-order check (1 credit; nothing is sent to any exchange)
    order = {"venue": "binance", "symbol": "BTCUSDT", "side": "sell", "type": "limit", "qty": 0.00123456, "price": 61234.567}
    st, b, ms, hd = call("POST", "/v1/aikit/order-check", json=order)
    print(f"[order_check] HTTP {st} {ms} ms: {b.get('result')} | {b.get('summary')} | rules_as_of {b.get('rules_as_of')}")
    for c in b.get("checks", []):
        if c.get("status") == "fail":
            print(f"   FAIL {c.get('rule_id')}: you {c.get('your_value')} vs venue {c.get('venue_values')} -> pass with {c.get('values_that_pass')} (venue error {(c.get('venue_error') or {}).get('code')})")
    print("   receipt:", (b.get("rules_snapshot") or {}).get("receipt_id"), "| free calls left today:", (b.get("free_trial") or {}).get("calls_left_today"),
          "| Paycall-Charged:", hd.get("Paycall-Charged"))
    out["order_check"] = {"http": st, "ms": ms, "result": b.get("result"), "fails": [c.get("rule_id") for c in b.get("checks", []) if c.get("status") == "fail"]}
    if st == 402 or st == 429:
        print("   -> free allowance used for today: the answer tells you the price and the buy link; a prepaid key has no daily cap.")
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "out", "python_requests.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
