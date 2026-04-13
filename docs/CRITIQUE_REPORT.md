# 🔥 ZerveHack 프로젝트 혹독 비평 리포트

> 4명의 Opus 비평가(critic, scientist-high, architect, designer-high)가 병렬로 수행한 독립 비판 리뷰
> 작성일: 2026-04-11
> 대상: `/Users/a311/Documents/GitHub/zervehack`

---

## 📋 Executive Summary

4명의 Opus 비평가가 병렬로 프로젝트를 갈기갈기 찢었습니다. 각자의 시각에서 완전히 독립적인 결함들을 발견했으며, 놀랍게도 **서로 다른 4가지 치명적 축**에서 같은 결론에 도달했습니다: **이 제출물은 보이는 것보다 훨씬 약하다.**

---

## 📉 가중 점수 집계 (10점 만점)

| 심사 기준 | 가중치 | critic (judge) | scientist (방법론) | architect (엔지니어) | designer (UX) |
|---|---|---|---|---|---|
| Analytical Depth | 35% | **3** | **2** | — | — |
| End-to-End Workflow | 30% | **2** | — | **N/A** (prod 불가) | — |
| Storytelling & Clarity | 20% | **5** | — | — | **3** |
| Creativity & Ambition | 15% | **4** | — | — | — |
| **가중 합** | | **3.35/10** | **2/10** (방법론 단독) | **PoC only** | **3/10** (스토리텔링) |

**예상 순위: 1,500명 중 상위 45-55% (150~800등)**. 상금 상위 3등권 진입 불가.

---

## 💣 4명이 독립적으로 발견한 치명적 결함 교차표

| # | 결함 | critic | scientist | architect | designer |
|---|------|:------:|:---------:|:---------:|:--------:|
| 1 | **용어 사기** — "calibration"은 통계학 용어 오용, docstring에 자백하면서 UI는 그대로 | ✅ | ✅ | ✅ | ✅ |
| 2 | **Zerve 통합 허구** — `zerve_integration.py`는 환경변수 echo만, 실제 플랫폼 호출 0 | ✅ | — | ✅ | — |
| 3 | **백테스트 부재** — `backtest_bias_signal`은 descriptive-only, precision/recall 없음 | ✅ | ✅ | ✅ | — |
| 4 | **ideation.md vs 구현의 괴리** — Reddit/Metaculus 약속 → Google News로 축소 | ✅ | — | — | — |
| 5 | **`0.5 + polarity × 0.3` 근거 제로** — 기울기 0.3의 empirical justification 없음 | ✅ | ✅ | — | — |
| 6 | **측정-대상 불일치** — Google News ≠ Polymarket 베터 심리 (IV validity 위반) | ✅ | ✅ | — | — |
| 7 | **TextBlob 구닥다리** — 2013년 영화평 lexicon, 금융 도메인 역방향 오작동 | ✅ | ✅ | — | — |

---

## 🔴 Critic 비평가 (해커톤 심사위원 관점)

### 핵심 비판

#### 1. 진짜 통찰(Analytical Depth 35%)의 부재
`zerve_app/bias_modeling.py:118-138`의 `sentiment_to_implied_prob`는 `0.5 + polarity * 0.3` — 고등학생 과제 수준 선형 매핑. 2026년 4월, TextBlob은 골동품이고 LLM zero-shot은 공짜다. "calibration gap"이라 이름 붙였지만 `bias_modeling.py:319`에서 본인들이 스스로 고백: *"In strict statistical parlance this is a signal divergence, not a Brier/reliability calibration."* 즉 **이름 사기**. 진짜 calibration은 resolved market에 대한 reliability diagram이 필요한데 없다.

#### 2. Ideation vs 구현의 치명적 축소
`ideation.md:25`: "Polymarket + Reddit 감성 + Metaculus 역사 실패 데이터." 세 축 중 **두 축이 제거**됐다. 실제 구현은 Polymarket + Google News RSS + TextBlob. Reddit crowd psychology도 없고, Metaculus calibration base rate도 없다. 원래 아이디어의 차별점이 바로 그 역사 데이터였고 그게 사라지면서 프로젝트는 "뉴스 감성 vs 배당률"이라는 평범한 것으로 전락했다.

