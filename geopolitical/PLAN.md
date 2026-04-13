# 🌍 ZerveHack v2 — Geopolitical Butterfly Effect Analyzer

> **ZerveHack 2026 Top-3 Prize 도전 플랜**
> 작성: 2026-04-11
> 마감: 2026-04-29 14:00 EDT (약 **18일 남음**)
> 예상 총 투입: **~72시간** (4시간/일 × 18일)

---

## ⚠️ 핵심 제약 사항 (MUST READ)

### LLM API 리소스 (업데이트됨)
- **주 LLM**: **OpenAI API** (사용자 보유, **$100 예산**, **기한 무제한**) ✅
- **보조 LLM**: Claude API (~Apr 17까지, 선택적 보강용)
- **로컬 fallback**: FinBERT (Zerve 배포 안정성 + 비용 최적화용, **필수 아님**)
- **예상 총 비용**: ~$0.5~5 (예산의 5% 이하)
- **자세한 전략**: **§14 LLM Resource Strategy** 참조

### Go/No-Go 체크포인트 자율 진행
- 3개 체크포인트(Day 2, Day 9, Day 16)는 사용자 승인 없이 Claude가 사전 정의된 Plan B/C/D로 자동 전환
- 각 체크포인트 결과는 `geopolitical/CHECKPOINT_LOG.md`에 기록 후 진행

---

## 0. Executive Summary

### The One Sentence
**중동에서 지정학적 이벤트가 발생했을 때, 뉴스 감성 → 유가 → 섹터 ETF로 충격이 전파되는 인과 체인을 event study 방법론으로 추적하고, 이 체인을 Zerve 플랫폼에서 실시간 API + 인터랙티브 대시보드로 배포하는 프로젝트.**

### Why This Will Score Higher than v1

| 심사 기준 | 가중치 | v1 예상 | v2 목표 | 차이 |
|---|---|---|---|---|
| Analytical Depth | 35% | 3/10 | **8/10** | Event study는 금융학 표준 방법론, 논문 인용 가능 |
| End-to-End Workflow | 30% | 2/10 | **8/10** | Zerve Agent로 autonomous 데이터 fetch, API + App 이중 배포 |
| Storytelling & Clarity | 20% | 5/10 | **9/10** | "이 사건 → 2시간 뒤 에너지 → 6시간 뒤 항공주 → 24시간 뒤 방위산업" 타임라인 |
| Creativity & Ambition | 15% | 4/10 | **8/10** | 3개 이질적 데이터 소스(뉴스·에너지·주식) causal chain |
| **가중 합** | | **3.35** | **~8.20** | **+4.85** |

### Go/No-Go 체크포인트
- **Day 2 체크**: 데이터 3개 소스(뉴스, 에너지, ETF)가 모두 돌아가는가? → NO면 Plan B로 전환
- **Day 10 체크**: 과거 알려진 이벤트 3개 이상에서 causal chain이 통계적으로 검출되는가? → NO면 방법론 단순화
- **Day 16 체크**: Zerve 플랫폼에 업로드하고 Public URL 발급됐는가? → NO면 Streamlit Cloud를 메인 배포로 전환

---

## 1. 핵심 질문 (The Big Question)

> **"중동에서 지정학적 사건이 뉴스로 터졌을 때, 몇 시간 뒤 어떤 산업이 타격받는가? 그리고 시장은 이 파급 효과를 효율적으로 반영하는가?"**

### Sub-questions
1. 뉴스 감성 스파이크부터 에너지 가격 반응까지의 평균 지연은?
2. 에너지에서 다른 섹터(항공, 물류, 방위, 화학)로 확산되는 순서는?
3. Efficient Market Hypothesis 위반 증거가 있는가? (뉴스 이후 N시간 안에 가격 드리프트가 유의미하면 arbitrage 기회)
4. 이 파급 효과는 이벤트 타입별(공격/제재/평화)로 다른가?

### Why This Matters
- **학술적 가치**: Event study (Fama et al. 1969)는 금융학의 표준이고, 지정학적 이벤트에 적용한 사례는 드뭅니다
- **실무 가치**: 기관 트레이더들이 "뉴스 읽고 30분 안에 포지션 잡기"를 얼마나 합리적으로 하는지를 정량화
- **데모 가치**: 타임라인 애니메이션 = 심사위원이 "와" 할 수 있는 강렬한 시각 훅

---

## 2. 데이터 소스 (모두 무료)

