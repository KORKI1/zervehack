import streamlit as st
import time
import traceback
import os

DEBUG_MODE = os.getenv("ZERVEHACK_DEBUG") == "1"

st.set_page_config(
    page_title="ZerveHack: Bias Detector",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "ZerveHack 2026 submission — Prediction Market Bias & Arbitrage Detector"
    }
)

try:
    from zerve_app.bias_modeling import get_market_analysis, ARBITRAGE_THRESHOLD
except ModuleNotFoundError:
    # Fallback for `streamlit run app/main.py` without `pip install -e .`
    import sys, os
    _project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _project_root not in sys.path:
        sys.path.insert(0, _project_root)
    from zerve_app.bias_modeling import get_market_analysis, ARBITRAGE_THRESHOLD
except ImportError:
    ARBITRAGE_THRESHOLD = 15.0


@st.cache_data(ttl=300, show_spinner=False)
def cached_market_analysis(limit: int):
    return get_market_analysis(limit=limit)


# Header
st.title("🎯 ZerveHack: Prediction Market Bias & Arbitrage Detector")
st.markdown("대중의 흥분도(Sentiment)와 예측 마켓(Polymarket) 데이터 간의 괴리를 찾아내어, **비이성적으로 과열된 베팅 기회**를 포착합니다.")
st.caption("🏆 ZerveHack 2026 Hackathon Submission · April 2026")

# Sidebar
with st.sidebar:
    st.header("⚙️ Zerve Analytics Engine")
    limit_val = st.slider("마켓 개수", min_value=1, max_value=20, value=8)
    refresh = st.button("🔄 Refresh", type="primary", use_container_width=True)
    if st.button("🗑️ Clear Cache", use_container_width=True):
        cached_market_analysis.clear()
        st.success("Cache cleared!")
    with st.expander("ℹ️ About"):
        st.markdown(
            "**ZerveHack 2026** submission.  \n"
            "Detects behavioral bias in prediction markets by comparing "
            "Polymarket implied probabilities against social sentiment signals.  \n\n"
            "Powered by **Zerve AI Platform**."
        )

if refresh:
    cached_market_analysis.clear()

# Load data
t0 = time.time()
try:
    with st.spinner("Polymarket 데이터 및 소셜 감성 데이터를 분석 중..."):
        df = cached_market_analysis(limit=limit_val)
    load_time = time.time() - t0
except Exception as e:
    st.error("데이터 로드에 실패했습니다. 잠시 후 다시 시도해주세요.")
    if DEBUG_MODE:
        with st.expander("🔧 Debug traceback (internal)"):
            st.code(traceback.format_exc())
    st.stop()

if df.empty:
    st.warning("데이터가 없습니다. 잠시 후 다시 시도해주세요.")
    st.stop()

# KPI Metrics
arb_count = int(df["is_arbitrage_opportunity"].sum())
mean_bias = df["bias_score"].mean()
max_cal_gap = df["calibration_gap"].abs().max()

col1, col2, col3, col4 = st.columns(4)
col1.metric("📊 Total Markets Scanned", len(df))
col2.metric("🔥 Arbitrage Opportunities", arb_count, delta=f"+{arb_count}" if arb_count > 0 else None)
col3.metric("⚡ Mean Bias Score", f"{mean_bias:.1f}")
col4.metric("📐 Max Calibration Gap", f"{max_cal_gap:.3f}")

st.caption(f"Data loaded in {load_time:.2f}s · Cache TTL: 300s")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔥 Hot Opportunities", "📊 All Markets", "📈 Distribution", "ℹ️ Methodology"])

with tab1:
    arb_df = df[df["is_arbitrage_opportunity"] == True]
    if arb_df.empty:
        st.info("현재 눈에 띄는 차익 거래 기회가 없습니다. 대중이 비교적 이성적으로 예측 중입니다.")
    else:
        for _, row in arb_df.iterrows():
            bias = row["bias_score"]
            bias_color = "🔴" if bias >= 70 else "🟡" if bias >= 40 else "🟢"
            with st.container(border=True):
                st.markdown(f"**{row['question']}**")
                c1, c2, c3 = st.columns(3)
                c1.markdown(f"**Yes Prob:** {row['yes_prob']:.1%}")
                st.progress(min(float(row["yes_prob"]), 1.0), text=f"Yes Probability: {row['yes_prob']:.1%}")
                c2.markdown(f"**Sentiment:** `{row['sentiment_polarity']:+.3f}`")
                c3.markdown(f"**Bias Score:** {bias_color} `{bias:.1f}/100`")
                with st.expander("💡 Rationale"):
                    st.write(row["rationale"])

with tab2:
    display_cols = ["question", "volume", "yes_prob", "sentiment_polarity",
                    "mention_volume", "calibration_gap", "bias_score", "is_arbitrage_opportunity"]
    available_cols = [c for c in display_cols if c in df.columns]
    styled = (
        df[available_cols]
        .style.background_gradient(subset=["bias_score"], cmap="RdYlGn_r")
        .format({"yes_prob": "{:.1%}", "sentiment_polarity": "{:+.3f}",
                 "calibration_gap": "{:.3f}", "bias_score": "{:.1f}",
                 "volume": "{:,.0f}"})
    )
    st.dataframe(styled, use_container_width=True)

with tab3:
    st.subheader("Bias Score by Market")
    st.bar_chart(df.set_index("question")["bias_score"])
    st.subheader("Yes Probability vs Sentiment Polarity")
    scatter_df = df[["yes_prob", "sentiment_polarity", "bias_score"]].copy()
    st.scatter_chart(scatter_df, x="yes_prob", y="sentiment_polarity", color="bias_score")

with tab4:
    st.subheader("방법론 (Methodology)")
    st.markdown(
        f"""
### Calibration Gap

$$\\text{{Calibration Gap}} = P_{{\\text{{market}}}} - P_{{\\text{{baseline}}}}$$

- $P_{{\\text{{market}}}}$: Polymarket implied YES probability
- $P_{{\\text{{baseline}}}}$: Historical base rate or sentiment-adjusted prior

### Bias Score (0–100)

가중 합산 지표로, Calibration Gap과 Sentiment Polarity, Mention Volume을 종합합니다.

| 범위 | 해석 |
|------|------|
| 0–39 | 낮은 편향 (합리적 시장) |
| 40–69 | 중간 편향 (주의 필요) |
| 70–100 | 높은 편향 (차익 기회 가능) |

### Arbitrage Opportunity

`bias_score ≥ {ARBITRAGE_THRESHOLD}` 이고 `calibration_gap` 이 임계값 이상일 때 플래그됩니다.
        """
    )

st.divider()
st.caption("Built for ZerveHack 2026 · Powered by Zerve AI Platform · [GitHub](#)")
