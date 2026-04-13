# 🌍 Geopolitical Butterfly Effect Analyzer (ZerveHack v2)

> **How does a Middle East event ripple through energy markets and sector ETFs — and how fast?**
>
> ZerveHack 2026 submission candidate. Event study methodology applied to geopolitical news.

## The Question

When geopolitical news breaks (conflict, sanctions, peace), how does the shock propagate through:

```
📰 News sentiment spike
   ↓ (minutes)
⛽ Energy prices (WTI, Brent)
   ↓ (hours)
✈️ Transportation & Airlines (IYT, JETS)
   ↓ (same day)
🛡️ Defense sector (ITA)
   ↓ (next day)
💰 Broad market risk-off (SPY, XLF)
```

Using Fama (1969) event study methodology, we measure:
- **Abnormal Returns (AR)** — how much each sector moves vs. expected
- **Cumulative Abnormal Returns (CAR)** — total shock magnitude
- **Patell's Z-test** — statistical significance
- **Cross-correlation with lag** — causal chain ordering

## Status

🚧 **Under development** — hackathon deadline 2026-04-29
See [PLAN.md](PLAN.md) for the 18-day execution plan.

## Quick Start (Day 1+)

```bash
# 1. From the repo root, create a fresh venv
cd geopolitical
python3.11 -m venv v2-venv
source v2-venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API keys (see "API Keys" below)
cp .env.example .env
# edit .env with your keys

# 4. Run the app (once ready, after Day 11)
streamlit run app.py
```

## 🔑 API Keys Required (All Free)

**Action required:** Before Day 2, sign up for these free API keys and paste them into `.env` (file will be created during Day 1).

### 1. EIA API (US Energy Information Administration)

- **What for:** WTI / Brent crude oil prices, natural gas, inventory data
- **Signup URL:** https://www.eia.gov/opendata/register.php
- **Time to get:** ~2 minutes (instant email)
- **Rate limit:** 5,000 requests/hour (very generous)
- **Cost:** Free forever
- **Env variable:** `EIA_API_KEY`

**Steps:**
1. Click the link above
2. Fill in name + email + organization ("Personal project")
3. Click submit — key is emailed immediately
4. Paste into `.env` as `EIA_API_KEY=<your_key>`

### 2. Alpha Vantage (Backup for intraday ETF data)

- **What for:** Backup source if yfinance fails. Sector ETF minute-level data.
- **Signup URL:** https://www.alphavantage.co/support/#api-key
- **Time to get:** ~1 minute (instant)
- **Rate limit:** 25 requests/day (free tier) — we use it sparingly as backup
- **Cost:** Free tier sufficient for hackathon
- **Env variable:** `ALPHA_VANTAGE_KEY`

**Steps:**
1. Click the link above
2. Enter email → click "GET FREE API KEY"
3. Key appears on screen
4. Paste into `.env` as `ALPHA_VANTAGE_KEY=<your_key>`

### 3. OpenAI API (primary LLM)

- **What for:** Event classification, narrative generation, causal chain explanation
- **Models used:** `gpt-4o-mini` (bulk classification), `gpt-4o` (quality narratives)
- **User status:** Existing account, **$100 credit, no expiration** ✅
- **Env variable:** `OPENAI_API_KEY`
- **Signup URL:** https://platform.openai.com/api-keys (if needed)
- **Expected usage:** ~$0.9 total (less than 1% of $100 budget)
- **Rate limits:** Tier-dependent, generally generous for our use case

### 4. Anthropic API (Claude) — optional secondary

- **What for:** Optional A/B testing of narrative quality, fallback if OpenAI has issues
- **User status:** Existing account, valid until **2026-04-17**
- **Env variable:** `ANTHROPIC_API_KEY`
- **Not required** for submission — OpenAI is sufficient

### Optional / Not Required

- **HuggingFace Hub:** Public datasets, no key required for downloads
- **Yahoo Finance (yfinance):** No key, free
- **Google News RSS:** No key, free
- **GDELT 2.0:** No key, public data

### `.env.example` File (coming Day 1)

```bash
EIA_API_KEY=your_eia_key_here
ALPHA_VANTAGE_KEY=your_alpha_vantage_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# Optional
LOG_LEVEL=INFO
CACHE_DIR=./data_samples
```

## Project Structure

```
geopolitical/
├── PLAN.md                          ← 18-day execution plan (see §0)
├── README.md                        ← This file
├── requirements.txt                 ← Python dependencies
├── pyproject.toml                   ← Package metadata
├── .env.example                     ← Template for API keys
├── app.py                           ← Streamlit UI (Phase D, Day 11+)
├── pipeline/                        ← Core analysis modules
│   ├── __init__.py
│   ├── data_sources.py              ← EIA, yfinance, News fetchers (Day 2)
│   ├── event_detection.py           ← Sentiment spike → Claude labeling (Day 5)
│   ├── event_study.py               ← CAR, Patell Z-test (Day 3)
│   ├── causal_chain.py              ← Sector lag analysis (Day 4)
│   ├── llm_labeling.py              ← Claude + FinBERT wrappers (Day 5-6)
│   └── realtime.py                  ← Live mode (Day 10)
├── notebooks/
│   ├── 01_methodology_sandbox.ipynb ← Day 4: validate on 1 event
│   ├── 02_historical_backtest.ipynb ← Day 9: 10 events aggregate
│   └── zerve_deployment.ipynb       ← Day 15: Zerve upload
├── data_samples/
│   ├── seed_events.json             ← 10 historical events (Day 1)
│   ├── labeled_events.json          ← Claude output (Day 5, cached)
│   ├── event_narratives.json        ← Story text (Day 5, cached)
│   └── (generated caches)
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_data_sources.py
│   ├── test_event_study.py
│   └── test_causal_chain.py
└── assets/
    ├── demo_script.md               ← Day 17
    ├── screenshots/
    └── hero_image.png
```

## Relationship to v1

**v1 (`../app/`, `../data/`, `../zerve_app/`)**: Original "Prediction Market Bias Detector" — abandoned after 4-critic adversarial review exposed structural flaws (see [../docs/CRITIQUE_REPORT.md](../docs/CRITIQUE_REPORT.md)). Preserved for reference.

**v2 (this directory)**: Complete methodological pivot. Uses standard Fama (1969) event study, multiple data sources, pre-computed Claude intelligence, and Zerve platform-native deployment.

See the root [README.md](../README.md) for the full pivot narrative.

## Judging Criteria Alignment

| Criterion | Weight | v2 Strategy |
|---|---|---|
| Analytical Depth | 35% | Event study + CAR + Patell Z-test — textbook finance methodology |
| End-to-End Workflow | 30% | Zerve Canvas notebook + API Route + Streamlit app (triple deployment) |
| Storytelling & Clarity | 20% | Timeline animation of causal propagation, one-sentence hero |
| Creativity & Ambition | 15% | Three heterogeneous data sources (news, energy, equities) joined causally |

## License

MIT — built for ZerveHack 2026.
