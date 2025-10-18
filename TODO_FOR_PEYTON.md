# TODO List for Peyton: Next Steps for Rigorous Bitcoin Policy Analysis

## Overview

You have **3 paths forward** to get research-grade Bitcoin data for this study:

1. **Partner with existing research groups** (fastest, best for credibility)
2. **Run your own Bitcoin node** (most control, moderate cost)
3. **Use commercial APIs** (easiest, ongoing costs)

---

## Path 1: Reach Out to Research Groups (REALISTIC EXPECTATIONS)

### What They'll Actually Do (Probably)
**Reality check:** If you're not publishing academic research or affiliated with a university, MIT DCI and Chaincode are unlikely to give you direct access to their infrastructure or spend significant time helping.

**What you might get:**
- Pointers to public datasets they've published
- Links to their GitHub repos with data processing scripts
- Brief answers to specific technical questions (if you're lucky)
- Recommendations for which APIs or tools to use

**What you won't get:**
- Direct RPC access to their Bitcoin nodes (security/cost reasons)
- Mentorship or collaboration (they're focused on their own research)
- Custom data exports or analysis (unless you're a formal research partner)

### Why Bother Reaching Out Then?

**Because:** They might point you to shortcuts you didn't know existed:
- "Oh, just use mempool.space's free API for that"
- "Here's a GitHub repo with 5 years of fee percentile data we published"
- "Check out this open-source tool that does exactly what you need"

### Organizations to Contact

#### **MIT Digital Currency Initiative (DCI)**
**Contact:** https://dci.mit.edu/get-involved  
**Email:** dci@media.mit.edu  
**Key People To Email:**
- Neha Narula (Director)
- Tadge Dryja (Research Scientist)
**Realistic ask:**
```
Subject: Question About Bitcoin Fee Data Sources

Hi,

I'm exploring the relationship between Bitcoin blockspace fees and fiat 
interest rates as a hobby project. I've read DCI's work on fee markets 
and realized my current approach (using Blockchain.info aggregates) is 
inadequate.

Quick question: Do you have any public datasets or recommend specific 
tools/APIs for getting research-grade fee percentile data? Or should I 
just run my own node with txindex?

Not looking for collaboration—just trying to avoid reinventing the wheel 
if DCI has already published something I'm missing.

Thanks,
Peyton

GitHub: [your repo if you want feedback]
```

**Best case response:** "Check out our GitHub, we published fee data here: [link]"  
**Worst case:** No response (they're busy)  
**Most likely:** "Run your own node or use Glassnode API" 

---

#### **Chaincode Labs**
**Contact:** https://chaincode.com  
**Email:** hello@chaincode.com  
**Key People:**
- Alex Morcos (Co-founder, fee market expert)
- Suhas Daftuar (Bitcoin Core contributor)

**Why contact them:** They built Bitcoin Core's fee estimation algorithms. They might have published tools/scripts you can use.

**Realistic ask:**
```
Subject: Question About Fee Estimation Tools

Hi,

I'm doing a hobby analysis comparing Bitcoin fee dynamics to fiat interest 
rates. I see Chaincode contributed heavily to Bitcoin Core's fee estimation 
logic.

Have you published any scripts or tools for extracting per-block fee percentiles 
from a Bitcoin Core node? Or should I just write my own RPC queries?

Not looking for data access—just checking if there are existing tools before 
I build from scratch.

Thanks,
Peyton
```

**What they'll probably say:** "Run your own node and use these RPC calls: [list]"  
**Or:** "Check out this GitHub repo where we open-sourced some tools"  
**Or:** (no response—they're focused on Bitcoin Core development)

---

#### **Glassnode (Academic Program)**
**Contact:** https://glassnode.com/pricing  
**Email:** support@glassnode.com  

**Ask about:**
- Academic/research tier pricing (often 50-80% discount)
- University email domain discount
- Bitcoin Policy Institute affiliation discount

**Metrics available:**
- Fee percentiles (exact what you need)
- UTXO age bands (HODL waves)
- Exchange flows
- Miner revenue breakdown
- Realized cap metrics

**Cost:** ~$200-400/month with academic discount (vs. $800+ retail)

---

## Path 2: Run Your Own Bitcoin Node (BEST FOR HOBBY PROJECTS)

### Why This Is Actually Your Best Option

**For a curiosity-driven hobby project, this is more realistic than trying to partner with research groups.**

**Advantages:**
- Complete control—no one to ask permission from
- Learn how Bitcoin actually works at a deep level
- Free (after initial setup)—no monthly API costs
- You can experiment and iterate without constraints

**One-time costs:**
- 1TB external SSD: ~$80 (if using existing computer)
- Or VPS: $40-80/month (but you can cancel anytime)

**Time investment:**
- Setup: 2-3 hours
- Initial sync: 1-3 days (mostly automated, just waiting)
- Learning curve: 1-2 weeks to get comfortable with RPC calls

---

## Path 2: Run Your Own Bitcoin Node (DETAILED STEPS)

### Infrastructure Requirements

**Hardware:**
- **Storage:** 1TB SSD (Bitcoin blockchain ~600GB, growing ~60GB/year)
- **RAM:** 4GB minimum, 8GB recommended
- **CPU:** Modest (even Raspberry Pi 4 works)
- **Network:** Stable connection, ~20GB/month upload

**Where to run:**
1. **Local (home computer/server):** $0/month, most control
2. **VPS (Linode, DigitalOcean):** $40-80/month
3. **Specialized (Voltage, Luna Node):** $50-150/month, Bitcoin-optimized

### Step 1: Install Bitcoin Core

```bash
# macOS
brew install bitcoin

# Or download from bitcoin.org/en/download
# Verify GPG signatures (critical!)
```

**Configuration (`~/.bitcoin/bitcoin.conf`):**
```ini
# Enable transaction index (required for historical fee analysis)
txindex=1

# Enable RPC server for your Python scripts
server=1
rpcuser=peyton_research
rpcpassword=CHANGE_THIS_STRONG_PASSWORD
rpcallowip=127.0.0.1

# Enable fee estimation histograms
debug=estimatefee

# Store mempool on shutdown (preserve data)
persistmempool=1

# Enable ZMQ for real-time notifications
zmqpubrawblock=tcp://127.0.0.1:28332
zmqpubrawtx=tcp://127.0.0.1:28333
```

**Start syncing:**
```bash
bitcoind -daemon

# Monitor progress
bitcoin-cli getblockchaininfo
# Will show: blocks, verificationprogress

# Initial sync takes 1-3 days
```

---

### Step 2: Connect This Project to Your Node

**Install Python Bitcoin RPC library:**
```bash
cd /Users/peytonallworth/projects/blockspace-fees-vs-fiat-rates
source venv/bin/activate
pip install python-bitcoinrpc python-bitcoinlib zmq
```

**Create new file: `src/data/bitcoin_node.py`**
```python
"""
Direct Bitcoin Core node integration.
Replaces src/data/bitcoin.py dashboard API calls.
"""

from bitcoinrpc.authproxy import AuthServiceProxy
import pandas as pd
from datetime import datetime, timedelta

# Configure connection
RPC_USER = "peyton_research"
RPC_PASSWORD = "your_password_from_bitcoin.conf"
RPC_HOST = "127.0.0.1"
RPC_PORT = 8332  # default mainnet RPC port

def get_node_connection():
    """Connect to local Bitcoin Core node."""
    rpc_url = f"http://{RPC_USER}:{RPC_PASSWORD}@{RPC_HOST}:{RPC_PORT}"
    return AuthServiceProxy(rpc_url)

def get_fee_percentiles_for_block(block_height: int) -> dict:
    """
    Extract fee rate percentiles from a single block.
    Returns: {p10, p25, p50, p75, p90} in sats/vByte
    """
    rpc = get_node_connection()
    
    # Get block hash for height
    block_hash = rpc.getblockhash(block_height)
    
    # Get full block with transactions
    block = rpc.getblock(block_hash, 2)  # verbosity=2 includes tx details
    
    # Extract fee rates for each transaction
    fee_rates = []
    for tx in block['tx'][1:]:  # Skip coinbase
        if 'fee' in tx and 'vsize' in tx:
            fee_sats = tx['fee'] * 1e8  # BTC to satoshis
            fee_rate = fee_sats / tx['vsize']
            fee_rates.append(fee_rate)
    
    if not fee_rates:
        return None
    
    # Calculate percentiles
    import numpy as np
    return {
        'block_height': block_height,
        'timestamp': block['time'],
        'p10': np.percentile(fee_rates, 10),
        'p25': np.percentile(fee_rates, 25),
        'p50': np.percentile(fee_rates, 50),
        'p75': np.percentile(fee_rates, 75),
        'p90': np.percentile(fee_rates, 90),
        'tx_count': len(fee_rates),
        'block_size': block['size'],
        'block_weight': block['weight']
    }

def get_historical_fees(start_date: str, end_date: str) -> pd.DataFrame:
    """
    Scan blockchain for fee data between dates.
    WARNING: This is SLOW (1 block/sec). Run overnight.
    """
    rpc = get_node_connection()
    
    # Convert dates to block heights (approximately)
    current_height = rpc.getblockchaininfo()['blocks']
    # Bitcoin: ~144 blocks/day since genesis
    
    results = []
    # Scan every Nth block (e.g., every 6 blocks = 1 hour)
    for height in range(start_height, end_height, 6):
        data = get_fee_percentiles_for_block(height)
        if data:
            results.append(data)
        
        if height % 1000 == 0:
            print(f"Progress: {height}/{end_height}")
    
    return pd.DataFrame(results)
```

**Update `config.py`:**
```python
# Add Bitcoin node configuration
BITCOIN_NODE = {
    'enabled': True,  # Set False to use APIs
    'rpc_user': 'peyton_research',
    'rpc_password': 'your_password',
    'rpc_host': '127.0.0.1',
    'rpc_port': 8332,
}

# If node disabled, fall back to APIs
BITCOIN_SOURCES = {
    'mempool_api': 'https://mempool.space/api/v1/mining/blocks/fee-rates/all',
    # ... existing API sources
}
```

**Update `src/data/bitcoin.py` to check config:**
```python
from config import BITCOIN_NODE

def fetch_bitcoin_data():
    if BITCOIN_NODE['enabled']:
        # Use local node
        from .bitcoin_node import get_historical_fees
        return get_historical_fees(start_date, end_date)
    else:
        # Use existing API fallback
        return fetch_from_apis()
```

---

### Step 3: Monitor Mempool in Real-Time

**For current fee rates, connect to node's ZMQ stream:**

```python
# src/data/mempool_monitor.py
import zmq
import json

def stream_mempool_fees():
    """
    Subscribe to Bitcoin node's ZMQ stream for real-time mempool.
    Accumulate transactions, calculate percentiles every 10 minutes.
    """
    context = zmq.Context()
    socket = context.socket(zmq.SUB)
    socket.connect("tcp://127.0.0.1:28333")  # from bitcoin.conf
    socket.setsockopt_string(zmq.SUBSCRIBE, "rawtx")
    
    mempool_txs = []
    
    while True:
        msg = socket.recv_multipart()
        # Parse transaction, extract fee rate
        # Add to mempool_txs
        
        # Every 10 minutes, calculate percentiles and save
        if len(mempool_txs) > 0:
            calculate_and_save_percentiles(mempool_txs)
```

---

## Path 3: Commercial APIs (Easier but Ongoing Cost)

### Option A: Mempool.space API (Free + Paid Tiers)

**Free Tier:**
- Current mempool fee percentiles: `GET /api/v1/fees/mempool-blocks`
- Recent blocks: `GET /api/v1/mining/blocks/fee-rates/24h`

**Paid Tier ($100-300/month):**
- Historical data back to 2017
- Higher rate limits
- Priority support

**To integrate:**
```python
# src/data/mempool_api.py
import requests

def get_mempool_fees():
    """Get current fee percentiles from mempool.space."""
    url = "https://mempool.space/api/v1/fees/recommended"
    response = requests.get(url)
    data = response.json()
    
    return {
        'fastest': data['fastestFee'],      # Next block
        'halfHour': data['halfHourFee'],    # ~3 blocks
        'hour': data['hourFee'],            # ~6 blocks
        'economy': data['economyFee'],      # When mempool clears
        'minimum': data['minimumFee']       # Minimum relay fee
    }
```

---

### Option B: Glassnode API

**Best for:** UTXO metrics, miner flows, exchange netflows

**Setup:**
```bash
pip install glassnode
```

```python
# src/data/glassnode_api.py
from glassnode import GlassnodeClient

client = GlassnodeClient(api_key="YOUR_API_KEY")

# Fee percentiles
fees = client.get_data(
    metric="fees/fee_percentile_p50",
    asset="BTC",
    frequency="24h",
    start_date="2020-01-01"
)

# UTXO age distribution
utxo_age = client.get_data(
    metric="supply/utxo_age_distribution",
    asset="BTC",
    frequency="24h"
)

# Exchange netflow
netflow = client.get_data(
    metric="exchanges/net_flows_total",
    asset="BTC",
    frequency="24h"
)
```

**Cost:** $200-400/month (academic), $800+/month (commercial)

---

### Option C: Coin Metrics API

**Best for:** Institutional-grade validated data

**Similar to Glassnode but with:**
- More rigorous data validation
- Longer historical coverage
- Better documentation
- Higher cost ($1000+/month)

**API:** https://docs.coinmetrics.io/api

---

## Recommended Path for Hobby/Curiosity Projects

### **Just Run Your Own Node + Free APIs**

**Week 1:**
- [ ] Start Bitcoin Core sync (let it run in background)
- [ ] Use Mempool.space free API for current/recent data
- [ ] Build initial charts to see if this is interesting to you

**Week 2-3:**
- [ ] Node should be synced by now
- [ ] Write Python scripts to query your node
- [ ] Start extracting historical fee percentiles

**Week 4+:**
- [ ] Keep iterating on charts
- [ ] Share on Twitter/Nostr if you find something interesting
- [ ] If it gets traction, *then* reach out to research groups

**If You Want to Eventually Publish:**
*Only then* should you contact MIT DCI/Chaincode with actual findings:
- "I analyzed 5 years of fee data and found X correlation with Fed policy"
- Now they have a reason to engage (you've done the work already)
- Much more likely to get collaboration/co-authorship at that point

---

## Immediate Action Items

### This Week (Realistic for Hobby Project)
- [ ] **Decision:** Most likely Path 2 (run your own node) + free Mempool.space API
- [ ] **Order:** 1TB external SSD if using local computer (~$80 on Amazon)
- [ ] **Download:** Bitcoin Core from bitcoin.org
- [ ] **Start sync:** Let it run overnight/weekend (takes 1-3 days)
- [ ] **Optional:** Send quick email to MIT DCI asking about public datasets (low expectations)

### Next Week
- [ ] **Update `config.py`** with chosen data source configuration
- [ ] **Create new module:** `src/data/bitcoin_node.py` OR `src/data/mempool_api.py`
- [ ] **Modify `run.py`** to call new data source
- [ ] **Test data pipeline:** Run `python run.py` and verify metrics populate

### Week 3
- [ ] **Validation:** Compare your data against known benchmarks:
  - 2021-05-19: China mining ban → hashrate drop
  - 2023-12-15: Ordinals launch → fee spike
  - 2024-04-20: Halving → fee structure change
- [ ] **Build first real chart:** Fee percentile term structure vs. Treasury curve
- [ ] **Document methodology:** Write data provenance section

---

## Getting Help

**Bitcoin Core Documentation:**
- RPC API reference: https://developer.bitcoin.org/reference/rpc/
- ZMQ notifications: https://github.com/bitcoin/bitcoin/blob/master/doc/zmq.md

**Python Libraries:**
- python-bitcoinrpc: https://github.com/jgarzik/python-bitcoinrpc
- python-bitcoinlib: https://github.com/petertodd/python-bitcoinlib

**Communities:**
- Bitcoin Stack Exchange: https://bitcoin.stackexchange.com/
- Bitcoin Dev mailing list: https://lists.linuxfoundation.org/mailman/listinfo/bitcoin-dev
- Chaincode Residency (apply!): https://residency.chaincode.com/

**Research Groups Slack/Discord:**
- MIT DCI often has open office hours
- Chaincode hosts regular seminars (remote attendance possible)

---

## Success Criteria

You'll know you're ready for publication when:

✅ **Data Quality:**
- [ ] Fee percentiles validated against mempool.space explorer
- [ ] UTXO age matches known supply distribution
- [ ] Miner flow data aligns with on-chain analysis blogs

✅ **Analytical Rigor:**
- [ ] Charts show clear fee *microstructure* vs. macro rates (not just aggregates)
- [ ] Regime analysis distinguishes QE vs. QT periods
- [ ] Lead/lag analysis accounts for Bitcoin-specific cycles (halvings)

✅ **Peer Validation:**
- [ ] At least one Bitcoin Core contributor reviews methodology
- [ ] Data validated against 2+ independent sources
- [ ] MIT DCI or similar research group endorses findings

✅ **Reproducibility:**
- [ ] All code in GitHub with clear documentation
- [ ] Data sources documented with download dates
- [ ] Analysis pipeline runs end-to-end in < 1 hour

---

## Final Note

**Current state:** You have excellent infrastructure and clear methodology.  
**Missing piece:** Research-grade Bitcoin data.  
**Timeline:** 4-6 weeks to production-quality with chosen data path.

**My honest recommendation for a hobby project:**
1. **This week:** Just start syncing your own Bitcoin node (it's free!)
2. **While it syncs:** Use Mempool.space free API to build initial charts
3. **Skip research group outreach for now**—only reach out if you find something genuinely interesting after analyzing the data yourself
4. **If you want to eventually publish:** Having your own node + preliminary findings makes you a *much* more attractive collaboration partner

This positions you to submit to Bitcoin Policy Institute or present at their events with confidence that the analysis is rigorous, not exploratory dashboarding.

Good luck! 🚀

---

**Questions?** The methodology is solid. The data sources are identified. You're 80% there. Just need to execute on data collection path.

