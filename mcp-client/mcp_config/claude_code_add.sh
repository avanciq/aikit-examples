# Claude Code CLI (keyless free tier):
claude mcp add --transport http aikit https://api.tradingcheckup.com/aikit/mcp
# with a prepaid key:
claude mcp add --transport http aikit https://api.tradingcheckup.com/aikit/mcp --header "Authorization: Bearer pc_YOUR_PREPAID_KEY"
# then in a chat: "Check this order against OKX rules before I send it: buy 0.001 BTC-USDT-SWAP limit 50000.05"
