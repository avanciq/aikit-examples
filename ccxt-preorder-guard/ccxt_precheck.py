#!/usr/bin/env python3
"""CCXT pre-order check wrapper (AIKIT check_order before exchange.create_order).

    from ccxt_precheck import safe_create_order
    ex = ccxt.okx({...keys...})
    safe_create_order(ex, "BTC/USDT:USDT", "limit", "buy", 0.001, 50000.05)   # -> raises OrderWouldBeRejected with the nearest passing values

Policy (change `fail_open` to taste): if AIKIT says the order breaks a venue rule -> raise before the exchange sees it;
if AIKIT is unreachable or the venue/symbol is not covered -> FAIL OPEN (log and forward), so your bot never depends on us.
Keyless = 10 free checks/day per address; AIKIT_KEY=pc_... (prepaid credits) removes the daily cap. 1 credit = US$0.01 per successful check.
Only rule checks (tick size, lot step, min size, min notional, price band when known); balance, permissions, open orders are NOT checked.
Information only, not financial advice. This file never sends an order unless you call it with a real, keyed exchange and DRY_RUN=0."""
import os, json, time, logging, urllib.request, urllib.error

API = os.environ.get("AIKIT_API", "https://api.tradingcheckup.com")
KEY = os.environ.get("AIKIT_KEY", "")
UA = os.environ.get("AIKIT_UA", "ccxt-precheck/1.0")
log = logging.getLogger("aikit.precheck")

class OrderWouldBeRejected(Exception):
    def __init__(self, summary, fails, receipt_id, rules_as_of):
        super().__init__(summary); self.fails = fails; self.receipt_id = receipt_id; self.rules_as_of = rules_as_of

CCXT_TO_AIKIT_VENUE = {"okx": "okx", "binance": "binance", "binanceusdm": "binance", "bybit": "bybit", "kraken": "kraken", "coinbase": "coinbase",
                       "coinbaseexchange": "coinbase", "bitget": "bitget", "gate": "gate", "gateio": "gate", "kucoin": "kucoin", "mexc": "mexc", "htx": "htx"}

def venue_symbol(exchange, symbol):
    """ccxt unified symbol -> venue id (what the exchange API expects). Uses loaded markets when available, else a plain fallback."""
    try:
        m = exchange.markets.get(symbol) if getattr(exchange, "markets", None) else None
        if m and m.get("id"): return m["id"]
    except Exception: pass
    base, _, rest = symbol.partition("/"); quote = rest.split(":")[0]; perp = ":" in rest
    ex = exchange.id
    if ex == "okx": return f"{base}-{quote}-SWAP" if perp else f"{base}-{quote}"
    if ex in ("coinbase", "coinbaseexchange"): return f"{base}-{quote}"
    if ex in ("gate", "gateio"): return f"{base}_{quote}"
    return f"{base}{quote}"

def check_order(exchange, symbol, type_, side, amount, price=None, spec=None, timeout=10):
    """Returns (verdict dict | None). None = could not check (fail open)."""
    venue = CCXT_TO_AIKIT_VENUE.get(exchange.id)
    if not venue: log.info("aikit: venue %s not covered -> fail open", exchange.id); return None
    body = {"venue": venue, "symbol": venue_symbol(exchange, symbol), "side": side, "type": type_, "qty": amount}
    if price is not None: body["price"] = price
    if spec: body["spec"] = spec                       # Bybit / Binance USD-M: pass the venue's own filters here
    hd = {"Content-Type": "application/json", "User-Agent": UA}
    if KEY: hd["Authorization"] = "Bearer " + KEY
    rq = urllib.request.Request(API + "/v1/aikit/order-check", data=json.dumps(body).encode(), headers=hd, method="POST")
    t = time.time()
    try:
        with urllib.request.urlopen(rq, timeout=timeout) as r: a = json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: a = json.loads(e.read() or b"{}")
        except Exception: a = {}
        log.warning("aikit: HTTP %s %s -> fail open", e.code, (a.get("status") or a.get("error") or "")[:80]); return None
    except Exception as e:
        log.warning("aikit: unreachable (%s) -> fail open", e); return None
    a["_ms"] = round((time.time() - t) * 1000)
    if a.get("result") not in ("fails_venue_rules", "passes_known_rules", "passes_venue_rules", "ok"):
        if a.get("result") in (None, "cannot_check"): log.info("aikit: %s -> fail open", a.get("summary") or a.get("result")); return None
    return a

def safe_create_order(exchange, symbol, type_, side, amount, price=None, params=None, fail_open=True, spec=None):
    """Drop-in for exchange.create_order with the AIKIT rule check in front."""
    v = check_order(exchange, symbol, type_, side, amount, price, spec=spec)
    if v is None and not fail_open: raise RuntimeError("AIKIT check unavailable and fail_open=False")
    if v and v.get("result") == "fails_venue_rules":
        fails = [{"rule": c.get("rule_id"), "yours": c.get("your_value"), "venue": c.get("venue_values"), "pass_with": c.get("values_that_pass"),
                  "venue_error": (c.get("venue_error") or {}).get("code")} for c in v.get("checks", []) if c.get("status") == "fail"]
        raise OrderWouldBeRejected(v.get("summary"), fails, (v.get("rules_snapshot") or {}).get("receipt_id"), v.get("rules_as_of"))
    if os.environ.get("DRY_RUN", "1") == "1":
        return {"dry_run": True, "would_send": {"symbol": symbol, "type": type_, "side": side, "amount": amount, "price": price}, "aikit": v and v.get("summary"), "receipt": v and (v.get("rules_snapshot") or {}).get("receipt_id"), "ms": v and v.get("_ms")}
    return exchange.create_order(symbol, type_, side, amount, price, params or {})   # real call only when DRY_RUN=0 and the exchange has keys

if __name__ == "__main__":
    # Demo: no API keys, DRY_RUN=1 (default) -> nothing is ever sent to an exchange.
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    import ccxt
    ex = ccxt.okx({"enableRateLimit": True})
    try: ex.load_markets()                             # public endpoint; gives exact venue ids. Optional.
    except Exception as e: print("load_markets skipped:", str(e)[:80])
    tests = [("BTC/USDT:USDT", "limit", "buy", 0.001, 50000.05),     # too small + off-tick -> should be blocked
             ("BTC/USDT:USDT", "limit", "buy", 0.01, 50000.0),       # passes known rules -> dry-run forward
             ("ETH/USDT", "limit", "buy", 0.5, 2000.5)]
    for sym, typ, side, amt, px in tests:
        try:
            r = safe_create_order(ex, sym, typ, side, amt, px)
            print(f"FORWARD  {sym} {side} {typ} {amt} @ {px}: {r['aikit']} | receipt {r['receipt']} | {r['ms']} ms (dry run, not sent)")
        except OrderWouldBeRejected as e:
            print(f"BLOCKED  {sym} {side} {typ} {amt} @ {px}: {e} | rules as of {e.rules_as_of} | receipt {e.receipt_id}")
            for f in e.fails: print(f"         {f['rule']}: yours {f['yours']} vs venue {f['venue']} -> pass with {f['pass_with']} (venue error {f['venue_error']})")
