# ADR-0001: MLOps 를 Triple-Track 의 세 번째 트랙으로 도입할지 여부

| 항목 | 값 |
|---|---|
| 상태 (Status) | **Proposed** — 보류 / 추가 정보 필요 |
| 결정자 | Magic Square TDD Team |
| 제안일 | 2026-04-28 |
| 결정 기한 | M5 (Web UI) 완료 후 재검토 |
| 관련 PRD 섹션 | §1.3, §2.1 G-06, §11.5, §15 (M6 보류 항목) |
| 관련 자료 | 강의 슬라이드 6.1 / 6.2 (Dual-Track UI + Logic TDD) |

---

## 1. 컨텍스트 (Context)

### 1.1 배경
현재 `MagicSquare` 프로젝트는 강의 슬라이드 6.1 / 6.2 의 *Dual-Track UI + Logic TDD* 방법론을 PRD §11.5 로 정식 채택했다. 이 위에 **MLOps 를 추가로 학습 트랙으로 운영** 하자는 제안이 있다.

### 1.2 슬라이드 방법론의 핵심 규율 (재요약)
- **트랙 독립성**: UI 테스트는 로직을 모르고, 로직 테스트는 UI 를 모른다 (DT-01).
- **어휘 분리**:
  - UX Contract → 보인다 / 가능하다 / 활성화 / 포함한다
  - Logic Rule → 허용 / 유지 / 반환 / 차단 / 계산 / 저장
- **Decision 필터**: 위 동사로 끝나지 않는 To-Do 는 테스트로 변환하지 않는다 (DT-04).

### 1.3 현재 도메인의 성격
- 4×4 마방진, 빈칸 정확히 2 — **완전히 결정적 (deterministic)**.
- 모든 결정 임계값이 도메인 규칙(`MAGIC_CONSTANT = 34`, `MAX_VALUE = 16`)으로 고정.
- 학습 데이터·확률·신뢰구간 개념이 발생할 자연스러운 자리가 없음.

---

## 2. 결정 동인 (Decision Drivers)

### 2.1 어휘 충돌 (가장 큰 동인)
ML 시스템의 핵심 동사는 다음과 같다.

> 예측한다 · 추론한다 · 근사한다 · 수렴한다 · (드리프트를) 감지한다 · 재학습한다 · 롤백한다

이 동사들은 모두 **확률적이며 데이터에 따라 임계값이 변한다**. 슬라이드의 Decision 필터는 *"이 입력에 대해 이 결정이 옳다"* 를 가정하는데, ML 은 *"이 입력에 대해 이 결정이 95% 신뢰 구간에서 옳다"* 만 보장한다.

→ ML 동사를 UX Contract 또는 Logic Rule 동사 집합 안에 강제로 끼워 넣으면 **Decision 필터의 게이트 기능이 무력화** 된다.

### 2.2 사이클 충돌
| 트랙 | 사이클 | 결정성 |
|---|---|---|
| UI Track | Red → Green → Refactor | 결정적 |
| Logic Track | Red → Green → Refactor | 결정적 |
| **ML Track** | **Eval → Regression → Deploy → Monitor** | **확률적** |

ML 의 사이클은 TDD 의 RGR 사이클과 형태가 다르다. 같은 PR 워크플로 안에 묶으면 *"Green 인지 아닌지"* 를 단정할 수 없는 PR 이 발생한다 (모델 메트릭의 분산 때문).

### 2.3 도메인 적합성 (현재로선 낮음)
4×4 마방진에서 ML 이 정당화되는 use case 는 모두 인위적이다.

| 가상의 ML 과제 | 정당화 강도 |
|---|---|
| 빈칸 값 예측 | ✗ 순수 로직이 100% 푼다 |
| 입력 난이도 분류 | ✗ "난이도" 자체가 거의 없다 |
| 풀이 시간 예측 | △ UI 가 있어야 데이터가 발생 |
| 잘못된 입력 자동 교정 | ✗ boundary 가 결정적으로 처리 |
| 도메인 확장 후 (예: Sudoku 힌트) | ○ — 단, 도메인 변경이 선행 |