#### 3. 상수 0.3의 근거 제로
`bias_modeling.py:55`: `SENTIMENT_PROB_SLOPE = 0.3`. 주석은 "constrains it to [0.2, 0.8]"라는 **기계적 설명만** 있고 empirical/이론적 근거가 없다. `ARBITRAGE_THRESHOLD=15`도 마찬가지 — "roughly 15pp disagreement"라는 동어반복. 심사위원 Q&A에서 "왜 0.3인가"를 물으면 답이 없다.

#### 4. 프록시 불일치 = 논리적 결함
Polymarket degen은 Twitter/Discord/Telegram에서 alpha를 얻는다. Google News RSS 헤드라인은 **후행 지표**다. 시장이 이미 반영한 후에 나오는 신호를 "arbitrage signal"이라 부르는 것은 시간축 인과관계 위반이다.

#### 5. Zerve 플랫폼 활용 증거 = 없음
`docs/ZERVE_INTEGRATION.md`는 "Recommended path"라는 **미래형** 문서다. 체크리스트는 전부 미체크. 즉 **Public Zerve Project URL도, API deployment도, 실제 실행 증거도 0**. 로컬 Streamlit이 HTTP 200 반환하는 건 Zerve 해커톤 채점과 무관하다.

#### 6. 백테스트 스텁
`bias_modeling.py:467-511` `backtest_bias_signal`은 `.describe()`만 리턴. 주석 자체가 *"Without resolved-market data, we cannot compute true precision/recall"*라고 자백.

### 기준별 현실 점수

| 기준 | 가중치 | 점수 | 근거 |
|---|---|---|---|
| Analytical Depth | 35% | **3** | 선형 식 + 미검증 상수, 백테스트 없음 |
| E2E Workflow | 30% | **2** | Zerve 배포 증거 0, 로컬 Streamlit만 |
| Storytelling | 20% | **5** | README 깔끔, 그러나 "arbitrage" 과장 |
| Creativity | 15% | **4** | 축소된 ideation, 흔한 조합 |

**가중 합: 3.35/10.** 상위 3위 들려면 **모든 기준 7+** 필요. 현재 스코어로는 불가능.

### 1일 최대 ROI 행동
**Zerve 노트북에 실제로 업로드하고 Public URL 발급받아 API Route 1개라도 라이브로 띄워라.** `docs/ZERVE_INTEGRATION.md:42-71` 단계를 *말 그대로* 실행. 이것 하나로 End-to-End Workflow 30% 점수가 2→6으로 뛴다 (가중 +1.2점). 모델 개선보다 압도적 ROI.

### 판정
> **나라면 이 제출물을 상위 45-55%에 놓겠다.**

---

## 🔴 Scientist-high 비평가 (UC Berkeley 통계학 교수 관점)

### 방법론 심사평

#### 1. "Calibration" 용어 오남용 — 심각 (severe misnomer)
`bias_modeling.py:258`에서 `calibration_gap = abs(yes_prob - sentiment_yes_prob)`는 단 두 스칼라의 L1 거리. Calibration은 정의상 **joint distribution** 위에서 정의되는 개념 — Brier score, ECE, reliability diagram — 이며 단일 마켓에서 산출 불가능. 팀은 `bias_modeling.py:317-321` docstring에 "strict statistical parlance this is a *signal divergence*, not a Brier/reliability calibration"이라고 **자백**했음에도 컬럼명·UI·변수명을 그대로 둔 것은 의도적 가림. Tetlock 기준으로는 용어 오용 → 즉시 desk reject.

