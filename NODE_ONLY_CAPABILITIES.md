# What You Can Actually Do With Just a Bitcoin Node

## TL;DR

**For your core research question** (Bitcoin fees vs. fiat interest rates), **YES, you can do 80% of it with just your own node.**

The remaining 20% (UTXO analytics, exchange flows) is nice-to-have but not essential for the basic liquidity comparison.

---

## What Bitcoin Core Gives You (Out of the Box)

### Available via RPC (Remote Procedure Call)

```python
# These all work with just bitcoin-cli or Python RPC library
rpc.getblock(block_hash, 2)          # Full block with all transactions
rpc.getblockhash(height)             # Block hash at height
rpc.getblockcount()                  # Current blockchain height
rpc.getmempoolinfo()                 # Current mempool stats
rpc.getrawmempool(True)              # All current mempool transactions
rpc.gettxout(txid, vout)             # UTXO lookup
rpc.getrawtransaction(txid, True)    # Full transaction details
```

### What This Means for Your Metrics

| Metric | Can You Get It? | How? |
|--------|-----------------|------|
| **Per-block average fee** | ✅ YES | Loop through blocks, sum fees, divide by tx count |
| **Per-block fee percentiles** | ✅ YES | Extract all tx fees from block, calculate p10/p50/p90 |
| **Transaction fee rate (sats/vByte)** | ✅ YES | Fee / transaction weight (from raw tx data) |
| **Block fullness ratio** | ✅ YES | Sum of tx weights / max block weight |
| **Fee-to-subsidy ratio** | ✅ YES | Total fees / block subsidy (calculate subsidy from height) |
| **Current mempool fee distribution** | ✅ YES | Query mempool, calculate percentiles |
| **Historical mempool states** | ❌ NO | Bitcoin Core only keeps *current* mempool |
| **UTXO age distribution** | ⚠️ HARD | Requires scanning entire UTXO set + tracking creation time |
| **Exchange deposit/withdrawal flows** | ❌ NO | Requires external address labeling data |
| **Lightning channel capacity** | ❌ NO | Separate network, not in Bitcoin blockchain |

---

## The 5 Core Metrics You Need (All Achievable with Just Your Node)

For comparing Bitcoin blockspace fees to Fed policy rates, you need:

### 1. **Fee Rate Percentiles (sats/vByte) — Per Block**
```python
def get_block_fee_percentiles(rpc, block_height):
    """
    Extract fee rates from a single block.
    Returns: {p10, p25, p50, p75, p90} in sats/vByte
    """
    block_hash = rpc.getblockhash(block_height)
    block = rpc.getblock(block_hash, 2)  # Verbosity 2 = full tx data
    
    fee_rates = []
    for tx in block['tx'][1:]:  # Skip coinbase
        # Fee = sum(inputs) - sum(outputs)
        # Already provided in block data as tx['fee']
        fee_sats = tx['fee'] * 100_000_000  # BTC to sats
        weight = tx['weight']
        vsize = weight / 4  # Virtual bytes
        fee_rate = fee_sats / vsize
        fee_rates.append(fee_rate)
    
    import numpy as np
    return {
        'p10': np.percentile(fee_rates, 10),
        'p50': np.percentile(fee_rates, 50),  # Median
        'p90': np.percentile(fee_rates, 90),
    }
```

**Time to compute:** ~5 seconds per block (if node is synced)  
**Historical data:** Yes, all the way back to genesis block  
**Good enough for research?** YES

---

### 2. **Block Fullness Ratio — Per Block**
```python
def get_block_fullness(rpc, block_height):
    """
    Calculate what % of max block capacity was used.
    Returns: float 0.0-1.0
    """
    block_hash = rpc.getblockhash(block_height)
    block = rpc.getblock(block_hash, 2)
    
    total_weight = sum(tx['weight'] for tx in block['tx'])
    max_weight = 4_000_000  # Bitcoin's max block weight
    
    return total_weight / max_weight
```

**Purpose:** When blocks are 100% full, fees spike. This is your "supply constraint" indicator.

---

### 3. **Fee Revenue % of Miner Income — Per Block**
```python
def get_fee_to_subsidy_ratio(block_height, total_fees_btc):
    """
    How much of miner revenue comes from fees vs. subsidy?
    """
    # Block subsidy halves every 210,000 blocks
    halvings = block_height // 210_000
    subsidy = 50 / (2 ** halvings)  # BTC
    
    fee_percentage = total_fees_btc / (total_fees_btc + subsidy)
    return fee_percentage
```

**Purpose:** Shows Bitcoin's transition from subsidy-funded to fee-funded security.

---

### 4. **Daily Aggregate Metrics**
```python
def get_daily_stats(rpc, date):
    """
    Aggregate all blocks mined on a given date.
    Returns: {avg_fee_rate, median_fee_rate, total_btc_fees, avg_fullness}
    """
    # Bitcoin blocks ~10 minutes = ~144 blocks/day
    # Find first block of the day, iterate through ~144 blocks
    # Calculate aggregate stats
    pass  # (Implementation similar to above)
```

**Purpose:** Match daily frequency of Fed policy rates (EFFR, SOFR, Treasury yields).

---

### 5. **Current Mempool Snapshot (Real-time Demand)**
```python
def get_mempool_snapshot(rpc):
    """
    What fees are people currently bidding?
    """
    mempool = rpc.getrawmempool(True)  # Returns dict of txid -> tx info
    
    fee_rates = []
    for txid, tx_info in mempool.items():
        if 'fees' in tx_info and 'vsize' in tx_info:
            fee_sats = tx_info['fees']['base'] * 100_000_000
            fee_rate = fee_sats / tx_info['vsize']
            fee_rates.append(fee_rate)
    
    import numpy as np
    return {
        'p10': np.percentile(fee_rates, 10),
        'p50': np.percentile(fee_rates, 50),
        'p90': np.percentile(fee_rates, 90),
        'count': len(fee_rates),
    }
```

