# aikit-ccxt-preorder-guard - check an order against the venue's published rules before ccxt sends it

A 20-line helper that puts AIKIT's `check_order` in front of `exchange.create_order()`. If the venue would reject the order (wrong tick size, lot step, below minimum size or value), you get the rule name, the venue's own error code and the nearest passing price/size **before** the order leaves your machine. Any AIKIT error = **fail open** (your order goes through unchanged).

- Works keyless (daily allowance per address) or with a prepaid key (`AIKIT_KEY=pc_...`).
- Covers Binance spot and OKX from a signed daily snapshot; MetaTrader 5 with the spec your terminal shows; Binance USD-M / Bybit when you pass the venue's rules as `spec`.
- Never places orders itself, never needs your exchange keys. Information and code checks only, not financial advice.

## Run
```
pip install ccxt requests
DRY_RUN=1 python ccxt_precheck.py            # default: prints the decision, sends nothing
AIKIT_KEY=pc_... python ccxt_precheck.py     # paid key removes the daily cap
```

## Output captured 9 Dec 2026 10:20 UTC (`out/ccxt_precheck_2026-12-09_1020utc.txt`)
```
BLOCKED  BTC/USDT:USDT buy limit 0.001 @ 50000.05: 3 of 5 checked rules not met: tickSz, lotSz, minSz
         tickSz -> 50000.0 | 50000.1 (venue 51150)   lotSz -> 0.01 (51121)   minSz -> 0.01 (51020)
         rules_as_of 2026-12-09T00:05:08Z  receipt rcp_ae6a8ab5cdcccb41bc89  47 ms
FORWARD  BTC/USDT:USDT buy limit 0.01 @ 50000.0   (all checked rules met)
FORWARD  ETH/USDT buy limit 0.5 @ 2000.5          (6 rules met, price band unknown without price_limit)
```
## Same script at 16:15 UTC the same day (`out/..._allowance_spent.txt`) - what fail-open looks like
```
aikit: HTTP 402 payment_required -> fail open
FORWARD  BTC/USDT:USDT buy limit 0.001 @ 50000.05: None | receipt None  (dry run, not sent)
```
The keyless allowance for this address was used up by earlier tests that day; the helper forwarded instead of blocking. If you need the check on every order, use a key (US$5 = 500 checks; failed calls are not charged; local taxes may be added at checkout).

## What it does not check
Your balance and open orders, API-key permissions, price moves after `rules_as_of`, anything the venue changes after the snapshot. Receipts can be verified with the public key: see `../aikit-rest-bot-snippet/verify_receipt.py`.

Docs: https://tradingcheckup.com/aikit/?ref=sm.gh.ccxt  (MIT licence, see LICENSE)
