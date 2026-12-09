# aikit-examples: pre-trade checks and error explanations for trading bots (AIKIT by Trading Checkup)

Three small, dependency-light scripts that call the live AIKIT service over MCP (streamable HTTP) or REST.
They show what a bot or an AI agent gets back: the venue's own rule values, the error code the venue would answer,
the nearest values that pass, the date the rules were read, and a signed receipt you can verify offline.

Information about venue order rules only. Not financial advice. No order is ever placed by these scripts.

| Script | What it does | Needs |
|---|---|---|
| `precheck_mcp.py` | MCP session: `symbol_spec` then `check_order` for one order; prints the per-rule verdict | Python 3.9+, stdlib only |
| `explain_error.py` | `explain_trading_error` for a pasted venue error (Binance `-1013`, MT5 `10014`, Bybit, OKX) | stdlib only |
| `verify_receipt.py` | Fetches a rules-snapshot receipt and the public key, verifies the ed25519 signature locally | `pip install cryptography` |

```bash
python3 precheck_mcp.py okx BTC-USDT-SWAP buy limit 0.001 50000.05
python3 explain_error.py binance "-1013 Filter failure: LOT_SIZE"
python3 verify_receipt.py rcp_ae6a8ab5cdcccb41bc89
```

## Free use and keys
- No key: 10 calls a day per conversation over MCP; keyless REST covers venues, order-check, public key and receipts (10 order checks a day per address).
- Free trial key (200 credits or 14 days, no sign-up): `POST https://api.tradingcheckup.com/v1/aikit/trial`.
- Prepaid credits: US$5 = 500 credits, US$15 = 2,000 (1 credit = one fact, order check or error explanation; a bot code check = 5). Set `AIKIT_KEY=pc_...`.
- Service page and docs: https://tradingcheckup.com/aikit/ · pricing: https://tradingcheckup.com/pricing/

## What AIKIT does not do
It never places orders, never asks for exchange API keys, does not check balances, open orders or permissions, and does not say whether to trade.
If a code is not in the platform's official list it answers "not covered" instead of guessing. Bybit and Binance USD-M order checks need the venue's rules pasted as `spec`.

## Licence
MIT for the scripts in this folder. AIKIT answers carry their own source URLs (exchange documentation).