### 2.4 학습 부하
세 트랙(Logic TDD / UI TDD / MLOps)을 동시에 깊게 학습하면 *각 트랙이 1/3씩 흐려질* 위험. 슬라이드 방법론이 강조하는 *어휘 규율* 은 한 가지에 깊이 몰입할 때 체화된다.

---

## 3. 검토한 옵션 (Considered Options)

### Option A — Dual-Track 유지, MLOps 도입 안 함 *(현 추천안)*
- M5 까지 슬라이드의 Dual-Track 만 운영
- MLOps 학습은 별도 저장소에서 *ML 이 자연 발생하는 다른 도메인*으로

**Pros**
- 슬라이드 방법론을 **온전한 형태로** 체화 가능
- 현재 PRD §2.2 Non-Goals 와 충돌 없음
- 학습 부하 최소

**Cons**
- 한 저장소에서 풀스택 학습을 원할 경우 만족감이 낮을 수 있음

### Option B — Triple-Track (UI + Logic + ML Eval) 동일 저장소 도입
- 본 저장소에 ML Track 을 신설
- ML 이 정당화되는 use case 를 **인위적으로** 정의해야 함

**Pros**
- 한 저장소에서 풀 트랙 운영 경험

**Cons**
- ML use case 자체를 만들어 끼워 넣어야 함 (안티패턴)
- 슬라이드의 어휘 규율을 **세 번째 동사 집합으로 확장** 해야 함 → §4 참조
- PRD 전면 개정 필요 (Goals, Non-Goals, Roadmap, 11.5.5 매핑표 모두)

### Option C — MLOps 만 별도 저장소
- 마방진은 §15 M3~M5 까지 그대로 마무리
- MLOps 는 *데이터가 자연 발생하는* 별도 프로젝트(예: 사용자 행동 예측, 추천)에서 학습

**Pros**
- 각 학습 목표가 가장 깊어짐
- 도메인 적합성 문제 해결

**Cons**
- 한 저장소 내 통합 학습 경험은 없음

---

## 4. Triple-Track 채택 시 의무 사항 (If Option B is Accepted)

> 본 ADR 가 Accepted 로 전환되려면 아래 모든 항목이 사전에 정의·합의되어야 한다.

### 4.1 ML Track 의 어휘 (제3 동사 집합)
- 동사: **예측한다 / 추론한다 / 거부한다(저신뢰) / 회복한다(rollback) / 감지한다(drift) / 재학습한다**
- 슬라이드의 Decision 필터를 트랙별로 **3 분기** 시킨다:
  - UX Contract 동사로 끝나면 → UI Track
  - Logic Rule 동사로 끝나면 → Logic Track
  - ML 동사로 끝나면 → ML Track
  - 그 외 → 테스트로 변환 X

### 4.2 ML Track 의 사이클
- TDD (Red-Green-Refactor) 가 아닌 **Eval-Regression-Deploy** 사이클을 사용
- "Green" 의 정의가 다름: *Eval 메트릭이 baseline 대비 통계적으로 유의미하게 나쁘지 않을 것* (회귀 가드)

### 4.3 트랙 독립성 확장 (DT-01 의 강화)
- ML 모듈은 UI · Logic 모듈을 import 하지 않는다.
- ML 의 **결과 형식** 은 boundary 의 Frozen Contract 에 통합된다 (예: `Confidence`, `Prediction` DTO).
- 즉 *Logic Track 은 ML 의 결과 형식만 알고, 알고리즘 내부는 모른다*.

### 4.4 신규 디렉터리 / 도구
```
src/magicsquare/
├── domain/, application/, boundary/, data/    # (기존)
└── ml/                                         # (신설) ML Adapter — boundary 계층의 동급
tests/
├── domain/, application/, boundary/, data/, ui/, integration/, architecture/
└── ml/
    ├── data_contract/        # 데이터 스키마·범위·결측 등 데이터 계약 테스트
    ├── model_regression/     # 모델 회귀 (이전 모델 대비 메트릭 가드)
    ├── drift/                # 운영 드리프트 모니터
    └── pipeline/             # 학습 파이프라인 재현성 테스트
```

