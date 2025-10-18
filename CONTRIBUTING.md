# Contributing to Bitcoin Blockspace Fees vs. Fiat Rates Research

Thank you for your interest in contributing! This project welcomes contributions from the Bitcoin research community.

## 🎯 Project Goal

Analyze whether Bitcoin's blockspace fee market exhibits meaningful correlation with fiat interest rates (EFFR, SOFR, Treasury yields), treating Bitcoin as a parallel monetary system.

## 🤝 How to Contribute

### Types of Contributions Welcome

1. **Data Sources & APIs**
   - Integration with better Bitcoin data sources (mempool.space, your own node, etc.)
   - Additional macro indicators (M2, Fed balance sheet, DXY, VIX)
   - Historical data improvements

2. **Feature Engineering**
   - New derived metrics (UTXO age, realized cap, futures basis)
   - Better normalization techniques
   - Advanced correlation methods (Granger causality, VECM, regime-switching)

3. **Visualizations**
   - Better chart designs
   - Interactive plots (Plotly, Bokeh)
   - Additional analytical views

4. **Documentation**
   - Improved explanations of methodology
   - Better quickstart guides
   - Academic references and citations

5. **Code Quality**
   - Performance optimizations
   - Better error handling
   - Test coverage
   - Type hints

### What We're Looking For

**High priority:**
- ✅ Bitcoin Core node integration (RPC-based data extraction)
- ✅ Mempool fee percentile data (p10, p50, p90)
- ✅ UTXO liquidity metrics
- ✅ Statistical rigor improvements (causality tests, regime detection)

**Medium priority:**
- ⚠️ Lightning Network data integration
- ⚠️ Exchange flow analysis
- ⚠️ Derivatives data (futures basis, funding rates)

**Not needed:**
- ❌ UI/web dashboard (this is a research pipeline, not an app)
- ❌ Real-time alerts or trading signals
- ❌ Price predictions or investment advice

## 🔧 Development Setup

```bash
# Fork the repo on GitHub
# Clone your fork
git clone https://github.com/YOUR_USERNAME/blockspace-fees-vs-fiat-rates.git
cd blockspace-fees-vs-fiat-rates

# Install dependencies
pip install -r requirements.txt

# Run the pipeline
python run.py

# Make your changes
# Test them
# Commit
git add .
git commit -m "Description of your changes"

# Push to your fork
git push origin main

# Open a Pull Request on GitHub
```

## 📋 Pull Request Guidelines

### Before Submitting

- [ ] Code runs without errors (`python run.py` succeeds)
- [ ] New dependencies added to `requirements.txt`
- [ ] Documentation updated if adding new features
- [ ] Commit messages are clear and descriptive

### PR Description Should Include

1. **What does this PR do?**
   - Brief summary of changes

2. **Why is this useful?**
   - How does it improve the research?

3. **How was it tested?**
   - What did you run to verify it works?

4. **Screenshots (if applicable)**
   - For visualization changes, include before/after

### Example PR Template

```markdown
## Summary
Integrates mempool.space API for real-time fee percentile data

## Motivation
Current Blockchain.info aggregates lack precision. Mempool.space provides 
p10/p50/p90 fee rates which better capture liquidity urgency tiers.

## Changes
- Added `src/data/mempool.py` module
- Updated `config.py` with mempool.space endpoint
- Modified `run.py` to fetch mempool data alongside historical

## Testing
- Ran `python run.py` successfully
- Verified mempool percentiles match blockchain.info within 5%
- Generated new charts in `figures/`

## Screenshots
[Attach chart showing improved fee granularity]
```

## 🎓 Academic Standards

This project aims for publication-quality research. Contributions should:

- **Cite sources** for methodologies (include papers/links in comments)
- **Validate data** against known events (2021 NFT spike, 2024 halving)
- **Document assumptions** clearly
- **Avoid spurious correlations** (always check for confounding variables)

## 🚫 Code of Conduct

### Be Respectful
- Critique ideas, not people
- Assume good faith
- Welcome newcomers

### Stay On Topic
- This is a research project, not a Bitcoin advocacy platform
- Avoid price speculation, political debates, or investment advice
- Focus on data, methodology, and analytical rigor

### No Spam
- Don't submit PRs with trivial/cosmetic changes just to pad your GitHub profile
- Quality over quantity

## 🔄 Review Process

**Timeline:**
- Initial review: 1-3 days
- Feedback/iteration: As needed
- Merge decision: When ready

**Maintainer will check:**
1. Does this align with project goals?
2. Is the code quality acceptable?
3. Does it break existing functionality?
4. Is documentation sufficient?

**Possible outcomes:**
- ✅ **Merged** - Great work, thank you!
- 🔄 **Changes requested** - Close, needs minor fixes
- 💬 **Discussion needed** - Good idea, needs design discussion
- ❌ **Closed** - Doesn't fit project scope (no hard feelings!)

## 💡 Ideas & Discussions

**Not ready to code yet?** Open an Issue to discuss:
- Data source suggestions
- Methodological improvements
- Chart design ideas
- Research questions

Label it as `enhancement` or `question`.

## 🙏 Recognition

All contributors will be:
- Listed in README.md acknowledgments
- Credited in any academic publications derived from this work
- Given authorship consideration for substantial contributions

## 📧 Contact

Questions? Open an issue or reach out:
- GitHub: [@PeytonAllworth](https://github.com/PeytonAllworth)
- Issues: https://github.com/PeytonAllworth/blockspace-fees-vs-fiat-rates/issues

---

**Thank you for helping make Bitcoin research more rigorous!** 🚀