| 소스 | 용도 | API 키 필요 | Rate Limit | 커버리지 |
|---|---|---|---|---|
| **Hugging Face datasets** | 지정학 뉴스 감성 히스토리 | 계정만 | 무제한 | 2020~현재 |
| **Google News RSS** | 실시간 뉴스 수집 | 없음 | 느슨 | 실시간 |
| **EIA API** (eia.gov) | WTI/Brent 유가, 천연가스 | **무료 발급** | 5000/hour | 일별 |
| **yfinance** | 섹터 ETF (XLE, XLF 등) | 없음 | 관대 | 시간별 |
| **Alpha Vantage** | 보충용 (delayed realtime) | **무료 발급** | 25/day (free) | 분별 |
| **Anthropic Claude API** | 이벤트 분류·라벨링 | **Day 1-5만** ⚠️ | tier별 | 실시간 (Apr 17까지) |
| **HuggingFace FinBERT** | Day 6+ 감성 분석 fallback | 없음 | 무료 | 자체 호스팅 |
| **GDELT 2.0** (백업) | 과거 글로벌 이벤트 DB | 없음 | 무제한 | 1979~현재 |

### 이벤트 타임라인 시드 (하드코딩 백업용)
Day 1에 수집할 알려진 지정학 이벤트 10개 이상 (2020-2025):
- 2020-01-03: 이란 솔레이마니 사망
- 2022-02-24: 러시아 우크라이나 침공
- 2022-09-26: 노드스트림 폭발
- 2023-10-07: 하마스 이스라엘 공격
- 2024-04-13: 이란 이스라엘 드론 공격
- 2024-10-01: 이스라엘 헤즈볼라 공세
- (나머지 4개+ 추가 수집)

이 이벤트들은 알려진 "ground truth" 역할 → 우리 시스템이 이 시점에 실제로 파급 효과를 검출하면 방법론 타당성 입증.

---

## 3. 방법론 (Event Study + Cross-Correlation)

### 3.1 표준 Event Study Protocol
1. **Event identification**: 뉴스 감성 Z-score 임계치 초과 + Claude로 "지정학적 이벤트?" 분류
2. **Event window**: t₀ = event time, (t₀-5day, t₀+5day) 윈도우
3. **Normal return model**: Market model `R_i = α + β·R_m + ε` (β는 event 이전 120일로 추정)
4. **Abnormal return (AR)**: `AR = Actual_R − Predicted_R`
5. **Cumulative abnormal return (CAR)**: `CAR = Σ AR over window`
6. **Significance test**: Patell's Z-test 또는 단순 t-test (ΣCAR/σ(CAR))

### 3.2 Causal Chain Detection
각 이벤트 후 섹터 반응의 **순서**를 추출:
- 에너지 ETF (XLE): 보통 가장 빠름 (1-2시간)
- 수송/항공 (IYT): 2-6시간 (유가 상승 반영)
- 방위산업 (ITA): 6-24시간 (지속 리스크 프리미엄)
- 금융 (XLF): 12-48시간 (광범위 리스크 오프)

→ 이 순서가 **반복적으로 관찰**되면 "인과 체인" 주장 가능.

### 3.3 Market Efficiency Test
뉴스 시점(t₀) 이후 30분-24시간 윈도우에서 abnormal return이 유의미하면 **Efficient Market Hypothesis 반박**. 이게 v2의 "arbitrage" 논리 — v1의 의심스러운 "bias" 대신 표준 검정.

### 3.4 왜 이 방법론이 v1보다 강한가
- v1: `0.5 + polarity × 0.3` (근거 0)
- v2: Fama-MacBeth (1969) 이래 검증된 표준 방법
- v1: "calibration" 용어 오남용
- v2: Abnormal Return, CAR, Patell Z-test 모두 정확한 금융학 용어
- v1: 백테스트 없음
- v2: 10+ 알려진 이벤트에 사후 적용 = 자연스러운 백테스트

---

## 4. 18-Day Phase Plan

### 📍 Phase A — Foundation & Data Discovery (Day 1-2, ~8h)

**Day 1 (4h)**
- [ ] `geopolitical/` 디렉토리 스캐폴드 (완료됨)
- [ ] `requirements.txt` 작성 (pandas, yfinance, requests, plotly, streamlit, scipy, statsmodels, anthropic, datasets)
- [ ] EIA API 키 신청 및 테스트
- [ ] Alpha Vantage API 키 신청 (백업)
- [ ] yfinance로 XLE 다운로드 smoke test
- [ ] HuggingFace Datasets Hub에서 "news sentiment" 검색 및 후보 데이터셋 3개 선정
- [ ] 알려진 이벤트 10개 JSON 시드 파일 작성 (`data_samples/seed_events.json`)

