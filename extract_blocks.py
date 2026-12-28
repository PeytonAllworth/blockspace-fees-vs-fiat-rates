"""Export a consecutive Bitcoin mainnet block sample via local bitcoin-cli.

This separate extraction is the first step toward a fee-rate study. It is
not a complete daily panel: sampling boundaries, timestamp assignment,
aggregation, and independent verification remain research tasks.
"""

import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import tempfile

FIELDS = ["height", "block_hash", "time", "tx_count_non_coinbase", "total_fee_sat",
          "subsidy_sat", "fee_share", "block_weight", "block_utilization",
          "feerate_p10_sat_vb", "feerate_p25_sat_vb", "feerate_p50_sat_vb",
          "feerate_p75_sat_vb", "feerate_p90_sat_vb"]
STATS = ["height", "blockhash", "time", "txs", "totalfee", "subsidy", "feerate_percentiles"]


def rpc_client(executable="bitcoin-cli", datadir=None):
    prefix = [executable]
    if datadir:
        prefix.append(f"-datadir={datadir}")

    def call(method, *args):
        command = prefix + [method] + [str(arg) for arg in args]
        result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=120)
        if method == "getblockhash":
            return result.stdout.strip()
        return json.loads(result.stdout)
    return call


def extract_rows(rpc, start, end):
    if start < 1 or end < start:
        raise ValueError("Expected a valid positive inclusive height range")
    info = rpc("getblockchaininfo")
    if info["chain"] != "main" or info["initialblockdownload"] or info["blocks"] < end:
        raise ValueError("A synced Bitcoin mainnet node with the selected range is required")
    anchor = rpc("getblockhash", end)
    previous = None
    for height in range(start, end + 1):
        block_hash = rpc("getblockhash", height)
        stats = rpc("getblockstats", height, json.dumps(STATS))
        block = rpc("getblock", block_hash, 1)
        if stats["blockhash"] != block_hash or block["hash"] != block_hash or stats["height"] != height:
            raise ValueError(f"Block mismatch at height {height}")
        if previous is not None and block["previousblockhash"] != previous:
            raise ValueError("Block range changed during extraction")
        previous = block_hash
        fee, subsidy, weight, txs = stats["totalfee"], stats["subsidy"], block["weight"], stats["txs"]
        if any(type(v) is not int for v in (fee, subsidy, weight, txs)):
            raise ValueError("Expected integer satoshis, weights and transaction count")
        if fee < 0 or subsidy < 0 or not 0 < weight <= 4_000_000 or txs < 1:
            raise ValueError("Invalid block statistics")
        percentiles = stats["feerate_percentiles"] if txs > 1 else [None] * 5
        if len(percentiles) != 5 or (txs > 1 and
            (any(type(v) is not int or v < 0 for v in percentiles) or sorted(percentiles) != percentiles)):
            raise ValueError("Unexpected fee-rate percentile values")
        yield dict(zip(FIELDS, [
            height, block_hash, stats["time"], txs - 1, fee, subsidy,
            fee / (fee + subsidy) if fee + subsidy else None, weight, weight / 4_000_000, *percentiles,
        ]))
    if rpc("getblockhash", end) != anchor or previous != anchor:
        raise ValueError("Chain tip of sample changed during extraction; retry")


def export(rpc, start, end, output):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Write atomically so RPC errors do not leave a partial dataset.
    temp = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", dir=output.parent,
                                         prefix=output.name+".", delete=False) as handle:
            temp = Path(handle.name)
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(extract_rows(rpc, start, end))
        os.replace(temp, output)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-height", type=int, required=True)
    parser.add_argument("--end-height", type=int, required=True)
    parser.add_argument("--out", type=Path, default=Path("data/processed/block_sample.csv"))
    parser.add_argument("--bitcoin-cli", default="bitcoin-cli")
    parser.add_argument("--datadir")
    args = parser.parse_args()
    export(rpc_client(args.bitcoin_cli, args.datadir), args.start_height, args.end_height, args.out)
    print(f"Saved block sample: {args.out}")