### 4.5 도메인 확장 (필수)
- 마방진 자체가 ML 을 정당화하지 않으므로, **ML 이 자연 발생하는 새 use case** 를 정의해야 한다.
- 후보:
  - U-ML-1: 사용자 풀이 시간 예측 (UI 사용 데이터 필요 → M5 이후만 가능)
  - U-ML-2: 잘못된 4×4 입력의 자동 교정 (단, "잘못됨" 정의가 도메인 규칙으로 결정 가능 → ML 이 필요한 자리는 좁음)
  - U-ML-3: 도메인 확장(예: 5×5, Sudoku)으로 갈아타고 거기서 힌트 생성

### 4.6 PRD 정합성 작업
- §2.1 Goals: G-07 ML Track 추가
- §2.2 Non-Goals: NG-03 (성능 최적화) 와의 경계 재정의
- §11.5.3 어휘표: 제3 컬럼 *ML Vocabulary* 추가
- §11.5.5 3단 매핑표: 4단(Scenario × UX × Logic × ML) 으로 확장
- §15: M6 를 Proposed → Accepted 로 전환
- §17.2: Aurélien Géron, *Machine Learning Engineering*, MLOps 표준 자료 추가

---

## 5. 결정 (Decision)

> **현 시점의 결정: Option A 채택 (Dual-Track 유지). Option B 는 Proposed 로 보류.**

### 5.1 보류 이유 요약
1. 슬라이드 방법론의 어휘 규율이 ML 의 확률성과 직접 충돌
2. 현 도메인이 ML 을 자연스럽게 정당화하지 않음
3. M5 (Web UI) 가 아직 미완료 — Dual-Track 자체가 *실증되지 않은 상태*에서 Triple-Track 으로 점프하면 어느 트랙도 체화되지 않을 위험

### 5.2 Option B 를 Accepted 로 전환하기 위한 Acceptance Criteria
다음 **모두**가 충족되어야 본 ADR 의 상태를 *Accepted* 로 변경한다.
- AC-1: M5 (Web UI + Dual-Track TDD) 가 §13 Definition of Done 을 모두 통과
- AC-2: §4.5 의 ML use case 후보 중 **하나가 정식으로 Goals 에 등재** (단순 예시 수준이 아닌, 학습 데이터·평가 메트릭·서빙 인터페이스가 정의됨)
- AC-3: §4.1 의 ML 동사 집합과 §4.4 의 디렉터리 구조에 대해 PRD 개정안이 작성되고 합의됨
- AC-4: §4.3 의 트랙 독립성 정적 검증을 `tests/architecture/` 가 강제할 수 있음을 확인

---

## 6. 결과 (Consequences)

### 6.1 Option A (현 결정) 의 결과

**긍정적**
- 슬라이드 방법론을 손상 없이 체화 가능
- M5 까지의 학습 경로가 명확해짐
- PRD 가 일관된 상태 유지

**부정적**
- "MLOps 를 한 저장소에서 같이 학습" 욕구는 충족되지 않음
- MLOps 학습은 별도 저장소 / 별도 시점에서 진행 필요

**리스크**
- M5 완료 후에도 ML use case 가 자연 발생하지 않을 수 있음 → 별도 도메인 선택이 더 빨라질 수 있음

### 6.2 향후 Option B 로 전환 시 예상 영향
- PRD §0 Change Log 0.3.0+ 항목 다수
- §11.5 의 어휘표 / 매핑표 구조 변경 (3단 → 4단)
- `tests/ml/` 신설 + 새 CI 게이트 (모델 회귀, 데이터 계약)
- 학습 곡선이 가파르므로 한 PR 에 다양한 트랙 변경이 섞이지 않도록 PR 가이드 추가 필요

---

## 7. 참조 (References)
- 강의 슬라이드 6.1 *Dual-Track UI + Logic TDD — 핵심 원리*
- 강의 슬라이드 6.2 *UX Contract · Logic Rule · 3단 매핑 표 작성*
- `PRD.md` §1.3, §2.1 G-06, §11.5, §15
- *Continuous Delivery for Machine Learning* — Sato, Wider, Windheuser (martinfowler.com)
- *Machine Learning Engineering* — Aurélien Géron
- *Hidden Technical Debt in Machine Learning Systems* — Sculley et al., 2015