#### 2. `0.5 + polarity × 0.3` — **구조적 극단-마켓 자동선택 버그**
`bias_modeling.py:55, 138`. TextBlob 헤드라인 polarity의 경험분포 99%ile ≈ 0.3–0.5 → 실사용역 `sentiment_yes_prob ∈ [0.35, 0.65]`. 따라서 `market_yes_prob`이 0.05 또는 0.95인 마켓에서는 `calibration_gap ≥ 0.30` **항상** 성립. 여기에 `confidence` 가중치만 붙으면 `bias_score ≥ 15` 거의 자동. **이 탐지기는 arbitrage를 찾는 것이 아니라 "확률이 극단인 마켓을 랭킹"하는 sorter다.**

#### 3. `log1p(m)/log1p(20)` — **CLT 위반 포화점**
`bias_modeling.py:160-163`. 헤드라인 polarity SD ≈ 0.25 가정 시 SEM=0.1 달성에 n≈6이 아니라 n≈**63**. 20에서 포화는 2σ 이상 과신. **더 심각한 문제:** `mention_volume`은 `len(items[:limit])`로 **한도 15에 잘림**. 즉 "saturation=20"은 도달 불가능한 상한이며, 설계와 구현이 모순. 확신도는 항상 `< log1p(15)/log1p(20) ≈ 0.91`.

#### 4. 표준 방법 회피
Platt scaling / isotonic regression / logit `σ(β₀+β₁·polarity)` 중 **어느 것도** 적용 안 됨. 자의적 선형계수 0.3에 대한 fit·cross-validation·prior 근거 **0건**. Journal of Forecasting 기준: 방법론 섹션 공백 → reject.

#### 5. TextBlob 도메인 부적합
`sentiment_analyzer.py:9, 97-98`. TextBlob은 Pattern 라이브러리 기반 2013 영화평 lexicon. "Trump crashes in polls"의 "crashes"는 음수로, "Bitcoin rallies"의 "rallies"는 중립으로 처리됨 — 예측시장 도메인 완전 역방향. 2026년 기준 FinBERT·Claude·GPT-4o embedding sentiment 대비 약 **15–20년** 뒤처진 선택.

#### 6. IV validity 위반
측정대상(Polymarket 베터 belief) ≠ 측정도구(Google News RSS 15건). 두 집단은 (a) 정보 접근원, (b) 반응 지연(뉴스→베팅 평균 lag 수 시간), (c) 선택편향(Polymarket ≠ general public)에서 상이. `sentiment ≈ market prior`라는 가정은 **검증되지 않은 identifying assumption**.

#### 7. 백테스트 부재 — 치명적
`bias_modeling.py:467-511`의 `backtest_bias_signal`은 `.describe()` 래퍼일 뿐이며 `status="descriptive-only"`로 자백. `polymarket_client.py:92-163`의 `get_resolved_markets_df`는 존재하지만 bias_score와 resolved_yes를 **join하는 코드가 0줄**. Precision/Recall/Brier 계산 없음. "arbitrage detector"라는 주장과 empirical validation 0건의 조합은 사기적.

#### 8. 15/15 pytest = 방법론 검증 아님
`test_bias_score_range`가 0–100 범위를 확인하는 것은 **type consistency**일 뿐 **construct validity**가 아님. 팀이 이를 혼동하는 것은 psychometrics 101 미이수.

### 논문화 요구사항
(a) Resolved markets N≥500에서 Brier score·ECE·AUC 보고, (b) baseline: market_prob-only, (c) sentiment 모델 FinBERT 교체 ablation, (d) `σ(β₀+β₁·polarity)` logit fit, (e) bootstrap CI, (f) out-of-sample temporal split, (g) Platt scaling post-processing.

### 점수: **2.0 / 10**
(학부 캡스톤 5점보다 낮음 — 용어 사기·검증 부재·구조적 버그 삼중고. 구현 품질·DI 패턴·테스트 인프라는 +0.5 가산.)

### 판정
> **이 시스템을 'arbitrage detector'라 부르는 것은 통계학에 대한 직무유기이자 "극단 확률 마켓 자동 정렬기"에 calibration 상표를 붙인 광고 행위이다.**

---

## 🔴 Architect 비평가 (Staff+ 엔지니어 관점)

### 혹독한 코드 리뷰

