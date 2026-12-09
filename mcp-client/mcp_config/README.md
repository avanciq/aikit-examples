MCP client configs for AIKIT (streamable HTTP, no OAuth, keyless free tier = 10 cheap calls/day per conversation; code checks 3/day).
- claude_desktop_config.json  -> Claude Desktop: Settings > Developer > Edit Config (file claude_desktop_config.json); or Settings > Connectors > Add custom connector with the URL.
- cursor_mcp.json             -> Cursor: ~/.cursor/mcp.json (global) or .cursor/mcp.json (project).  Shape per Cursor docs; GUI not verified from this server (ready2).
- vscode_mcp.json             -> VS Code: .vscode/mcp.json
- claude_code_add.sh          -> Claude Code CLI one-liner (VERIFIED client family: ready2 COMPAT 23/24).
Remove the Authorization header for the free tier. Keys: https://api.tradingcheckup.com/pay/aikit/ (US$5 = 500 calls, US$15 = 2,000; 3-year life).
