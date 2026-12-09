# aikit-mcp-client - talk to the AIKIT MCP server from any language (stdlib only) + ready configs for Claude Code, Claude Desktop, Cursor, VS Code

AIKIT is a remote MCP server (streamable HTTP, JSON-RPC) at `https://api.tradingcheckup.com/aikit/mcp`. No sign-up: 10 calls a day per conversation without a key; `list_venues` is always free.

## Add it to your client
```
claude mcp add --transport http aikit https://api.tradingcheckup.com/aikit/mcp
```
Other clients: copy the matching file from `mcp_config/` (Claude Desktop, Cursor, VS Code; `*_with_key.json` adds `Authorization: Bearer pc_...` after you buy credits).

## Minimal client (Python, no dependencies)
```
python mcp_client.py
```
`mcp_client.py` does initialize -> tools/list -> `symbol_spec` -> `check_order` and prints the raw JSON.

## Output captured 9 Dec 2026 15:45 UTC (`out/mcp_client_2026-12-09_1545utc.txt`)
```
initialize HTTP 200 175 ms -> server aikit-trading-checkup 0.5.0
tools/list  HTTP 200 105 ms -> 9 tools: list_venues, venue_facts, symbol_spec, check_bot_code, explain_trading_error, check_order, report_outcome, prop_rules, rate_this_tool
symbol_spec okx BTC-USDT-SWAP -> tick_size 0.1 USDT, lot_step 0.01 contracts, min_order_size 0.01 contracts, contract_value 0.01 BTC, max_leverage 100x
                                 + how_to_round: Decimal ROUND_DOWN snippet; each fact with source_url and read_at
check_order okx BTC-USDT-SWAP buy limit 0.001 @ 50000.05 -> fails_venue_rules: 3 of 5 checked rules not met: tickSz, lotSz, minSz
                                 rules_as_of 2026-12-09T00:05:08Z  snapshot snap_okx_20261209  receipt rcp_ae6a8ab5cdcccb41bc89
```
`out/mcp_demo_calls_2026-12-09_1546utc.log`: six more live calls in one session (MT5 lot below minimum -> 10014; MT5 stops too close -> 10016 with passing values; explain_trading_error 10016; OKX ETH-USDT step/tick; FTMO daily-loss rule; bot code check "4 things found").

## Notes
- Every paid tool's description ends with its price; a 402 reply tells the agent the price and a `top_up_url` a person can open - the agent never pays by itself.
- MetaTrader 5: pass the SymbolInfo values your terminal shows in `spec`; values are checked exactly as given.
- Not a change feed: facts are re-checked daily and dated; the agent must still read `rules_as_of`.
Docs: https://tradingcheckup.com/aikit/?ref=sm.gh.mcp  (MIT licence)