**Day 2 (4h)**
- [ ] `pipeline/data_sources.py` 각 소스별 fetcher 클래스 작성
  - `EIAClient`, `YFinanceClient`, `NewsClient`, `HuggingFaceClient`
- [ ] 각 fetcher에 pytest 단위 테스트 1개씩 (mocked)
- [ ] **Go/No-Go 체크 1**: 3개 소스 모두 실제 데이터 반환 확인
- [ ] 실패 시 Plan B 결정 (예: EIA 실패 → FRED oil data로 전환)

**Phase A 산출물**: 돌아가는 데이터 파이프라인 skeleton + 10개 시드 이벤트 + Go/No-Go 통과

---

### 📍 Phase B — Event Study Methodology (Day 3-4, ~8h)

**Day 3 (4h)**
- [ ] `pipeline/event_study.py` 핵심 함수:
  - `fit_market_model(returns, market_returns, estimation_window)` → (α, β, σ)
  - `compute_abnormal_returns(actual, predicted)` → AR series
  - `compute_car(ar_series, window)` → CAR
  - `patell_z_test(car, sigma_ar, n_days)` → (z_stat, p_value)
- [ ] 위 함수들에 대한 단위 테스트 (알려진 분포로 검증)

**Day 4 (4h)**
- [ ] `pipeline/causal_chain.py`:
  - `detect_event_response(event_time, sector_prices, lag_hours=48)` → 각 섹터별 response_time, max_abnormal
  - `rank_sectors_by_response_time(responses)` → 순서 리스트
- [ ] Cross-correlation with lag 구현
- [ ] 노트북(`notebooks/01_methodology_sandbox.ipynb`)에서 한 이벤트(2024-04-13 이란 드론 공격)에 대해 전체 체인 검출 시연

**Phase B 산출물**: 통계적으로 검증 가능한 event study 엔진 + 1개 이벤트 검증 성공

---

### 📍 Phase C — Core Pipeline (Day 5-10, ~24h)

**Day 5 (4h) — Event Detection**
- [ ] `pipeline/event_detection.py`:
  - Daily news sentiment aggregation (HuggingFace + Google News)
  - Z-score spike detection (>2σ)
  - Claude API 호출로 "geopolitical event?" 필터링
- [ ] Prompt engineering: Claude에게 "이 뉴스 헤드라인 묶음이 지정학적 이벤트인가? YES/NO + 1줄 요약" 요청
- [ ] pytest with mock for Claude API

**Day 6 (4h) — Energy Price Pipeline**
- [ ] EIA API에서 WTI/Brent 일별 데이터 fetch & cache
- [ ] 파일 캐시 (`data_samples/wti_history.parquet`) with refresh logic
- [ ] Intraday (time granularity) 대안: yfinance `CL=F` 티커로 시간별 유가

**Day 7 (4h) — Sector ETF Pipeline**
- [ ] yfinance로 9개 섹터 ETF 시간별 다운로드 (XLE, XLF, XLK, XLV, XLY, XLP, XLI, XLB, XLU)
- [ ] 추가: IYT (운송), ITA (방위), XOP (에너지 탐사)
- [ ] 각 ETF의 daily returns + intraday 1h returns 계산

**Day 8 (4h) — Event Study Engine Integration**
- [ ] Full pipeline: seed event → Phase A/B/C 결합
- [ ] 10개 시드 이벤트 모두에 대해 CAR 및 causal chain 자동 계산
- [ ] 결과를 `data_samples/event_study_results.parquet`로 저장

**Day 9 (4h) — Historical Backtest**
- [ ] 10개 이벤트 결과 집계:
  - 평균 causal chain order
  - 평균 lag time (뉴스 → 각 섹터)
  - CAR 통계적 유의성 (전체 이벤트 대비 유의한 비율)
- [ ] **Go/No-Go 체크 2**: 3개 이상 이벤트에서 인과 체인 검출 성공?
- [ ] 실패 시 Plan C: 이벤트 윈도우 확장 or 데이터 granularity 변경

**Day 10 (4h) — Real-time Mode**
- [ ] `pipeline/realtime.py`: 최신 뉴스 감성 스파이크 감지 → Claude 호출 → 예측 causal chain 출력
- [ ] LRU cache로 Claude 호출 최소화
- [ ] 버그 픽스 & 테스트 커버리지 보강 (목표: 핵심 함수 80%+)

**Phase C 산출물**: 과거 이벤트에서 causal chain을 검출하는 완성된 파이프라인 + 실시간 모드 초안

---

### 📍 Phase D — Streamlit UI + Storytelling (Day 11-14, ~16h)

