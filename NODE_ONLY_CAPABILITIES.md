# Block-level data from Bitcoin Core

A synced Bitcoin Core node with the relevant historical block and undo data can provide the initial fee-market dataset. A separate extraction script is implemented and tested with mocked RPC responses, but has not been run against a live node as part of the revision.

## Run the sample extractor

```bash
python extract_blocks.py --start-height 840000 --end-height 840010
```

The default CSV contains a consecutive sample, not full calendar days. The script validates block continuity and writes atomically, so a failed extraction does not publish a partial file. It requires a synced mainnet node with the necessary historical data; mocked tests do not verify live RPC compatibility.

## A minimal RPC example

On a node that has the selected block available, run:

```bash
bitcoin-cli getblockstats 840000 '["height","blockhash","time","txs","totalfee","subsidy","avgfeerate","feerate_percentiles","total_weight"]'
bitcoin-cli getblock "$(bitcoin-cli getblockhash 840000)" 1
```

Inspect the installed version's RPC help for exact field semantics. The two calls serve different purposes:

| Measurement | Source and units |
|---|---|
| Confirmed block fee total and subsidy | `getblockstats`: satoshis |
| Average fee rate | `getblockstats`: sat/vB |
| Fee-rate percentiles | `getblockstats`: 10th, 25th, 50th, 75th, 90th percentiles by transaction weight |
| Full block weight | `getblock`: weight units, including coinbase |
| Fee share of available block revenue | totalfee / (totalfee + subsidy), when denominator is positive |
| Number of non-coinbase transactions | `txs` minus one |

The `getblockstats.total_weight` field excludes the coinbase transaction, so it is not the full block weight. For block utilization, use the full block weight divided by 4,000,000 weight units. Do not confuse fee share of revenue with the fee-to-subsidy ratio.

Transaction fee rates are fees in satoshis divided by virtual size in vbytes, not by weight units. Do not assume `getblock` with verbosity 2 provides a fee for every transaction and do not silently substitute zero when a fee is unavailable.

## Historical versus live observations

- Confirmed blocks provide information about included transactions, not all transactions that were competing for inclusion.
- `getmempoolinfo` and `getrawmempool true` describe the local node's current mempool; they cannot reconstruct historical global mempool conditions.
- A pruned node may not have all historical data needed for extraction. Check data availability before expanding the sample.
- Transaction indexing is not inherently required for the proposed `getblockstats` extraction; other transaction-level queries may have different requirements.
- Entity-level exchange flows, Lightning channel liquidity and payment volumes cannot be inferred directly from these block statistics.

## Validation and aggregation

First collect a small sample and verify units, heights, block hashes, missing values, and fee totals. Use UTC for daily alignment and document how block timestamps are assigned to dates. A daily average of block-level weighted percentiles is not a true daily transaction-level percentile.

Keep RPC access local or appropriately secured; never commit real credentials. No hardware cost, synchronization time or extraction runtime is assumed.

Reference: [Bitcoin Core 30.0 getblockstats documentation](https://bitcoincore.org/en/doc/30.0.0/rpc/blockchain/getblockstats/). See [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) for the full methodology.