#### 1. 테스트는 동어반복이다
`tests/test_bias_modeling.py:58-59` — `bias_score` 검증이 `>=0, <=100`뿐. `round(calibration_gap * confidence * 100, 2)` 공식상 이 범위는 수학적으로 보장되어 있어 **어떤 구현 버그도 잡지 못한다**. `test_arbitrage_flag_for_high_gap`은 gap=0.70, mentions=25로 bias≈70을 만들어 threshold=15를 아득히 넘는다. 경계값(정확히 15.0, 14.99, mentions=0 edge)은 한 건도 없다. `test_polymarket_client.py:63`의 monkeypatch는 세션 응답 스키마를 자신이 정의하고 자신이 파싱한다. 실제 Gamma API 스키마 회귀는 0% 커버됨.

#### 2. `**legacy_kwargs` = 부채 고백
`zerve_app/bias_modeling.py:282, 334-339`. 같은 의미의 인자를 4개 이름으로 받는 것은 설계가 아니라 변명. `test_dependency_injection_legacy_kwargs`는 **Fix A와 Fix C가 병렬 작업 중 시그니처 합의에 실패했다는 공개 증거**. 프로덕션이라면 테스트를 고치고 legacy 경로를 지우거나 deprecation warning + 삭제 일정 필수. 현재는 `logger.debug`로 조용히 무시.

#### 3. `zerve_integration.py`는 스캐폴드 기만
`zerve_app/zerve_integration.py:29-31`에서 `ZERVE_PROJECT_ID`, `ZERVE_API_KEY`를 읽지만 전체 파일에서 **사용처는 `report`에 echo하는 단 한 줄뿐**. 어떤 Zerve SDK/엔드포인트도 호출하지 않는다. `IS_ZERVE_RUNTIME`은 선언 후 미사용(데드코드). 이 모듈은 Zerve 통합이 아니라 "Zerve 통합처럼 보이는 래퍼"다. 심사 기준 대비 misrepresentation.

#### 4. 근본 버그: `yes_prob[0]` 하드코딩
`zerve_app/bias_modeling.py:180-182`가 index 0을 YES로 고정. 그러나 `data/polymarket_client.py:73-78`에서 `outcomes` 리스트를 별도 파싱해 DataFrame에 보관함에도 `compute_bias_for_market`에는 전달하지 않는다. Polymarket이 `["No","Yes"]` 순서를 반환하는 시장(실제로 존재)에서 **모든 신호가 반전**된다. `outcomes`를 받아 `outcomes.index("Yes")`로 매칭해야 정합. 수학 이전에 데이터 계약이 깨져 있다.

#### 5. 패키징 미완성
`app/main.py:20-26` — `pyproject.toml:19-20`에서 패키지를 선언하고도 `sys.path.insert` fallback이 살아있다. `pip install -e .` 한번만 했으면 불필요. Fix B가 주석으로 "fallback"이라 자백. 두 가지 중 하나를 선택하지 못한 상태.

#### 6. Silent 실패 다발
- `data/sentiment_analyzer.py:5-8`: defusedxml이 `requirements.txt`에 pinned인데도 ImportError fallback. fail-silent. XXE 방어 포기 가능
- `data/polymarket_client.py:59, 129`: 네트워크 실패를 빈 DataFrame으로 swallow. 호출자는 "0개 시장"과 "API 다운"을 구별 불가
- `zerve_app/bias_modeling.py:365-370`: 업스트림 누락 시 `[0.5, 0.5]`로 **전 행 덮어쓰기**. 모든 시장이 중립이 되고 bias_score=0이 되지만 사용자는 정상처럼 본다
- `data/sentiment_analyzer.py:87`: `ET.fromstring`이 raise 시 except 없음. `ParseError`는 Streamlit까지 전파되어 tab4가 폭발

#### 7. ThreadPool 무방비
`zerve_app/bias_modeling.py:410` — `max_workers=5` 고정. `sentiment_analyzer.py`의 `requests.Session`은 adapter/Retry 미설정. Google News RSS가 429를 뱉으면 5 스레드가 동시에 재시도 없이 0을 반환하고, mentions=0 → confidence=0 → bias=0 → 전 시장 "정렬됨". 조용한 정렬 편향.