**Day 11 (4h) — Hero & Narrative**
- [ ] `app.py` 기본 구조 (v1의 4탭 구조 버리고 1페이지 스크롤)
- [ ] 🎯 **Hero section**: "When news breaks, this is how the market reacts."
- [ ] 그 아래 "Recent Event" 카드 (자동 선택된 최근 가장 큰 sentiment spike)
- [ ] Timeline animation (Plotly): 이벤트 t₀부터 시간별로 각 섹터가 어떻게 움직이는지

**Day 12 (4h) — Event Explorer**
- [ ] 10개 historical events를 클릭 가능한 카드로
- [ ] 클릭 시 해당 이벤트의 타임라인 + CAR + p-value 표시
- [ ] 각 이벤트마다 짧은 스토리텔링 텍스트 (Claude가 생성)

**Day 13 (4h) — Causal Chain Visualization**
- [ ] Sankey diagram 또는 dumbbell chart로 sector 순서 시각화
- [ ] "News → Energy → Transport → Defense" 같은 플로우 강조
- [ ] 시간별 lag 숫자 annotation

**Day 14 (4h) — Polish**
- [ ] Methodology expander (간단하게 Fama-French 인용)
- [ ] About page (who made this, why, with link to GitHub)
- [ ] 브랜드 컬러 (`.streamlit/config.toml`): 다크 테마 + 시그니처 컬러
- [ ] 모바일 확인 (phone browser test)
- [ ] 접근성 (color contrast, keyboard nav)

**Phase D 산출물**: 심사위원이 3분 안에 "와" 할 수 있는 인터랙티브 대시보드

---

### 📍 Phase E — Zerve Platform Deployment (Day 15-16, ~8h)

**Day 15 (4h) — Zerve Notebook**
- [ ] app.zerve.ai 계정 생성 (완료 또는 진행)
- [ ] 새 Canvas 프로젝트 생성: "Geopolitical Butterfly"
- [ ] Requirements 패널에서 필요 패키지 추가
- [ ] Python 블록 4-5개 생성:
  1. Data Fetcher block (EIA, yfinance, News)
  2. Event Detection block (Claude 호출)
  3. Event Study block (CAR 계산)
  4. Causal Chain block
  5. Output block (JSON serialize)
- [ ] 전체 실행 → 에러 없이 끝까지 돌아가는지 확인

**Day 16 (4h) — Deployment**
- [ ] Deployment layer에서 API Controller + API Route 블록 추가
- [ ] Endpoint: `POST /analyze_event` (body: `{event_time, keywords}`)
- [ ] `variable()` 함수로 notebook blocks 결과 참조
- [ ] Streamlit app 블록 추가 (optional) — v1의 `app/main.py` 코드 베이스로
- [ ] Project를 **Public**으로 설정 → Gallery URL 확보
- [ ] **Go/No-Go 체크 3**: Public URL 발급 완료?
- [ ] 실패 시 Plan D: Streamlit Community Cloud 대체 배포

**Phase E 산출물**: 라이브 Zerve Public Project URL + API endpoint

---

### 📍 Phase F — Demo Video + Submission (Day 17-18, ~8h)

**Day 17 (4h) — Demo Video**
- [ ] 3분 스크립트 작성:
  - 0:00-0:20 훅: "Every time news breaks about the Middle East, traders scramble. But can we measure exactly how markets react?"
  - 0:20-1:20 문제 소개 + 방법론 (event study, causal chain)
  - 1:20-2:20 라이브 데모: 실제 이벤트 하나 선택 → 타임라인 animation → causal chain 보여주기
  - 2:20-2:45 Analytical Depth 강조: CAR, p-value, 10 historical events 통계
  - 2:45-3:00 Zerve 플랫폼 활용 강조 + CTA
- [ ] 화면 녹화 (OBS 또는 macOS QuickTime)
- [ ] 내레이션 녹음
- [ ] 편집 (iMovie 또는 DaVinci Resolve) → YouTube Unlisted 업로드

**Day 18 (4h) — Submission**
- [ ] 300단어 Project Summary 작성
- [ ] LinkedIn 포스트 작성 with @Zerve_AI 태그
- [ ] X(Twitter) 포스트 with @Zerve_AI 태그
- [ ] Devpost 제출:
  - Zerve Public URL
  - Demo Video URL
  - Project Summary
  - GitHub repo
  - Streamlit live URL (있으면)
- [ ] 제출 후 모든 링크 재확인 (broken link 없음 확인)
- [ ] 여유 시간으로 마지막 polish

**Phase F 산출물**: 완전히 제출된 해커톤 엔트리

---

## 5. Daily Time Budget

