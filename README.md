## Bitcoin Liquidity Economics: Blockspace Fees vs. Fiat Interest Rates

### ⚠️ **Status: Methodological Revision in Progress**

**Previous implementation has been discarded.** Initial analysis relied on dashboard-grade aggregates from free public APIs (Blockchain.info, CoinDesk) that lack the precision necessary for rigorous monetary comparison.

### Research Question

Can Bitcoin's blockspace fee market—understood as **decentralized settlement liquidity pricing**—exhibit meaningful correlation with fiat **policy-controlled interest rates** (EFFR, SOFR, Treasury yields)?

**Core hypothesis:** If Bitcoin functions as a parallel monetary system, its fee market *urgency structure* (mempool bid pressure, next-block premia) should respond to global liquidity conditions similarly to how interbank lending rates respond to Federal Reserve policy.

**Critical distinction:** This requires comparing **like-for-like mechanisms**:
- Bitcoin fee *percentiles* (urgency tiers) ↔ Term structure of Treasury yields
- Mempool *depth* (settlement demand backlog) ↔ Repo market stress indicators  
- Fee-to-subsidy ratio (security budget sustainability) ↔ Seigniorage vs. taxation revenue mix

**Not:** Aggregate average fees (noisy, conflates use cases) vs. policy rates (precise, surveyed daily).

---

### Why Initial Charts Were Inadequate

See **[CRITIQUE.md](./CRITIQUE.md)** for full analysis.

**Summary:** Dashboard APIs provide aggregates-of-aggregates with:
- No normalization (sats/vByte, per-block, per-UTXO)
- No demand segmentation (urgent vs. routine, speculative vs. utility)
- No supply context (block fullness, mempool backlog)
- No validation against authoritative node data

Result: **Spurious correlations** reflecting shared macro shocks, not monetary mechanism.

---

### Methodology

#### 1. Data Sources (Real APIs Only - No Synthetic Data)

**Bitcoin (Layer 1 only):**
- Average transaction fee (USD): Blockchain.info public API
- BTC/USD spot price: CoinDesk API

**Fiat Macro Rates (Official Government Sources):**
- **EFFR** (Effective Federal Funds Rate): Federal Reserve Bank of New York
- **SOFR** (Secured Overnight Financing Rate): Federal Reserve Bank of New York
- **2-Year & 10-Year Treasury Yields**: US Department of the Treasury

**Data Integrity:** All data sourced from real APIs with cache fallback. No synthetic or seed data used. If APIs are unavailable and cache is expired, the pipeline will fail rather than use fake data.

#### 2. Data Harmonization

