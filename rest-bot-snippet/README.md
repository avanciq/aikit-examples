# aikit-rest-bot-snippet - REST calls for a trading bot + offline receipt verification

Base URL `https://api.tradingcheckup.com/v1/aikit`. Free without a key: `GET /venues`, `GET /status`, `GET /public-key`, `GET /receipts/<id>`, `POST /order-check` (daily allowance per address). `GET /symbol`, `POST /error`, `/facts`, `/prop`, `POST /check` need a key: `POST /trial` gives a 14-day 200-credit key (one per network per 30 days), or buy credits (US$5 = 500; local taxes may be added at checkout).

## Files
- `rest_curl.sh` - 5 curl calls (venues, symbol rules, error code, pre-order check, public key); prints the keyless answer when a key is missing.
- `python_requests.py` - the same with `requests`; prints failed rules, receipt id and the Paycall headers.
- `verify_receipt.py` - fetch a rules-snapshot receipt and the public key, verify the ed25519 signature locally (`pip install cryptography`).

## Outputs captured 9 Dec 2026
`out/rest_curl_2026-12-09_1020utc.txt` (10:20 UTC, allowance available): venues 10; order-check OKX BTC-USDT-SWAP 0.001 @ 50000.05 -> `fails_venue_rules` 3 of 5 (tickSz/lotSz/minSz) with nearest passing values, receipt `rcp_ae6a8ab5cdcccb41bc89`.
`out/python_requests_2026-12-09_1030utc.txt`: Binance BTCUSDT sell limit 0.00123456 @ 61234.567 -> 2 of 10 rules not met (PRICE_FILTER tickSize, LOT_SIZE stepSize), 41-128 ms, `Paycall-Charged` absent keyless.
`out/rest_curl_2026-12-09_1615utc_allowance_spent.txt`: the same script later the same day -> `key_needed` on the keyed tools and today's 402 `payment_required` on order-check (`charged: 0`, `top_up_url`, both packs). Shown on purpose: this is exactly what your code must handle (treat 4xx as "unknown", fail open or wait).
`out/verify_receipt_2026-12-09_1620utc.txt`:
```
VERIFIED ed25519 key_id=aikit-0a5f6093a387 receipt=rcp_ae6a8ab5cdcccb41bc89
snapshot venue=okx fetched_at=2026-12-09T00:05:08Z symbols=2114 sha256=94eaf49ee36ceffd86e667cb8b4364ce41a602643be77ec6312e1f52cac7cf30
sources=[okx /api/v5/public/instruments SPOT, SWAP, FUTURES]
```
How: canonical JSON (`sort_keys`, no spaces) of the receipt minus its `signature` field, verified with the key from `/public-key`; the receipt's `key_id` and `public_key` must match the published ones.

Not checked by any of this: your balance, permissions, price moves after `rules_as_of`. Information and code checks only, not financial advice. Docs: https://tradingcheckup.com/aikit/?ref=sm.gh.rest (MIT licence)
