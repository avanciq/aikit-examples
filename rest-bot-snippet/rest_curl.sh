#!/usr/bin/env bash
# AIKIT REST - keyless free tier (no sign-up). Paid: add -H "Authorization: Bearer pc_..." (prepaid credits, 1 credit = US$0.01 per successful call).
# Docs: https://tradingcheckup.com/aikit/   OpenAPI: https://tradingcheckup.com/openapi.json
# Information only, not financial advice. Nothing here places an order.
set -u
API=https://api.tradingcheckup.com
UA="aikit-examples/1.0"   # internal tag for our own test runs; drop it in your code
H='Content-Type: application/json'

echo "### 1. Which exchanges / topics are covered (free)"
curl -s -A "$UA" "$API/v1/aikit/venues" | python3 -c 'import sys,json;d=json.load(sys.stdin);v=d["answer"]["venues"];print(len(v),"venues:",", ".join(k+"("+str(x["facts"])+" facts)" for k,x in v.items()))'

echo; echo "### 2. Symbol rules: OKX BTC-USDT-SWAP tick / lot / min (1 credit). REST needs a key for this tool: free trial key = POST /v1/aikit/trial (200 credits / 14 days, one per network per 30 days); keyless MCP gets 10/day"
echo "    (free trial key request shown, answer below; if this network already used its trial you see that message)"
curl -s -A "$UA" -X POST "$API/v1/aikit/trial" -H "$H" -d '{}' | head -c 400; echo
echo "    export AIKIT_KEY=akt_...; then: curl -H \"Authorization: Bearer \$AIKIT_KEY\" \"$API/v1/aikit/symbol?venue=okx&symbol=BTC-USDT-SWAP\""
echo "    keyless answer today:"
curl -s -A "$UA" "$API/v1/aikit/symbol?venue=okx&symbol=BTC-USDT-SWAP" | python3 -m json.tool | head -60

echo; echo "### 3. Explain an exchange error code: Binance -1013 (1 credit; key or MCP keyless - REST keyless answer shown)"
curl -s -A "$UA" -X POST "$API/v1/aikit/error" -H "$H" -d '{"venue":"binance","code":"-1013","message":"Filter failure: LOT_SIZE"}' | python3 -m json.tool | head -50

echo; echo "### 4. Pre-order rule check: would this order be rejected? (1 credit; failed calls are free)"
curl -s -A "$UA" -X POST "$API/v1/aikit/order-check" -H "$H" \
  -d '{"venue":"okx","symbol":"BTC-USDT-SWAP","side":"buy","type":"limit","qty":0.001,"price":50000.05}' \
  | python3 -c '
import sys,json;a=json.load(sys.stdin)
print("result:",a.get("result"),"|",a.get("summary"));print("rules_as_of:",a.get("rules_as_of"))
for c in a.get("checks",[]):
    if c.get("status")!="pass": print(" ",c.get("status").upper(),c.get("rule_id"),"you:",c.get("your_value"),"venue:",c.get("venue_values"),"pass with:",c.get("values_that_pass"),"venue error:",(c.get("venue_error") or {}).get("code"))
print("receipt:",(a.get("rules_snapshot") or {}).get("receipt_id"))
print("free calls left today:",(a.get("free_trial") or {}).get("calls_left_today"))'

echo; echo "### 5. Public key to verify receipts offline (free)"
curl -s -A "$UA" "$API/v1/aikit/public-key"
echo
