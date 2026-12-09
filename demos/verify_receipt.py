#!/usr/bin/env python3
"""Verify an AIKIT rules-snapshot receipt offline: fetch the receipt and the published public key, check the ed25519 signature locally.
Usage: verify_receipt.py rcp_...        Needs: pip install cryptography. Nothing else is sent anywhere."""
import base64, json, sys, time, urllib.request
from cryptography.hazmat.primitives.asymmetric import ed25519
API = "https://api.tradingcheckup.com/v1/aikit"
def get(path):
    t = time.time()
    with urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "aikit-examples/1.0"}), timeout=30) as r: return json.load(r), int((time.time() - t) * 1000)
rid = sys.argv[1]
pk, ms = get("/public-key"); print(f"public key {pk['key_id']} ({pk['alg']}) fetched in {ms} ms")
rc, ms = get(f"/receipts/{rid}"); sig = rc["signature"]; body = {k: v for k, v in rc.items() if k != "signature"}
print(f"receipt {rc['receipt_id']} issued {rc['issued_at']} | snapshot {rc['snapshot']['venue']} fetched {rc['snapshot']['fetched_at']} | {rc['snapshot']['symbols']} symbols | sha256 {rc['snapshot']['sha256'][:16]}..")
print("sources:", *rc["snapshot"]["sources"], sep="\n  ")
if sig["public_key"] != pk["public_key"]: sys.exit("FAIL: receipt public key differs from the published key")
canon = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
try:
    ed25519.Ed25519PublicKey.from_public_bytes(base64.b64decode(pk["public_key"])).verify(base64.b64decode(sig["value"]), canon)
    print(f"signature: VERIFIED (ed25519, key {sig['key_id']}) - the rules snapshot has not been altered since {rc['issued_at']}")
except Exception as e: sys.exit(f"signature: FAILED ({type(e).__name__})")
