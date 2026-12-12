# aikit-examples

Small, runnable examples for [AIKIT by Trading Checkup](https://tradingcheckup.com/aikit/?ref=sm.gh.readme): dated, sourced exchange order rules (tick size, lot step, minimum size and value, fees, rate limits, error codes) for people who build trading bots and AI agents.

**Facts and code checks only, not trade ideas or financial advice.** Nothing here places a live order or asks for exchange keys.

## Folders
| Folder | What it shows |
|---|---|
| [`ccxt-preorder-guard/`](ccxt-preorder-guard/) | `safe_create_order()`: AIKIT `check_order` in front of ccxt `create_order`. Dry run by default, fails open if AIKIT is unreachable. |
| [`mcp-client/`](mcp-client/) | 80-line standard-library MCP client (streamable HTTP) + ready config for Claude Code, Claude Desktop, Cursor and VS Code. |
| [`rest-bot-snippet/`](rest-bot-snippet/) | curl and `requests` snippets, plus `verify_receipt.py` to check a signed rules-snapshot receipt offline (ed25519). |
| [`demos/`](demos/) | Three short scripts: order pre-check over MCP, trading error explainer (Binance, MT5, Bybit, OKX), receipt verification. |
| `aikit_client.py`, `bot_example.py` | The original 40-line client and a round-to-tick/lot pre-trade example (optional exchange testnet step). |

Each folder has an `out/` file captured from a real run on 9 Dec 2026, including what your code sees when the free allowance is used up (HTTP 402 with a top-up link; handle it as "unknown" and fail open).

## Quick start (2 minutes)
```bash
git clone https://github.com/avanciq/aikit-examples && cd aikit-examples/demos
python3 precheck_mcp.py okx BTC-USDT-SWAP buy limit 0.001 50000.05
python3 explain_error.py binance "-1013 Filter failure: LOT_SIZE"
```

## Install in one click
| Client | How |
|---|---|
| Claude Code | `claude mcp add --transport http aikit https://api.tradingcheckup.com/aikit/mcp` |
| Cursor | [Add to Cursor](https://cursor.com/en/install-mcp?name=aikit&config=eyJ1cmwiOiJodHRwczovL2FwaS50cmFkaW5nY2hlY2t1cC5jb20vYWlraXQvbWNwIn0%3D) - or copy [`mcp-client/mcp_config/cursor_mcp.json`](mcp-client/mcp_config/cursor_mcp.json) |
| VS Code / GitHub Copilot | [Install in VS Code](https://insiders.vscode.dev/redirect/mcp/install?name=aikit&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A//api.tradingcheckup.com/aikit/mcp%22%7D) - or copy [`mcp-client/mcp_config/vscode_mcp.json`](mcp-client/mcp_config/vscode_mcp.json) to `.vscode/mcp.json` |
| Claude Desktop | [`mcp-client/mcp_config/claude_desktop_config.json`](mcp-client/mcp_config/claude_desktop_config.json) |
| Gemini CLI | `gemini extensions install https://github.com/avanciq/aikit-gemini-extension` |
| Any MCP client | URL `https://api.tradingcheckup.com/aikit/mcp` (streamable HTTP, no key to start) |

[![AIKIT MCP connector](https://glama.ai/mcp/connectors/com.tradingcheckup/aikit/badges/score.svg)](https://glama.ai/mcp/connectors/com.tradingcheckup/aikit)

## Free use and keys
- No key: 10 calls a day per conversation over MCP; keyless REST covers venues, order check, public key and receipts.
- Free trial key, no sign-up (200 credits or 14 days): `curl -X POST https://api.tradingcheckup.com/v1/aikit/trial`
- Prepaid credits from US$5: https://tradingcheckup.com/pricing/?ref=sm.gh.readme
- MCP server: `https://api.tradingcheckup.com/aikit/mcp` (listed in the official MCP Registry as `com.tradingcheckup/aikit`).

## Limits
Every fact has an official source URL and a read date. Rules can change after they were read; a missing fact is reported as "not covered", never guessed. AIKIT does not check balances, permissions or open orders, and does not say whether to trade.

MIT licence.

## ccxt wrapper: check before you send

[ccxt-order-check](https://github.com/avanciq/ccxt-order-check) wraps a ccxt exchange (Python or Node.js) so every `create_order` is checked against the venue's published rules first; a freqtrade mixin is included. Free and MIT-licensed.