#### 8. Calibration 용어 오용
`README.md:21-35`는 "calibration"이라 주장하지만, 통계학에서 calibration은 예측확률 대 실현빈도(Brier/reliability)다. 본 구현은 두 **신념(belief) 간 차이**일 뿐. `bias_modeling.py:316-321` docstring은 이를 "signal divergence"로 자인하면서도 README/UI에 반영 없음. 심사위원 기준 정직성 감점 요소.

#### 9. Streamlit 캐시 = 전역
`app/main.py:31` `@st.cache_data(ttl=300)`는 키가 인자(`limit`)뿐이고 프로세스 공유. 두 사용자가 `limit=8`을 요청하면 서로의 결과를 공유한다.

#### 10. Architect APPROVE = circular
**Opus가 Opus를 검증했다. 같은 기저 모델·같은 context window·같은 가정.** 이는 code review가 아니라 self-consistency check. 독립 검증은 (a) 다른 모델 패밀리, (b) 실제 Polymarket 라이브 호출 + 스키마 diff, (c) 휴먼 staff 리뷰 중 최소 하나를 요구. "APPROVED"는 신뢰 신호가 아니다.

#### 11. "15 에이전트 병렬"의 비용
병렬 실행이 **Fix A ↔ Fix C 시그니처 드리프트**와 **outcomes 미전달**을 동시에 만들었다. 병렬 워커가 많을수록 계약 합의 실패 확률 증가. `legacy_kwargs`는 오케스트레이션 실패의 화석이다.

### 판정
> **Production 배포? No.** — Zerve 통합이 허구, YES/NO 라벨 가정 버그, 테스트가 사실상 0 커버리지. 해커톤 데모용 PoC로만 허용.

---

## 🔴 Designer-high 비평가 (데이터 저널리즘/UX 관점)

### UI/스토리텔링 비평

#### 1. 4개 탭은 에디토리얼 실패의 자백
"🔥 Hot Opportunities"와 "📊 All Markets"는 같은 데이터의 필터 뷰. 탭을 나눈 순간 비전문가는 "이 둘의 관계가 뭐지?"를 추론해야 하고, "Distribution"은 왜 별도 탭인지 이유가 없다. FiveThirtyEight라면 상단에 한 문장 리드("지금 Polymarket에서 가장 비이성적으로 과열된 베팅 3개")와 그 아래 시각적 증거 하나로 끝낸다. **첫 5초에 사용자가 알게 되는 것: "뭔가 숫자가 많다."**

#### 2. KPI 카드는 질문 없는 답
`Mean Bias Score 12.4` — 12.4가 평소 대비 높은가? 어제는? 기준선이 없는 평균은 노이즈. `Max Calibration Gap 0.54`는 단위도 맥락도 없다. 차라리 "8개 마켓 중 3개가 뉴스 논조와 반대 방향으로 베팅 중"이라는 **문장형 KPI** 하나가 4개 metric 카드보다 강력.

#### 3. "Calibration Gap"을 제목에 넣은 것 자체가 오류
타이틀에 "Bias & Arbitrage Detector"는 전문가 언어. 평범한 방문자가 이해할 언어는 "뉴스는 나쁜데, 시장은 왜 낙관적일까?" 같은 질문형. Methodology 탭(tab4)에 LaTeX 수식을 넣은 것은 스토리텔링이 아니라 논문 부록.

#### 4. Rationale은 스프레드시트 각주 톤
`"시장은 YES 72%로 과열. 뉴스 감성(+0.65)은 더 신중."` — 주어가 없고, 인간이 등장하지 않는다. The Pudding이라면 "연준이 금리를 내릴 거라고 트레이더들은 72% 확신한다. 기자들은 그렇게 생각하지 않는다." **인물·긴장·대조**가 있어야 rationale. 게다가 `expander`로 숨겨놨다 — 스토리를 클릭해야 보이게 만드는 것은 자살.

