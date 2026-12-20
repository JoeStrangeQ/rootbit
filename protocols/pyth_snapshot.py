"""Read a Pyth Receiver update from a trusted RPC, without a wallet."""
import argparse
import base64
import hashlib
import json
import struct
import time
import urllib.request

RECEIVER = "rec5EKMGg6MxZYaMdyBfgwp4d5rB9T1VQH5pJv5LtFJ"


def decode(account, feed_id, now):
    if not account or account["owner"] != RECEIVER or account["executable"]:
        raise ValueError("unexpected price account owner or type")
    data, encoding = account["data"]
    if encoding != "base64":
        raise ValueError("expected base64")
    raw = base64.b64decode(data, validate=True)
    if len(raw) != 134 or raw[:8] != hashlib.sha256(b"account:PriceUpdateV2").digest()[:8]:
        raise ValueError("expected PriceUpdateV2")
    if raw[40] != 1 or raw[41:73] != feed_id:
        raise ValueError("expected full verification and configured feed")
    price, conf, exp, updated = struct.unpack_from("<qQiq", raw, 73)
    if exp != -6 or price <= 0 or conf * 100 > price or updated <= 0 or not 0 <= now - updated <= 20:
        raise ValueError("unsupported exponent, invalid price, confidence or age")
    return dict(price=price, confidence=conf, exponent=exp, publish_time=updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("account")
    parser.add_argument("feed_id", type=lambda s: bytes.fromhex(s.removeprefix("0x")))
    parser.add_argument("--rpc", default="https://api.mainnet-beta.solana.com")
    args = parser.parse_args()
    if not args.rpc.startswith("https://"):
        parser.error("expected HTTPS RPC")
    payload = dict(jsonrpc="2.0", id=1, method="getAccountInfo",
                   params=[args.account, dict(encoding="base64", commitment="confirmed")])
    req = urllib.request.Request(args.rpc, json.dumps(payload).encode(), {"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=10) as res:
        account = json.load(res)["result"]["value"]
    print(json.dumps(decode(account, args.feed_id, int(time.time()))))