| Day | Date | Focus | Hours |
|---|---|---|---|
| 1 | 04-12 (Sun) | Data discovery | 4 |
| 2 | 04-13 (Mon) | Fetchers + Go/No-Go 1 | 4 |
| 3 | 04-14 (Tue) | Event study math | 4 |
| 4 | 04-15 (Wed) | Causal chain math | 4 |
| 5 | 04-16 (Thu) | Event detection + Claude | 4 |
| 6 | 04-17 (Fri) | Energy pipeline | 4 |
| 7 | 04-18 (Sat) | Sector ETF pipeline | 6 (weekend boost) |
| 8 | 04-19 (Sun) | Full integration | 6 (weekend boost) |
| 9 | 04-20 (Mon) | Backtest + Go/No-Go 2 | 4 |
| 10 | 04-21 (Tue) | Realtime mode | 4 |
| 11 | 04-22 (Wed) | UI hero + narrative | 4 |
| 12 | 04-23 (Thu) | Event explorer | 4 |
| 13 | 04-24 (Fri) | Causal chain viz | 4 |
| 14 | 04-25 (Sat) | Polish | 5 |
| 15 | 04-26 (Sun) | Zerve notebook | 5 |
| 16 | 04-27 (Mon) | Zerve deployment + Go/No-Go 3 | 4 |
| 17 | 04-28 (Tue) | Demo video | 4 |
| 18 | 04-29 (Wed) | Submission (before 14:00 EDT) | 4 |
| | **Total** | | **~78h** |

> **여유분**: 78h 계획 대비 실제 가용 72h → **6시간 오버**. 이는 Day 18에 "예비 시간"으로 흡수하거나, Phase별 buffer 사용.

---

## 6. Tech Stack Decisions

| 층 | 선택 | 이유 |
|---|---|---|
| Language | Python 3.11 | v1 호환, Streamlit Cloud 지원 |
| Data fetching | `requests`, `yfinance`, `datasets` | v1에서 검증된 스택 |
| Statistical | `statsmodels`, `scipy.stats` | Event study 표준 |
| LLM | `anthropic` (Claude API) | 이벤트 분류, 스토리 생성 |
| Visualization | `plotly` (NOT Streamlit native charts) | 타임라인 animation, Sankey 지원 |
| UI | `streamlit>=1.32` | v1 경험 |
| Deployment (primary) | Zerve Platform | 해커톤 요구사항 |
| Deployment (backup) | Streamlit Community Cloud | v1에서 검증됨 |
| Testing | `pytest` + `unittest.mock` | v1 경험 |
| Formatting | `black`, `ruff` | 일관성 |

### What We're Explicitly NOT Using
- ❌ TextBlob (v1 실패 경험)
- ❌ `xml.etree` (defusedxml만)
- ❌ sys.path hacks (pyproject.toml로 깔끔하게)
- ❌ 글로벌 mutable state (v1 race condition)
- ❌ `**legacy_kwargs` 패턴 (깔끔한 DI)
- ❌ Berkeley-level rigor (hackathon 현실 고려)
- ❌ 새로운 프로그래밍 언어

---

## 7. Risk Register

| # | 리스크 | 확률 | 영향 | Mitigation |
|---|---|---|---|---|
| 1 | EIA/Alpha Vantage API 승인 지연 | M | H | Day 1 즉시 신청 + yfinance `CL=F` 백업 |
| 2 | Claude API 비용 폭발 | L | M | LRU cache + daily budget cap $5 |
| 3 | 이벤트 10개에서 causal chain 검출 실패 | M | H | 이벤트 20개로 확장, 윈도우 조정 |
| 4 | Zerve 플랫폼 학습 커브 | M | M | Day 1에 Zerve 튜토리얼 2개 먼저 완주 |
| 5 | Streamlit UI가 plotly animation과 충돌 | L | M | Day 11에 smoke test |
| 6 | 데모 영상 재촬영 시간 부족 | H | H | Day 17 여유 4시간 + Day 18 예비 |
| 7 | Hackathon submission portal 에러 | L | H | Day 17에 Devpost 제출 폼 미리 확인 |
| 8 | 방법론 결함이 Day 9에야 드러남 | M | H | Day 4에 1개 이벤트로 조기 검증 |
| 9 | Python 3.9 vs 3.11 venv 이슈 | L | L | 새 venv 생성 (`v2-venv`) 강제 |
| 10 | 기존 v1 사용자가 streamlit cloud 배포 URL 혼동 | L | L | README에 "v1/v2 명시" |

---

## 8. Go/No-Go Decision Points