#### 5. Scatter chart는 독자를 버린다
yes_prob vs sentiment_polarity에 identity line도, quadrant 라벨도, 주석도 없다. 독자는 "오른쪽 아래 점이 뭐가 특별한지" 모른다. bar_chart는 `df.set_index("question")`로 X축이 50자 질문 텍스트 — 읽을 수 없고, 정렬도 안 됐다. 진짜 필요한 차트는 각 마켓 한 줄에 market_prob과 sentiment_prob을 dumbbell로 나란히 놓고 gap을 빨간 선으로 잇는 **Olympic-medal/dumbbell chart**.

#### 6. 타겟 사용자 부재
현 UI는 트레이더에게는 느리고, 저널리스트에게는 얕고, 심사위원에게는 생소. "개인 관찰자에게 주 1회 편향 리포트를 보여주는 뉴스레터 앱"이라고 정의했다면 탭도 KPI도 지금과 달랐을 것.

#### 7. DataFrame 질문 텍스트 줄바꿈 파괴 + 모바일
`layout="wide"` + `st.dataframe` + 긴 질문 문자열 = 가로 스크롤 지옥. 모바일에서는 심사위원이 폰으로 열면 즉시 닫는다.

#### 8. 데모 영상 3분 시나리오가 불가능한 구조
현재 구조로는 "탭1 보여주기 → 탭2 보여주기 → 탭3 보여주기"의 지루한 투어. 내러티브 축(특정 마켓 하나를 클릭해 그 편향이 어떻게 생겼는지 추적)이 UI에 없다.

### Top 5 즉시 개선 권고

1. **상단 히어로를 "한 문장 리드 + 단일 스타 마켓 카드"로 교체.** 가장 편향된 마켓 1개를 크게 보여주고 "Polymarket은 이 사건이 일어날 확률을 72%로 본다. 뉴스는 38%를 암시한다. 누가 맞을까?" 같은 질문형 헤드라인. 탭 4개를 1개 스크롤 페이지로 접기.

2. **Dumbbell chart 도입.** 각 마켓에 대해 `market_prob`와 `sentiment_implied_prob`를 수평선 위 두 점으로, gap은 굵은 빨간 선으로. 정렬은 gap 내림차순. matplotlib/altair로 커스텀(st.bar_chart 버리기). 이것이 유일한 시각적 "와" 포인트.

3. **KPI 카드를 문장형 1개로 교체.** "오늘 스캔한 8개 마켓 중 **3개**가 뉴스 논조와 반대 방향으로 과열 — 평균 대비 2배." 숫자가 아닌 해석을 보여준다.

4. **Rationale 리라이트 + 노출.** expander에서 꺼내고, 템플릿에 주어(트레이더/기자/군중) 넣기. "트레이더들은 72% 확신한다. 지난 48시간 뉴스는 절반만 동의한다." 인간적 톤.