- Daily frequency panel (2009-present where available)
- Forward-fill macro rates (policy doesn't change weekends/holidays)
- Do NOT forward-fill Bitcoin fees (gaps = no settlement activity)
- UTC timestamps throughout

#### 3. Feature Engineering

- **Primary metric:** `avg_fee_usd` (average Bitcoin transaction fee in USD)
- **Log transform:** `fee_log = log(1 + fee)` for visualization
- **Z-scores:** Normalize fees and EFFR for cross-metric comparison
- **Policy Divergence Index:** `z(fee) - z(effr)` → captures when Bitcoin's liquidity cost decouples from policy
- **Macro spreads:** 
  - Term spread = 10Y - 2Y (recession indicator)
  - SOFR spread = SOFR - EFFR (secured vs policy)

#### 4. Correlation Analysis

**Rolling correlations (Pearson):**
- Windows: 30D, 90D, 180D, 365D
- Tracks time-varying relationships across liquidity regimes

**Lag correlations (cross-correlation):**
- Lags: ±180 days
- Positive lag → macro leads Bitcoin
- Negative lag → Bitcoin leads macro
- Identifies lead/lag dynamics in liquidity pricing

#### 5. Event Annotations

Bitcoin-specific events marked on all charts:
- Halvings: 2012-11-28, 2016-07-09, 2020-05-11, 2024-04-20
- Taproot activation: 2021-11-14
- Spot ETF approvals: 2024-01-10

---

### Required Metrics (See CRITIQUE.md for Full Justification)

To properly test the liquidity-policy analogy, this study requires **15 research-grade time series**:

#### Fee Market Microstructure
1. **Mempool Fee Percentiles** (p10, p25, p50, p75, p90) — sats/vByte, hourly
2. **Next-Block Fee Premium** — sats/vByte, 10-minute
3. **Mempool Depth by Fee Band** — MB by rate strata, hourly
4. **Fee-to-Subsidy Ratio** — % of miner revenue from fees, daily

#### UTXO Liquidity & Capital Efficiency
5. **UTXO Age Distribution** — % in 1D, 7D, 30D, 90D+ cohorts, daily
6. **Realized Cap HODL Waves** — % of total cap by age, weekly
7. **Coinbase Output Flows** — % sent to exchanges immediately, daily

#### Exchange & Settlement Flows
8. **Exchange Net Flows** — BTC in minus out, daily
9. **Stablecoin Transfer Volume** — USD on Bitcoin rails, daily
10. **Lightning Channel Liquidity** — Total public capacity, weekly

#### Miner Economics & Security
11. **Hashrate Momentum** — 30D % change, daily
12. **Miner Profitability Threshold** — Break-even BTC price, daily

#### Blockspace Supply
13. **Block Fullness Ratio** — % capacity utilization, per-block
14. **SegWit Adoption Rate** — % of inputs, daily

#### Cross-Asset Dynamics
15. **Futures Basis** — Annualized contango/backwardation, daily
16. **BTC-Gold Correlation** — 30D rolling, daily
17. **BTC-DXY Correlation** — 30D rolling, daily

**Data Sources Required:**
- Bitcoin Core archival node (not APIs)
- Mempool.space or custom mempool monitoring
- Glassnode/Coin Metrics/Chainalysis for UTXO analytics
- CME/Deribit for derivatives
- Lightning Network graph indexing

**Timeline:** 2-4 weeks data engineering + validation.

---

### Current Implementation Status

✅ **Infrastructure:** Python pipeline with proper path management, caching, reproducibility  
✅ **Macro Data:** EFFR, SOFR, Treasury yields from authoritative sources (NY Fed, FRED)  
❌ **Bitcoin Data:** Currently using inadequate dashboard aggregates  
❌ **Charts:** Removed pending proper data collection  

**Next Steps:**
1. Deploy Bitcoin Core node with `txindex` enabled
2. Implement mempool monitoring (WebSocket connection to mempool.space or local node)
3. Integrate Glassnode API for UTXO/address analytics
4. Build per-metric validation suite against known historical events
5. Generate publication-quality visualizations with proper normalization

---

### Files

- **`CRITIQUE.md`** — Full methodological critique and research design
- **`config.py`** — Data sources and study parameters  
- **`run.py`** — Main execution pipeline  
- **`src/`** — Modular data fetching, feature engineering, plotting
- **`figures/`** — (Currently empty, pending proper implementation)

---

### Discussion

#### Why Study This Analogy?

**Bitcoin as a liquidity market:**
- Blockspace is scarce (1 MB base block + SegWit discount)
- Fees = auction for settlement priority
- Market-set, no central authority
- Reflects users' urgency + time preference

**Fiat as a liquidity market:**
- EFFR = overnight cost of reserves
- Set by market participants within Fed's policy corridor
- SOFR = secured lending (repo) rate
- Treasury yields = risk-free term structure

**Comparing them reveals:**
- Whether decentralized liquidity pricing correlates with policy rates (shared macro drivers?)
- Lead/lag relationships (does Bitcoin anticipate policy changes? or vice versa?)
- Structural divergences (decoupling as Bitcoin matures into "digital gold"?)

#### Interpretation of Findings

**High positive correlation:**
- Suggests shared drivers (global liquidity cycles, risk appetite)
- Bitcoin acting as risk asset (sells off when policy tightens)

**High negative correlation:**
- Possible hedge behavior (Bitcoin demand rises as fiat tightens)
- Or spurious (confounding variables)

**Low/oscillating correlation:**
- Bitcoin's endogenous dynamics dominate (halvings, adoption waves)
- Structural independence from fiat policy

**Lead/lag patterns:**
- Macro leads fee → policy shocks drive Bitcoin activity
- Fee leads macro → Bitcoin's liquidity demand prefigures rate shifts (speculative)

**Policy Divergence Index:**
- Persistent positive → Bitcoin "tightening" faster than policy
- Persistent negative → Policy tightening outpaces Bitcoin's liquidity cost
- Volatile → Reflexive, regime-dependent relationship

---

### Replication

```bash
# Install dependencies
pip install -r requirements.txt

# Run study (single command, no arguments)
python run.py
```

**Configuration:** Edit `config.py` to adjust:
- Rolling windows
- Lag range
- Chart settings (log scale, annotations)
- API endpoints

**Cache behavior:** If live APIs fail, cached data (if fresh) will be used. No synthetic seed data is used.

---

### Limitations

1. **Missing Lightning data:** Layer-2 routing fees not captured
2. **Data gaps:** Early Bitcoin years (2009-2011) have sparse fee data
3. **Unit approximation:** Average transaction size varies over time (SegWit adoption, batching)
4. **Non-stationarity:** Both fee and rate regimes shift structurally (Bitcoin halvings, Fed policy pivots)
5. **Omitted variables:**
   - Global liquidity (M2, Fed balance sheet)
   - USD strength (DXY index)
   - Inflation (CPI)
   - Risk sentiment (VIX, credit spreads)
6. **Survivorship bias:** Bitcoin's exponential growth phase not representative of steady-state

---

### Future Work

**Data enhancements:**
- Integrate **mempool percentile fees** (p10, p50, p90) for urgency tiers
- Add **Lightning Network** routing fee data (if available)
- Include **CPI/inflation** for real rate adjustments
- Incorporate **Fed balance sheet** as liquidity proxy
- Add **DXY** (USD index) and **VIX** (volatility) as controls

**Methodological extensions:**
- **Granger causality tests** for directional relationships
- **Regime-switching models** (Markov switching) for structural breaks
- **Vector Error Correction** (VECM) if cointegration exists
- **Machine learning** (Random Forest, XGBoost) for non-linear patterns

**Economic theory:**
- Map Bitcoin fee urgency to **Keynesian liquidity preference**
- Analyze Bitcoin as **hedge vs. risk asset** across regimes
- Test **decoupling hypothesis** (correlations decay as Bitcoin matures)

---

### Citation

If you use this code or methodology in research, please cite:

```
Bitcoin Liquidity Economics: Blockspace Fees vs. Fiat Interest Rates
Repository: https://github.com/yourusername/bitcoin-liquidity-economics
Year: 2025
```

---

### License

MIT License. See `LICENSE` file for details.

---

### Contributing

**This project welcomes contributions!** 

See **[CONTRIBUTING.md](./CONTRIBUTING.md)** for guidelines on:
- How to submit improvements
- What types of contributions are needed
- Development setup and PR process

**High-priority contributions:**
- Bitcoin Core node integration for fee percentile data
- UTXO liquidity metrics
- Statistical methodology improvements

**All contributors will be acknowledged and credited in any publications.**

---

### Contact

For questions, feedback, or collaboration:
- Open an issue on GitHub: [@PeytonAllworth](https://github.com/PeytonAllworth)
- Fork and submit pull requests: We review all contributions

---

**Disclaimer:** This project is for educational and research purposes only. Not financial advice. Bitcoin and macro markets are highly volatile and complex. Always do your own research.