### 🚦 Checkpoint 1 — Day 2 End
**질문**: 3개 데이터 소스(뉴스, 에너지, ETF)가 모두 실제 데이터를 반환하는가?

- **YES** → Phase B 진입
- **NO** → 실패한 소스를 백업으로 교체 + 1시간 이내 결정. 2소스 이상 실패 시 Plan B (주제 축소: "뉴스 → 유가만" 단순화)

### 🚦 Checkpoint 2 — Day 9 End
**질문**: 10개 historical events 중 **3개 이상**에서 CAR이 유의(p<0.05)하고 causal chain 순서가 일관되게 관찰되는가?

- **YES** → Phase D 진입 (디자인 집중)
- **NO** → Day 10 전체를 방법론 수정에 투입. 실패 시 Plan C (방법론 대신 시각적 스토리텔링에 올인)

### 🚦 Checkpoint 3 — Day 16 End
**질문**: Zerve 플랫폼에 Public URL이 발급되고 API가 응답하는가?

- **YES** → Phase F 진입
- **NO** → Streamlit Community Cloud를 **메인 배포**로 전환 + Zerve는 "진행 중"으로 submission에 명시

---

## 9. 성공 지표 (KPIs)

### 기술 지표
- [ ] 10+ historical events 수집 완료
- [ ] 3+ events에서 CAR p<0.05 통계적 유의성 확인
- [ ] Pipeline end-to-end 실행 시간 < 60초 (10 events)
- [ ] pytest coverage 핵심 모듈 80%+
- [ ] Streamlit 앱 첫 로드 < 5초 (cached)

### 제출 지표
- [ ] Public Zerve Project URL 확보
- [ ] 3분 이내 demo video (YouTube/Vimeo Unlisted)
- [ ] 300단어 project summary 작성
- [ ] LinkedIn + X SNS post with `@Zerve_AI` 태그
- [ ] Devpost 제출 완료 (마감 24시간 전까지)

### 심사 지표 (목표)
- Analytical Depth: **8/10**
- End-to-End Workflow: **8/10**
- Storytelling & Clarity: **9/10**
- Creativity & Ambition: **8/10**
- **가중 합: ~8.2/10** → Top 3 진입권

---

## 10. v1과의 관계

- **v1 (bias-detector)**: `zervehack/app/`, `zervehack/data/`, `zervehack/zerve_app/`, `zervehack/tests/` — 손대지 않음
- **v2 (geopolitical)**: `zervehack/geopolitical/` — 이 플랜의 모든 작업은 이 디렉토리 안에서만
- **공유**: `zervehack/docs/`, `zervehack/HACKATHON_INFO.md`, `zervehack/ideation.md`, `zervehack/README.md` (루트 README는 v1→v2 pivot 서사 추가)
- **GitHub**: 동일한 `eunbie07/zervehack` 리포 사용 (branch 분리 없이 main에 직접)
- **제출용 메인**: v2 (geopolitical) — Devpost 제출 시 이것만 강조
- **v1의 역할**: "pivot 서사"의 증거 — 심사위원이 `docs/CRITIQUE_REPORT.md`를 보면 자기성찰 능력이 드러남 (부수 효과로 +storytelling)

---

## 11. 안티 목표 (Explicitly NOT Doing)

- ❌ v1 코드 수정 (용어 오용 수정, yes_prob 버그 수정 등 **모두 스킵**)
- ❌ v1 bias detector Streamlit Cloud 배포 (시간 낭비)
- ❌ Academic paper 수준 통계적 엄밀성 (Berkeley 교수는 심사위원이 아님)
- ❌ Reddit/Discord 감성 통합 (복잡도 대비 리턴 낮음)
- ❌ 동영상 재촬영 5번 이상 (3번 리테이크에서 정지)
- ❌ 새 데이터 소스 Day 5 이후 추가 (scope lock)
- ❌ 방법론 재설계 Day 10 이후 (freeze)

---

## 12. 최초 스캐폴드 목록 (Day 1 시작 전)

즉시 생성할 파일들 (이 플랜 승인 후):