5. **브랜드 컬러 + 용어 교체.** `.streamlit/config.toml`에 다크 배경 + 시그니처 컬러 1개(예: 진한 오렌지 #E8532A). "Calibration Gap" → "뉴스 vs 베팅 격차". "Bias Score" → "과열도 0–100". 제목에서 "Detector" 빼고 "시장은 뉴스를 믿지 않는다"로.

### 판정
> **이 UI는 Storytelling & Clarity 20% 기준에서 3/10점을 받을 것이다** — 데이터는 있지만 주장(thesis)이 없고, 비전문가가 첫 화면에서 얻는 감정적·지적 후크가 제로이기 때문.

---

## 🎯 1일 최대 ROI 행동 (4명 합의)

| 비평가 | 권고 | 예상 점수 상승 |
|--------|------|---------------|
| **critic** | Zerve 노트북에 실제 업로드하고 Public URL + API Route 1개 라이브 배포 | E2E Workflow 2→6 (가중 +1.2점) |
| **designer** | 히어로 섹션을 한 문장 리드 + 단일 스타 마켓 카드 + dumbbell chart 1개 | Storytelling 3→6 (가중 +0.6점) |
| **scientist** | Polymarket resolved markets로 Brier score 1개라도 보고 | Analytical Depth 2→4 (가중 +0.7점) |
| **architect** | `outcomes` 리스트로 Yes index 매칭, `yes_prob[0]` 하드코딩 제거 | Correctness 회복 (필수) |

**합산 잠재력:** 3.35 → ~5.85 (+2.5점). 여전히 상위 3위는 불가능하지만 상위 20%까지 상승 가능.

---

## 🏛️ 4명의 한 줄 평결

| 비평가 | 한 줄 평 |
|--------|---------|
| **critic** | "나라면 이 제출물을 **상위 45-55%**에 놓겠다." |
| **scientist** | "이 시스템을 'arbitrage detector'라 부르는 것은 통계학에 대한 직무유기이자 **'극단 확률 마켓 자동 정렬기'에 calibration 상표를 붙인 광고 행위**이다." |
| **architect** | "Production 배포? **No.** Zerve 통합이 허구, YES/NO 라벨 버그, 테스트 커버리지 사실상 0." |
| **designer** | "Storytelling & Clarity **3/10**. 데이터는 있지만 주장(thesis)이 없고, 비전문가가 첫 화면에서 얻는 감정적·지적 후크가 제로." |

---

## 🪞 가장 쓴 진실

### 1. 검증의 자기참조 루프
> "15 에이전트 병렬 검토 + pytest 15/15 + Architect APPROVE"는 코드가 잘 만들어진 증거가 아니라, 자동화가 자기 자신을 검증했다는 증거일 뿐이다.

### 2. 인간의 호기심 부재
> 진짜 빠져 있는 것은 "데이터에 대한 사람의 호기심"이다. 어떤 마켓이 왜 틀렸는지, 그래서 어떻게 돈을 벌 수 있는지, 군중이 왜 그렇게 행동했는지 — 이 질문에 대한 답이 코드 어디에도 없다.

### 3. 진짜 경쟁자
> 이 프로젝트의 진짜 경쟁자는 다른 참가자 1,499명이 아니라 "ChatGPT로 30분 만에 같은 것을 만들 수 있다"는 사실이다. Analytical Depth 35%를 방어하려면 30분으로 만들 수 없는 무언가가 필요하다. 현재 그 무언가가 없다.

---

## 🧭 다음 행동 옵션

1. **손절 — 이대로 제출.** 상위 45-55% 수용.

2. **ROI 상위 3개 실행** (4명 합의 항목)
   - `yes_prob` 버그 수정 (architect)
   - Dumbbell chart + 히어로 섹션 (designer)
   - 실제 Zerve 배포 (critic)
   - 반나절~하루 작업

3. **방향 전환**
   - Google News → Reddit (r/PredictionMarkets)
   - TextBlob → Claude API 감성 분석
   - "calibration" 용어 제거 → "signal divergence"
   - Polymarket resolved markets로 Brier score 백테스트
   - 1-2일 작업

4. **완전 재시작**
   - ideation.md의 다른 아이디어(지정학 나비효과, 기후-스포츠)로 선회
   - 해커톤 마감(2026-04-29)까지 18일 남음

---

## 📎 참고

- 평가 대상 커밋 상태: 4 Phase 워커플로우 완료 후 (Phase 1 구현 + Phase 2 검증 + Phase 3 수정 + 최종 APPROVE)
- Pytest: 15/15 통과 (단, architect 지적대로 커버리지 실질적 0%)
- 비평 에이전트 모델: 4× Opus
- 관련 파일:
  - [zerve_app/bias_modeling.py](../zerve_app/bias_modeling.py)
  - [zerve_app/zerve_integration.py](../zerve_app/zerve_integration.py)
  - [app/main.py](../app/main.py)
  - [data/polymarket_client.py](../data/polymarket_client.py)
  - [data/sentiment_analyzer.py](../data/sentiment_analyzer.py)
  - [tests/test_bias_modeling.py](../tests/test_bias_modeling.py)
  - [README.md](../README.md)
  - [ideation.md](../ideation.md)
  - [HACKATHON_INFO.md](../HACKATHON_INFO.md)
