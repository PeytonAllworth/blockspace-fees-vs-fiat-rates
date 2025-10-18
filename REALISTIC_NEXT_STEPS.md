# Realistic Next Steps for a Hobby Project

## The Honest Truth

You asked: **"What's their incentive to help me? Aren't they just letting me connect to their Bitcoin node?"**

**Answer:** Yes, exactly. And they won't do that for a hobbyist.

### Why MIT DCI / Chaincode Won't Help Much

**What you'd be asking for:**
- Access to their Bitcoin node infrastructure
- Their time to answer questions
- Their validated datasets
- Maybe collaboration/mentorship

**What they're thinking:**
- "We get 50 emails like this per month"
- "We don't have resources to support hobby projects"
- "Security risk letting random people query our nodes"
- "No academic output or published research to justify the time"

**Their actual incentive to help you:** Near zero, unless:
- You're a PhD student at a top university
- You're publishing in academic journals
- You have institutional backing (Bitcoin Policy Institute employment, not just interest)
- You've already done impressive work they want to build on

---

## What You Should Actually Do

### Option A: Just Run Your Own Node (BEST)

**Cost:** $80 one-time (1TB SSD) OR $40/month (VPS)  
**Time:** 3 days to sync, then you're independent  
**Benefit:** You learn how Bitcoin actually works, complete control

**This is the path for:**
- Curiosity-driven exploration
- Learning by doing
- Not having to ask anyone for permission
- Keeping it fun (not bureaucratic)

### Option B: Use Free APIs First

**Mempool.space free tier:**
- Current mempool fee percentiles: Free
- Recent blocks (24h-7d): Free
- Historical data: Limited but enough to validate approach

**Start here to see if you're actually interested** before investing in node hardware.

---

## Revised Timeline (Realistic)

### Week 1: Validate Interest
```
Day 1: Sign up for Mempool.space API, pull current data
Day 2-3: Write simple script to correlate recent fees with Fed rates
Day 4-5: Make one chart. Is this interesting?
Day 6-7: If yes, order hardware. If no, save yourself time/money.
```

### Week 2: Set Up Node (If Still Interested)
```
Day 1: Install Bitcoin Core, configure, start sync
Day 2-7: Let it sync in background while you use Mempool.space API
```

### Week 3+: Iterate
```
- Node is synced
- Write scripts to query your own data
- Build charts that answer YOUR curiosity
- Share on Twitter if interesting
- Maybe then reach out to research groups WITH findings
```

---

## When to Actually Contact Research Groups

**Don't contact them asking for help.**  
**Contact them when you have something to show.**

### Bad Email (What Not To Send):
```
"Hi, I'm curious about Bitcoin fees vs interest rates. 
Can you help me get data? Can I use your node?"
```
**Response rate:** 5%, mostly "good luck, here are some links"

### Good Email (Send After You've Done Work):
```
"Hi, I analyzed 3 years of Bitcoin fee percentiles against Fed policy 
rates using my own node. Found an interesting pattern around QT periods 
(chart attached). Thought this might interest DCI. Would you review 
my methodology?"
```
**Response rate:** 50%+, because you've:
- Done the work already (shows seriousness)
- Have actual findings (gives them something to react to)
- Asked for validation, not free labor
- Demonstrated technical competence

---

## What "Help" from Research Groups Actually Means

If you eventually connect with MIT DCI or Chaincode, here's what "collaboration" realistically looks like:

**Not:**
- ❌ They give you server access
- ❌ They do the data collection for you
- ❌ They mentor you through the process
- ❌ They co-author on a hobby blog post

**Yes:**
- ✅ They review your methodology and point out errors
- ✅ They might share a GitHub repo with relevant code
- ✅ If findings are interesting, co-author on formal publication
- ✅ They might invite you to present at a seminar

**But you have to bring something to the table first.**

---

## Cost-Benefit Analysis

### Research Group Partnership
**Cost:** Time writing emails, waiting for responses, coordinating  
**Benefit:** Credibility boost, maybe access to tools  
**Likelihood:** Low unless you're already established  
**Best for:** Academic publication pipeline

### Your Own Node
**Cost:** $80 one-time or $40/month, 3 days sync time  
**Benefit:** Complete independence, deep learning  
**Likelihood:** 100% (you control it)  
**Best for:** Hobby exploration, learning, iterating freely

### Commercial API (Glassnode)
**Cost:** $200-400/month (if you can get academic pricing)  
**Benefit:** Instant access, validated data  
**Likelihood:** 100% (if you pay)  
**Best for:** Quick prototyping, if budget allows

---

## My Actual Recommendation

### Phase 1: Validate Interest (Week 1, $0 cost)
```python
# Use Mempool.space free API
import requests

# Get current fee rates
fees = requests.get('https://mempool.space/api/v1/fees/recommended').json()

# Get recent Fed rates from your existing pipeline
# Make a simple chart
# Does this scratch your intellectual itch?
```

**If yes → proceed**  
**If no → saved yourself $80 and 3 weeks**

### Phase 2: Set Up Independence (Week 2, $80 cost)
```bash
# Buy 1TB SSD
# Install Bitcoin Core
# Start sync
# Continue using Mempool.space while waiting
```

### Phase 3: Build Something Cool (Week 3+)
```python
# Query your own node
# Build charts that answer your questions
# Share on Twitter/Nostr
# See if anyone cares
```

### Phase 4: Only If It Gets Traction
```
If your charts get attention:
→ Then reach out to research groups
→ They'll be interested because you've proven it's interesting
→ Much easier to get collaboration/validation
```

---

## The Bottom Line

**For a hobby curiosity project:**
- Research groups won't be much help upfront (and that's fine!)
- Running your own node is actually the most fun path
- Start small (free APIs), scale if interesting
- Only invest time in partnerships after you have something worth partnering on

**You're not 80% there like I said before.**  
**You're 40% there.**  
**The missing 60% is:**
- 20%: Getting your own data source (node or API)
- 40%: Actually analyzing it and iterating on charts

But that 60% is the fun part! That's where you learn and discover things.

Don't let lack of institutional partnership stop you. Some of the best Bitcoin research comes from independent hobbyists with their own nodes.

---

## Practical First Step (This Weekend)

```bash
# 1. Test Mempool.space API (5 minutes)
curl https://mempool.space/api/v1/fees/recommended

# 2. If you like the data format, integrate it:
pip install requests
# Update your src/data/bitcoin.py to use this instead of Blockchain.info

# 3. Run your pipeline
python run.py

# 4. Look at outputs. Interesting?
# 5. If yes, order SSD on Amazon
# 6. If no, you're done—saved time and money
```

That's it. Start there.