```
geopolitical/
├── PLAN.md                     ✓ (이 파일)
├── README.md                   (Phase A Day 1)
├── requirements.txt            (Phase A Day 1)
├── pyproject.toml              (Phase A Day 1)
├── .streamlit/config.toml      (Phase D Day 14)
├── app.py                      (Phase D Day 11)
├── pipeline/
│   ├── __init__.py
│   ├── data_sources.py         (Phase A Day 2)
│   ├── event_detection.py      (Phase C Day 5)
│   ├── event_study.py          (Phase B Day 3)
│   ├── causal_chain.py         (Phase B Day 4)
│   ├── realtime.py             (Phase C Day 10)
│   └── llm_labeling.py         (Phase C Day 5)
├── notebooks/
│   ├── 01_methodology_sandbox.ipynb  (Phase B Day 4)
│   ├── 02_historical_backtest.ipynb  (Phase C Day 9)
│   └── zerve_deployment.ipynb        (Phase E Day 15)
├── data_samples/
│   ├── seed_events.json        (Phase A Day 1)
│   └── (generated data caches)
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_data_sources.py    (Phase A Day 2)
│   ├── test_event_study.py     (Phase B Day 3)
│   ├── test_causal_chain.py    (Phase B Day 4)
│   └── test_llm_labeling.py    (Phase C Day 5)
└── assets/
    └── (demo video thumbnails, screenshots)
```

---

## 13. Plan Approval & Next Steps

**이 플랜 승인 후 바로 진행할 것**:
1. 루트 `README.md` 업데이트 (v1/v2 서사 추가)
2. `geopolitical/README.md` 작성 (v2 소개)
3. `geopolitical/requirements.txt` 작성
4. `data_samples/seed_events.json` 작성 (10 historical events)
5. Git commit: "plan: add v2 geopolitical butterfly effect analyzer"
6. EIA/Alpha Vantage API 키 신청 링크 제공 (사용자가 직접 신청)
7. **Day 1 Phase A 시작**

**사용자 확인 필요 사항**:
- [ ] 이 플랜 전반에 동의?
- [ ] 78h vs 72h 가용시간 괴리 수용? (약 7% 오버)
- [ ] Anthropic API 키 보유 상태?
- [ ] 주말(Day 7, 8)에 추가 시간(+2h/day) 투입 가능?
- [ ] Go/No-Go 시점에 빠른 결정 가능? (실시간 연락 가능?)

---

## 14. LLM Resource Strategy (업데이트됨 — OpenAI $100 확보)

### 리소스 현황
- **주 LLM**: **OpenAI API, $100 크레딧, 기한 무제한** ✅
- **보조 LLM**: Anthropic Claude API (~2026-04-17까지, 선택적 보강용)
- **로컬 fallback**: FinBERT (Zerve 배포 안정성 목적, 필수 아님)

### 원칙: "Natural flow with selective caching"

이전 "Front-load then Cache" 제약이 사라졌으므로:
1. **LLM 호출을 각 Phase의 자연스러운 위치에 배치** (Day 5 집중 강요 없음)
2. **캐싱은 비용이 아닌 속도/재현성 목적**으로만 사용 (재실행 시 동일 결과 보장)
3. **Zerve 배포 시 OpenAI 키를 환경변수로 주입** → 라이브 호출 가능 (production-ready)
4. **FinBERT는 Zerve 노트북 데모의 안정성 백업**으로만 포함 (API 다운 시 대체)

### Model Selection (OpenAI 주력)

| 작업 | 모델 | 이유 | 예상 호출 수 |
|---|---|---|---|
| 뉴스 분류 (geo vs not) | `gpt-4o-mini` | bulk 작업, 비용 최적화 ($0.15/1M in) | ~500 |
| 10 event narrative 생성 | `gpt-4o` | 품질 중요한 스토리텔링 ($2.50/1M in) | ~10 |
| Causal chain 해석 | `gpt-4o` | 추론 필요 | ~10 |
| Seed event 라벨링 | `gpt-4o-mini` | 구조화 JSON 출력 | ~10 |
| Demo 스크립트 생성 | `gpt-4o` | 품질 중요 | ~3 |
| 실시간 데모 호출 | `gpt-4o-mini` | 저비용 실시간 | ~50 |
| "What if?" Q&A 대비 | `gpt-4o` | 심층 분석 | ~10 |

### 예상 비용 내역

| 항목 | 토큰 예상 | 비용 |
|---|---|---|
| gpt-4o-mini bulk (500 뉴스 분류) | 250K in + 50K out | ~$0.07 |
| gpt-4o event narratives (10개) | 10K in + 20K out | ~$0.23 |
| gpt-4o causal chains (10개) | 5K in + 10K out | ~$0.11 |
| gpt-4o-mini live demo calls | 100K | ~$0.10 |
| 기타 (스크립트, Q&A 등) | 30K in + 30K out | ~$0.38 |
| **Total 예상** | | **~$0.9** |

**$100 예산의 1% 미만**. 여유분으로 실험/재시도/추가 작업 모두 가능.

### Phase별 LLM 호출 배치 (자연스러운 흐름)

