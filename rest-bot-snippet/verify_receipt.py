#!/usr/bin/env python3
"""Verify an AIKIT rules-snapshot receipt offline: GET the receipt, GET the public key, check the ed25519 signature.
Usage: python verify_receipt.py rcp_ae6a8ab5cdcccb41bc89      (needs: pip install cryptography)
Nothing is sent to any exchange; no key or account needed. MIT licence."""
import json, base64, sys, urllib.request
from cryptography.hazmat.primitives.asymmetric import ed25519
BASE = "https://api.tradingcheckup.com/v1/aikit"
def get(path):
    with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "aikit-verify-receipt/1.0"}), timeout=30) as r: return json.load(r)
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
rid = sys.argv[1] if len(sys.argv) > 1 else "rcp_ae6a8ab5cdcccb41bc89"
rc, pk = get(f"/receipts/{rid}"), get("/public-key")
sig = rc["signature"]; body = {k: v for k, v in rc.items() if k != "signature"}
assert sig["public_key"] == pk["public_key"] and sig["key_id"] == pk["key_id"], "receipt key differs from the published public key"
ed25519.Ed25519PublicKey.from_public_bytes(base64.b64decode(pk["public_key"])).verify(base64.b64decode(sig["value"]), canon(body))
s = rc["snapshot"]
print(f"VERIFIED ed25519 key_id={sig['key_id']} receipt={rid}\nsnapshot venue={s['venue']} fetched_at={s['fetched_at']} symbols={s['symbols']} sha256={s['sha256']}\nsources={s['sources']}")
