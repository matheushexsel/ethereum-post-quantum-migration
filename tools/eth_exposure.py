#!/usr/bin/env python3
"""Report whether Ethereum addresses have revealed their public keys.

    python3 tools/eth_exposure.py --rpc https://your-node.example 0xabc... 0xdef...

Uses only eth_getCode, eth_getBalance, eth_getTransactionCount and eth_call.
The classification logic is unit tested with a simulated node; this script
has not been run against a live endpoint by the authors.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pqeth.exposure import assess, http_rpc  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--rpc", required=True, help="JSON-RPC endpoint URL")
    parser.add_argument("addresses", nargs="+")
    args = parser.parse_args()
    rpc = http_rpc(args.rpc)
    print(json.dumps([assess(rpc, a).to_dict() for a in args.addresses], indent=2))


if __name__ == "__main__":
    main()
