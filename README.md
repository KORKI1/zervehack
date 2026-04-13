# 🌍 ZerveHack 2026 — Zerve AI Hackathon Submission

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-FF4B4B?logo=streamlit)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-v2%20in%20development-orange)

> **Two-version journey** — an honest record of iteration, adversarial critique, and a methodological pivot for ZerveHack 2026.

---

## 🧭 Quick Navigation

- **🌍 [v2 — Geopolitical Butterfly Effect Analyzer](geopolitical/)** ← **Active submission candidate**
- **📉 v1 — Prediction Market Bias Detector** (this file below) — initial attempt, preserved as evolution record
- **🔥 [4-Critic Adversarial Review](docs/CRITIQUE_REPORT.md)** — why v1 was not enough
- **📋 [v2 18-Day Execution Plan](geopolitical/PLAN.md)** — how we're aiming for Top 3

---

## 🔄 The v1 → v2 Pivot

### v1 (Prediction Market Bias Detector)

Started with [ideation.md](ideation.md)'s #1 idea: detect "irrational exuberance" in Polymarket betting by comparing market-implied probabilities against Google News sentiment. Built a complete Streamlit app with 15/15 pytest passing, published to `main` branch, scaffolded for Zerve deployment.

**Then we ran a 4-critic adversarial review** (critic, scientist, architect, designer — all Opus). The findings ([docs/CRITIQUE_REPORT.md](docs/CRITIQUE_REPORT.md)):

- 🔴 "calibration_gap" was a statistical term misuse
- 🔴 `0.5 + polarity × 0.3` linear mapping had **zero empirical justification**
- 🔴 No historical backtest against resolved markets
- 🔴 TextBlob sentiment is domain-inadequate (2013 movie-review corpus)
- 🔴 Zerve platform integration was scaffold-only, never actually deployed
- 🔴 **Combined estimated score: 3.35/10** → top 45-55% of submissions, not prize territory

### v2 (Geopolitical Butterfly Effect Analyzer)

After reading the critique, we pivoted to ideation.md's #2 idea with a much stronger methodological foundation:

**When geopolitical news breaks in the Middle East, how does the shock propagate through energy markets → sector ETFs → broad equities, and how fast?**

Key upgrades:
| Aspect | v1 | v2 |
|---|---|---|
| Methodology | Ad-hoc linear formula | **Fama (1969) Event Study** with CAR, Patell Z-test |
| Sentiment | TextBlob (2013) | Claude API (Day 1-5, cached) + FinBERT (Day 6+) |
| Validation | None | **10+ historical events** as ground truth backtest |
| Data sources | 2 (Polymarket + Google News) | 4 (HuggingFace + EIA + yfinance + News) |
| Story | "calibration gap" (misnomer) | **Timeline animation** of causal propagation |
| Zerve integration | Env var echo only | **Real Canvas notebook + API Route + App** |
| Target score | 3.35/10 | **~8.2/10** |

**The v2 development is in [`geopolitical/`](geopolitical/).** See [geopolitical/PLAN.md](geopolitical/PLAN.md) for the 18-day execution plan including a Claude API deadline strategy (our access expires 2026-04-17, 5 days in).

---

## 📉 v1 — Prediction Market Bias Detector (Preserved)

> The original attempt. Preserved in this directory for pivot-narrative purposes. Not the submission.

> 대중의 뉴스 감성과 Polymarket 베팅 확률의 괴리를 탐지하는 arbitrage detector

---

## 🎯 Problem

예측 시장(Prediction Market)은 이론적으로 효율적이어야 하지만, 현실에서는 군중 심리(herding), 미디어 편향, 과잉 반응 등으로 인해 베팅 확률이 실제 기대값에서 벗어나는 경우가 빈번합니다.

- 뉴스 헤드라인이 부정적일 때 시장은 실제보다 낮은 확률을 책정하는 경향이 있습니다.
- 반대로 바이럴 이슈는 확률을 과도하게 상승시킵니다.
- 이 괴리(calibration gap)는 체계적인 탐지가 가능하며, 이 프로젝트가 그것을 수행합니다.

---

## ✨ Key Innovation

**"Calibration Gap"** — 시장 확률과 감성 기반 예상 확률 사이의 가중 괴리:

```
calibration_gap = |market_yes_prob - sentiment_implied_yes_prob| × confidence
```

| 변수 | 설명 |
|------|------|
| `market_yes_prob` | Polymarket에서 수집한 YES 베팅 확률 |
| `sentiment_implied_yes_prob` | Google News 기사 감성 점수를 확률로 변환한 값 |
| `confidence` | 분석에 사용된 기사 수 기반 신뢰도 가중치 |

Gap이 클수록 시장이 뉴스 감성을 과소/과대 반영하고 있다는 신호입니다.

---

## 🏗 Architecture

```
Polymarket API ─┐
                ├─→ bias_modeling.py ─→ Streamlit UI
Google News  ──┘   (calibration gap)
```

```
zervehack/
├── app/main.py              # Streamlit entry point & UI rendering
├── data/
│   ├── polymarket_client.py # Polymarket Gamma API wrapper
│   └── sentiment_analyzer.py# Google News RSS + TextBlob pipeline
└── zerve_app/
    └── bias_modeling.py     # Calibration gap computation & ranking
```

---

## 📦 Installation

```bash
# 1. 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. 의존성 설치
pip install -r requirements.txt

# 3. TextBlob NLTK 코퍼스 다운로드 (최초 1회)
python -m textblob.download_corpora
```

**요구사항:** Python 3.10 이상

---

## 🚀 Usage

```bash
streamlit run app/main.py
```

브라우저에서 `http://localhost:8501` 접속 후:

1. **Fetch Markets** 버튼으로 Polymarket 활성 마켓 로드
2. 관심 마켓 선택 → 뉴스 감성 분석 자동 실행
3. Calibration Gap 점수 확인 및 편향 방향(과대/과소) 식별

---

## 🧪 Testing

```bash
pytest tests/
```

---

## 📊 How the Bias Score Works

### 1. Sentiment → Expected Probability 매핑

TextBlob의 `polarity` 점수(-1.0 ~ +1.0)를 확률 공간으로 선형 변환합니다:

```
sentiment_implied_yes_prob = (polarity + 1) / 2
```

- `polarity = +1.0` → `implied_prob = 1.0` (강한 긍정 = YES 확률 100%)
- `polarity = 0.0`  → `implied_prob = 0.5` (중립)
- `polarity = -1.0` → `implied_prob = 0.0` (강한 부정 = YES 확률 0%)

### 2. Calibration Gap 계산

```
gap = |market_prob - sentiment_implied_prob|
calibration_gap = gap × confidence_weight
```

### 3. Volume Confidence 가중치

분석에 사용된 기사 수(`n`)에 따라 신뢰도를 조정합니다:

```
confidence = min(n / 10, 1.0)
```

10개 이상의 기사가 있을 때 신뢰도가 최대(1.0)가 됩니다.

### 4. 편향 방향 해석

| Gap 부호 | 해석 |
|----------|------|
| `market > implied` | 시장이 뉴스 대비 **과도하게 낙관적** |
| `market < implied` | 시장이 뉴스 대비 **과도하게 비관적** |

---

## 🏆 Hackathon Context

이 프로젝트는 **ZerveHack 2026** 해커톤 출품작입니다.

- **행사:** ZerveHack 2026
- **마감:** 2026-04-29
- **핵심 심사 항목:** Analytical Depth (35%) — Calibration Gap 공식과 신뢰도 가중치가 이 기준을 직접 겨냥합니다.

---

## 📁 Project Structure

```
zervehack/
├── app/
│   ├── __init__.py
│   └── main.py                  # Streamlit UI
├── data/
│   ├── __init__.py
│   ├── polymarket_client.py     # Polymarket API client
│   └── sentiment_analyzer.py   # News sentiment pipeline
├── zerve_app/
│   ├── __init__.py
│   └── bias_modeling.py         # Bias score computation
├── tests/
│   └── __init__.py
├── .streamlit/
│   └── config.toml              # Streamlit theme & server config
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## 📜 License

MIT License. See [LICENSE](LICENSE) for details.

---

## 🙋 Credits

Built for **ZerveHack 2026** — rapid prototyping track.

Powered by [Polymarket Gamma API](https://gamma-api.polymarket.com), [Google News RSS](https://news.google.com/rss), [TextBlob](https://textblob.readthedocs.io), and [Streamlit](https://streamlit.io).