**Limitation:** Only shows *current* mempool, not historical. But you can log this hourly/daily to build your own time series.

---

## What You CANNOT Get from Your Node Alone

### 1. **Historical Mempool States**
- Bitcoin Core only keeps the current mempool in memory
- Historical data requires continuous monitoring (or using mempool.space API)
- **Workaround:** Start logging mempool snapshots now, use APIs for historical

### 2. **UTXO Age Distribution**
- Bitcoin Core has the full UTXO set, but no built-in age tracking
- You'd need to scan every UTXO and look up when it was created
- **Workaround:** Use Glassnode's "HODL Waves" metric OR build this yourself (complex)

### 3. **Exchange Flow Analysis**
- Requires knowing which addresses belong to exchanges
- This data comes from chain analysis firms (Glassnode, Chainalysis)
- **Workaround:** Use Glassnode API OR ignore this metric (not essential)

### 4. **Lightning Network Data**
- Lightning is a separate Layer 2 network, not in Bitcoin blocks
- Requires separate node/API for Lightning channel data
- **Workaround:** Use 1ml.com API OR ignore for now (focuses on L1)

---

## Recommended Approach: Node + One Free API

### **Your Own Node:** Historical block-level data
```python
# All fee metrics from actual blocks (2009-present)
- Daily fee percentiles (p10, p50, p90)
- Block fullness ratios
- Fee-to-subsidy ratios
```

### **Mempool.space Free API:** Current mempool data
```python
# Real-time demand pressure
- Current mempool fee percentiles
- Recent blocks (last 7 days)
```

**Cost:** $80 one-time (SSD) + $0/month (Mempool.space is free)  
**Complexity:** Moderate (Python + RPC library)  
**Completeness:** 80% of what you need for rigorous analysis

---

## Sample Python Script (10 minutes to write)

```python
# bitcoin_fee_extractor.py
from bitcoinrpc.authproxy import AuthServiceProxy
import pandas as pd
import numpy as np
from datetime import datetime

# Connect to your local node
rpc = AuthServiceProxy("http://your_user:your_pass@127.0.0.1:8332")

def extract_block_fees(block_height):
    """Extract fee data from a single block."""
    block_hash = rpc.getblockhash(block_height)
    block = rpc.getblock(block_hash, 2)
    
    timestamp = block['time']
    date = datetime.fromtimestamp(timestamp).date()
    
    # Calculate fee rates for all transactions (skip coinbase)
    fee_rates = []
    total_fees_btc = 0
    total_weight = 0
    
    for tx in block['tx'][1:]:  # Skip coinbase
        fee_btc = tx.get('fee', 0)
        total_fees_btc += fee_btc
        
        fee_sats = fee_btc * 100_000_000
        weight = tx['weight']
        total_weight += weight
        vsize = weight / 4
        
        if vsize > 0:
            fee_rates.append(fee_sats / vsize)
    
    # Block fullness
    fullness = total_weight / 4_000_000
    
    # Fee percentiles
    if fee_rates:
        p10 = np.percentile(fee_rates, 10)
        p50 = np.percentile(fee_rates, 50)
        p90 = np.percentile(fee_rates, 90)
    else:
        p10 = p50 = p90 = 0
    
    return {
        'date': date,
        'block_height': block_height,
        'total_fees_btc': total_fees_btc,
        'tx_count': len(block['tx']) - 1,
        'block_fullness': fullness,
        'fee_p10': p10,
        'fee_p50': p50,
        'fee_p90': p90,
    }

# Extract 1 year of data (52,560 blocks)
current_height = rpc.getblockcount()
start_height = current_height - 52_560  # ~1 year ago

data = []
for height in range(start_height, current_height):
    if height % 1000 == 0:
        print(f"Processing block {height}/{current_height}")
    
    data.append(extract_block_fees(height))

# Save to CSV
df = pd.DataFrame(data)
df.to_csv('bitcoin_fees_1year.csv', index=False)
print(f"Extracted {len(df)} blocks")
```

**Runtime:** ~2-4 hours for 1 year of data (52,560 blocks)  
**Output:** CSV with daily fee metrics ready to merge with your Fed data

---

## The Bottom Line

### Question: "Do I need special tools?"
**Answer:** No, just Python + your Bitcoin node gets you 80% there.

### Question: "Can I do all this with my own node?"
**Answer:** Yes, for the core research (fees vs. rates). Advanced metrics (UTXO age, exchange flows) would require additional tools, but they're not essential for your initial analysis.

### Question: "What's the minimum viable setup?"
**Answer:**
1. Bitcoin Core node with `txindex=1` ($80 SSD)
2. Python with `python-bitcoinrpc` library (free)
3. Mempool.space API for current data (free)
4. Your existing macro data pipeline (already working)

That's it. No Glassnode subscription, no MIT partnership, no special tools.

---

## Next Steps (This Weekend)

1. **Order 1TB SSD on Amazon** (~$80)
2. **Download Bitcoin Core** from bitcoin.org
3. **Configure `bitcoin.conf`:**
   ```
   server=1
   rpcuser=peyton
   rpcpassword=your_secure_password
   rpcallowip=127.0.0.1
   txindex=1
   ```
4. **Start sync** (takes 1-3 days, let it run)
5. **While waiting:** Adapt the script above to match your pipeline
6. **When synced:** Run the script, generate charts

You'll have research-grade data in a week, total cost $80.