| Phase | LLM 사용 | 용도 |
|---|---|---|
| A (Day 1-2) | 없음 | 데이터 fetcher만 |
| B (Day 3-4) | 없음 | Event study 수학 |
| C (Day 5) | **gpt-4o-mini** | 10 seed events JSON 라벨링 (~10 calls) |
| C (Day 6-7) | **gpt-4o-mini** | Event detection 파이프라인 통합 |
| C (Day 8) | **gpt-4o** | 10 events narrative + causal chain 해석 생성 |
| C (Day 9) | **gpt-4o-mini** | 500 historical news 분류 (FinBERT training set, 선택) |
| C (Day 10) | - | realtime mode 연결만 |
| D (Day 11-14) | (선택) | 라이브 데모용 호출 + UI integration |
| E (Day 15-16) | - | Zerve 노트북에 OpenAI 키 환경변수로 주입 |
| F (Day 17) | **gpt-4o** | 3분 데모 스크립트 생성 (한국어/영어) |
| F (Day 18) | - | 제출 |

### OpenAI 클라이언트 구조 (`pipeline/llm_labeling.py`)

```python
from __future__ import annotations
import os
import json
from openai import OpenAI
from functools import lru_cache

class LLMLabeler:
    def __init__(self, api_key: str | None = None):
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.bulk_model = "gpt-4o-mini"
        self.quality_model = "gpt-4o"

    @lru_cache(maxsize=1024)
    def classify_news(self, headline: str) -> dict:
        """Bulk geopolitical classification. Cached per headline."""
        ...

    def generate_narrative(self, event: dict, chain_results: dict) -> str:
        """High-quality 2-3 paragraph story. Uses gpt-4o."""
        ...

    def explain_causal_chain(self, chain: list, event: dict) -> str:
        """Reasoning-heavy interpretation. Uses gpt-4o."""
        ...
```

### FinBERT의 새 역할 (옵션, Zerve 안정성용)

OpenAI가 주력이므로 FinBERT는 **필수가 아니지만** 다음 용도로 여전히 가치 있음:
1. **Zerve 배포 안정성**: OpenAI API 다운 시 graceful fallback
2. **완전 오프라인 데모**: 네트워크 없는 환경에서도 최소 기능 작동
3. **실시간 고빈도 호출**: Streamlit에서 매 refresh마다 OpenAI 호출하면 느림 → FinBERT 캐시

**Day 10 결정**: OpenAI 단독으로 충분히 빠르면 FinBERT 생략. 느리거나 Zerve에서 문제 발생 시 추가.

### Risk Register 업데이트

| # | 리스크 | 확률 | 영향 | Mitigation |
|---|---|---|---|---|
| ~~11~~ | ~~Claude rate limit~~ | - | - | **해소됨** — OpenAI로 전환 |
| ~~12~~ | ~~Claude 캐시 누락~~ | - | - | **해소됨** — 라이브 호출 가능 |
| 11 (new) | OpenAI $100 소진 | L | M | $0.9 예상 vs $100 = 0.9% 사용, 거의 0 |
| 12 (new) | OpenAI API 일시 다운 (데모 중) | L | M | FinBERT fallback 유지 + Zerve 캐시된 narrative |
| 13 (new) | gpt-4o-mini 품질 부족 | L | M | gpt-4o로 자동 escalation |
| 14 (new) | Structured output JSON 파싱 실패 | M | L | `response_format={"type": "json_object"}` 강제 |

### 핵심 통찰 (업데이트)

OpenAI 확보로 프로젝트 복잡도가 **극적으로 감소**합니다:
1. ✅ "Deadline 제약" 사라짐 → Phase 배치 자연스러워짐
2. ✅ "Pre-compute everything" 강박 사라짐 → Day 5를 Claude 배치 데이로 묶을 필요 없음
3. ✅ Zerve 배포 시 **라이브 LLM 호출 가능** → production-ready 인상
4. ✅ 데모에서 **"이 이벤트에 대해 방금 생성된 분석"** 라이브 생성 가능 → 심사위원 wow 포인트
5. ⚠️ FinBERT는 **이제 선택**이지만 여전히 fallback 가치 있음 (Zerve에서 API 키 문제 발생 방지)

**결론**: OpenAI 전환은 **단순화 + 기능 강화 + 비용 거의 0** 삼중 이득. Claude는 optional enhancement 용도로만 유지 (e.g., narrative 품질 A/B test).

---

**작성자**: Claude Opus 4.6 + eunbie07
**상태**: Draft v2 — Claude deadline 제약 반영
**다음 업데이트**: Phase A Day 1 종료 시 실제 진척 기록
