# Product Requirements Document — MagicSquare (4×4 Magic Square Solver)

> 4×4 Magic Square 의 빈칸 2개를 채우는 결정적 솔버.
> 알고리즘 난이도가 아닌 **레이어 분리 · 계약 기반 테스트 · 리팩터링** 훈련을 위한 학습용 프로젝트.

---

## 0. 문서 메타데이터

| 항목 | 값 |
|---|---|
| 문서 버전 | 0.1.0 (Draft) |
| 최종 수정일 | 2026-04-28 |
| 작성자 | Magic Square TDD |
| 상태 | Draft — 1차 리뷰 전 |
| 정본 (Source of Truth) | 본 문서. `README.md` 는 요약·인용본. |

### 변경 이력 (Change Log)

| 버전 | 날짜 | 변경 내용 | 작성자 |
|---|---|---|---|
| 0.1.0 | 2026-04-28 | 초안 작성. Frozen Contract / ECB / TDD 정책 반영. | — |
| 0.2.0 | 2026-04-28 | §11.5 Dual-Track Test Discipline 신설 (UX Contract / Logic Rule / 3단 매핑표 / Decision 필터). §1.3·§2.1·§13.3·§15·§16·§17 정합성 업데이트. ADR-0001 (MLOps Triple-Track) 별도 등록. | — |
| 0.3.0 | 2026-04-28 | §11.5.7 위반 차단 게이트 정적화 — **AR-DT-02** (`.github/pull_request_template.md`), **AR-DT-03** (`tests/architecture/test_scenario_mapping_registry.py`, 5 케이스), **DT-04** (`tests/architecture/test_decision_filter.py`, 3 케이스) 가 모두 가동. `.github/workflows/ci.yml` 로 push/PR 자동 강제. §13.2·§13.3 의 (M5+) 항목 중 *3 단 매핑표 등재 강제* 와 *PR 트랙 체크박스* 가 사전 가동됨을 반영. 본 라운드 산출물은 `Report/9.TODO_Board_And_DualTrack_Meta_Gates_Report.md` 에 기록. | — |

---

## 1. 개요 (Overview)

### 1.1 한 줄 정의
빈칸이 정확히 2개 존재하는 4×4 행렬을 입력으로 받아, 마방진(모든 행·열·대각합 = 34) 이 되도록 두 빈칸을 채워주는 결정적 솔버.

### 1.2 배경
시중에는 마방진 알고리즘 구현 예제가 풍부하다. 본 프로젝트가 차별화되는 지점은 **알고리즘이 아니라 다음 세 가지를 코드 레벨에서 강제·검증**한다는 점이다.
1. ECB(Entity-Control-Boundary) 의존성 방향
2. Frozen Contract 기반 입출력 / 에러 코드
3. Red → Green → Refactor 사이클 준수

### 1.3 학습 목표 (Learning Outcomes)
- 도메인 → 유스케이스 → 경계 의 의존 방향을 코드/테스트로 강제하는 방법 체득
- 동일한 Contract Test 가 여러 Adapter 에서 통과함을 통해 **추상화의 효용** 을 체감
- 한 PR 에 하나의 phase(Red / Green / Refactor) 만 담는 훈련
- **Dual-Track Test Discipline**: UI 와 Logic 두 트랙을 *어휘 분리* + *트랙 독립성* 으로 동시에 굴리는 훈련 (§11.5)

---

## 2. 목표 / 비목표 (Goals / Non-Goals)

### 2.1 Goals
- G-01: 4×4, 빈칸 정확히 2개에 한해 결정적(deterministic) 솔버 제공
- G-02: 입출력 / 에러코드 Frozen Contract 준수
- G-03: Repository Adapter 교체 가능 (InMemory / File, 추후 확장)
- G-04: 레이어별 커버리지 목표 달성 + 아키텍처 정적 검증 통과
- G-05: `.cursorrules` 기반 코드 스타일 / 금지 패턴 위반 0건
- G-06: M5 (Web UI) 부터 **UI Track** 과 **Logic Track** 을 분리하여 Dual-Track TDD 로 운영 (§11.5)

### 2.2 Non-Goals
- NG-01: 임의 크기 n×n 마방진
- NG-02: 빈칸 개수 ≠ 2 인 입력 처리
- NG-03: 성능 최적화 (병렬화, JIT, GPU 등)
- NG-04: 인증·권한·멀티테넌시
- NG-05: 국제화 (i18n) / 다국어 에러 메시지

---

## 3. 사용자 / 페르소나 (Users / Personas)

| ID | 페르소나 | 목표 | 사용 방식 |
|---|---|---|---|
| P-01 | 학습자 (Primary) | TDD/Clean Architecture 훈련 | 테스트 작성 → 구현 → 리팩터링 사이클 반복 |
| P-02 | 리뷰어/멘토 | 레이어 위반·테스트 누락 점검 | PR 리뷰, `tests/architecture/` 결과 확인 |
| P-03 | 자동화 도구 (CI / Cursor Agent) | `.cursorrules` 정책 검증 | 정적 분석, Lint, 커버리지 게이트 |

---

## 4. 사용자 스토리 (User Stories)

> 각 스토리의 acceptance scenario 는 `demo.py` 의 CASE 1~7 및 `tests/integration/` 으로 검증된다.

- **US-01** *(정상 — 작은 후보 우선)*
  학습자로서, 빈칸 2개가 있는 유효한 4×4 행렬을 입력하면 `[r1, c1, n1, r2, c2, n2]` 형태의 길이 6 정수 배열을 받기를 원한다.
  → `demo.py` CASE 1
- **US-02** *(정상 — 큰 후보 우선)*
  스캔 순서상 두 번째 빈칸에 더 작은 값이 들어가야 풀리는 케이스에서도 동일 계약을 따르기를 원한다.
  → `demo.py` CASE 2
- **US-03** *(정상 — 모서리 빈칸)*
  빈칸이 비인접 위치에 있어도 정상 동작해야 한다.
  → `demo.py` CASE 3
- **US-04** *(에러 — 형상 위반)*
  4×4 가 아닌 입력에 대해 `E-SHAPE-001` / `E-SHAPE-002` 를 받기를 원한다.
- **US-05** *(에러 — 빈칸 수 위반)*
  빈칸이 1개 또는 3개 이상인 입력에 대해 `E-BLANK-001` / `E-BLANK-002` 를 받기를 원한다.
- **US-06** *(에러 — 값 범위/중복)*
  값이 0 미만 / 16 초과이거나 비-0 값이 중복이면 `E-VALUE-001` / `E-VALUE-002` / `E-DUP-001` 을 받기를 원한다.
- **US-07** *(에러 — 풀이 불가)*
  마방진을 만들 수 있는 배치가 존재하지 않으면 `E-UNSOLVABLE-001` 을 받기를 원한다.
- **US-08** *(저장소 교체)*
  Repository 를 InMemory ↔ File 로 교체해도 동일 입력에 대해 동일 출력을 받기를 원한다.

---

## 5. 기능 요구사항 (Functional Requirements)

### FR-INPUT — 입력 검증
입력 검증은 다음 **결정적 순서**로 수행되며, 첫 번째 위반에서 즉시 `BoundaryException` 을 발생시킨다.

| 순서 | 코드 | 조건 |
|---|---|---|
| 1 | `E-SHAPE-001` | 입력이 `list[list[int]]` 형태가 아니거나 행 수가 4가 아님 |
| 2 | `E-SHAPE-002` | 임의 행의 열 수가 4가 아님 |
| 3 | `E-VALUE-001` | 셀 값이 정수가 아니거나 0 미만 (bool 도 비허용) |
| 4 | `E-VALUE-002` | 셀 값이 16 초과 |
| 5 | `E-BLANK-001` | 빈칸(0) 개수가 2 미만 |
| 6 | `E-BLANK-002` | 빈칸(0) 개수가 2 초과 |
| 7 | `E-DUP-001` | 비-0 값이 중복 |

### FR-SOLVE — 풀이 알고리즘
- 후보 결정: 사용되지 않은 두 값 `(a, b)` 을 `MissingNumberCalculator` 가 산출
- 두 후보를 행 우선 스캔 순서의 두 빈칸에 (Try-1) 작은 값 → 큰 값, (Try-2) 큰 값 → 작은 값 순으로 시도
- 마방진 불변식(`MagicSquareSpecification`: 모든 행·열·대각합 = `MAGIC_CONSTANT = 34`)을 만족하는 최초 배치를 채택
- 둘 다 실패 시 `UnsolvableException` → boundary 에서 `E-UNSOLVABLE-001` 로 변환

### FR-OUTPUT — 출력 계약
- 형식: `list[int]`, **길이 6 고정**
- 의미: `[r1, c1, n1, r2, c2, n2]`
- 좌표는 **1-index** (1~4)
- `(r1, c1)` 은 행 우선 스캔에서 첫 번째 빈칸, `(r2, c2)` 는 두 번째
- `n1, n2` 는 결정된 배치 순서 그대로 (정렬 금지)

### FR-PERSIST — 저장소 계약 (Port: `MatrixRepository`)
| 메서드 | 시그니처 | 비고 |
|---|---|---|
| save | `save(identifier: str, grid: Grid) -> None` | 동일 id 재호출 시 마지막 호출이 승리 (REPO-2) |
| load | `load(identifier: str) -> Grid` | 미존재 / 손상 시 예외 |
| exists | `exists(identifier: str) -> bool` | — |
| delete | `delete(identifier: str) -> None` | — |

#### Adapter Contract (REPO-1 ~ REPO-5)
- **REPO-1**: `save(id, x)` 직후 `load(id)` 는 동일한 `Grid` 를 반환한다.
- **REPO-2**: 동일 id 로 두 번 `save` 시 두 번째가 승리한다.
- **REPO-3**: 원본 객체의 외부 변형은 저장된 값에 영향을 주지 않는다.
- **REPO-4**: 로드된 객체의 외부 변형은 저장된 값에 영향을 주지 않는다.
- **REPO-5**: 저장 데이터가 손상된 경우 load 시 `CorruptedDataException` 을 던진다.

### FR-ERROR — 에러 코드 카탈로그 (Frozen)

| 코드 | 메시지 | 발생 레이어 |
|---|---|---|
| `E-SHAPE-001` | Input matrix must be a 4x4 array. | boundary |
| `E-SHAPE-002` | Each row of the input matrix must have exactly 4 columns. | boundary |
| `E-VALUE-001` | Cell values must be greater than or equal to 0. | boundary |
| `E-VALUE-002` | Cell values must be less than or equal to 16. | boundary |
| `E-BLANK-001` | Input matrix must contain exactly 2 blank cells (value 0). | boundary |
| `E-BLANK-002` | Input matrix must contain exactly 2 blank cells (value 0). | boundary |
| `E-DUP-001` | Non-zero values must not be duplicated. | boundary |
| `E-UNSOLVABLE-001` | No valid magic square placement exists for the given input. | boundary (domain → boundary 변환) |
| `E-INTERNAL-001` | Internal integrity violation: domain returned an invalid placement. | boundary |

> 메시지 텍스트는 **정확 일치(exact match)** 로 테스트되므로 변경 시 Frozen Contract 변경 절차(§7.2)를 따른다.

---

## 6. 입출력 계약 (Frozen Contract)

### 6.1 정의
"Frozen Contract" 란 외부에 노출된 입출력 형식·에러코드·메시지의 집합으로, **변경 시 다운스트림(테스트, 다른 인터페이스, 학습 자료) 모두에 동시 마이그레이션이 강제**되는 인터페이스 단위를 말한다.

### 6.2 변경 절차
1. PRD 의 Change Log 에 변경 사유 기록
2. 영향 받는 테스트(특히 `tests/boundary/`, `tests/integration/`) 동시 갱신
3. README 의 요약본 갱신
4. 단일 PR 에서 위 1~3 을 묶어 제출 (분할 금지)

### 6.3 도메인 상수 (Source: `domain/constants.py`)
| 상수 | 값 |
|---|---|
| `GRID_SIZE` | 4 |
| `MIN_VALUE` | 1 |
| `MAX_VALUE` | 16 |
| `BLANK_VALUE` | 0 |
| `EXPECTED_BLANK_COUNT` | 2 |
| `TOTAL_SUM` | 136 |
| `MAGIC_CONSTANT` | 34 |

---

## 7. 아키텍처 제약 (Architectural Constraints)

### 7.1 레이어 구조
```
src/magicsquare/
├── domain/        # 순수 규칙·불변량 (다른 레이어를 참조하지 않음)
├── application/   # Use Case (Port 에만 의존)
├── boundary/      # 입출력 경계 — 검증·번역
└── data/          # 저장/로드 Port + Adapter (InMemory, File)
```

### 7.2 의존성 방향 규칙 (AR-01 ~ AR-04)
- **AR-01**: 안쪽 레이어(domain)는 바깥쪽 레이어를 절대 import 하지 않는다.
- **AR-02**: application 은 boundary 를 import 하지 않는다.
- **AR-03**: 레이어 경계는 명시적 인터페이스/DTO 로만 가로지른다.
- **AR-04**: domain 은 외부 의존성 0개를 유지한다 (Python 표준 라이브러리만 허용).

### 7.3 Composition Root
- 모든 레이어 와이어링은 **`src/magicsquare/composition.py` 단 1곳** 에서만 수행된다.
- Repository, UseCase, InputBoundary, OutputBoundary 는 모두 생성자 주입(DI)으로 결합된다.

### 7.4 정적 검증
- `tests/architecture/test_layer_dependencies.py` 가 import 그래프를 분석하여 AR-01 ~ AR-04 위반을 차단한다.
- `tests/architecture/test_coverage_thresholds.py` 가 레이어별 커버리지 하한선을 게이트로 강제한다.

---

## 8. 비기능 요구사항 (Non-Functional Requirements)

### 8.1 품질
- **NFR-Q-01**: `mypy --strict` 통과
- **NFR-Q-02**: `ruff` / `black` (line length 88) 위반 0건
- **NFR-Q-03**: 모든 public 함수/메서드/클래스에 Google 스타일 docstring
- **NFR-Q-04**: 모든 함수 파라미터/반환값에 타입 힌트

### 8.2 테스트 커버리지 목표

| 레이어 | 라인 | 분기 |
|---|---|---|
| Domain | ≥ 95% | ≥ 90% |
| Boundary | ≥ 85% | ≥ 80% |
| Data | ≥ 80% | ≥ 75% |
| **전체** | **≥ 80%** | — |

### 8.3 TDD 준수
- **NFR-T-01**: 프로덕션 코드는 항상 실패하는 테스트(Red) 이후에만 추가된다.
- **NFR-T-02**: Green 단계에서 리팩터링 변경을 끼워 넣지 않는다.
- **NFR-T-03**: Refactor 단계에서 새 테스트를 추가하지 않는다.
- **NFR-T-04**: 한 PR 은 한 phase(Red / Green / Refactor) 만 담는다.

### 8.4 결정성 (Determinism)
- **NFR-D-01**: 동일 입력 → 동일 출력 (시간/난수/외부 상태 의존 금지)
- **NFR-D-02**: Property-based test (Hypothesis) 로 결정성·불변식 보장

### 8.5 이식성
- **NFR-P-01**: Python ≥ 3.11
- **NFR-P-02**: Domain 레이어는 표준 라이브러리만으로 동작
- **NFR-P-03**: Windows / macOS / Linux 어디서나 동일 결과

### 8.6 보안 / 금지 패턴 (`.cursorrules.forbidden` 발췌)
| 금지 항목 | 대안 |
|---|---|
| `print()` | `logging` 모듈 |
| 매직 넘버/문자열 | module-level UPPER_SNAKE_CASE 상수, Enum |
| `except:` (bare) | 좁은 예외 + 로깅 + 재발생 |
| `eval()` / `exec()` | `ast.literal_eval`, dispatch dict |
| 비밀 하드코딩 | 환경 변수, secret manager |
| 타입 힌트 누락 | mypy --strict 통과 |
| ECB 역방향 import | Protocol/DTO 도입 후 방향 준수 |

---

## 9. 인터페이스 (Interfaces)

### 9.1 현재 (M1~M2)
- Python API: `MagicSquareApp` (`composition.py`)
  - `solve(matrix) -> list[int]`
  - `solve_and_persist(identifier, matrix) -> list[int]`
  - `solve_from_storage(identifier) -> list[int]`

### 9.2 계획
| 인터페이스 | 매핑되는 boundary 모듈 (예정) | 특이사항 |
|---|---|---|
| CLI | `boundary/cli.py` | argparse / Click. `E-*` 코드를 비-0 exit code 로 매핑 |
| REST API | `boundary/api.py` | FastAPI. `E-*` → HTTP 4xx/5xx 매핑 표 별첨 |
| Web UI | `boundary/ui.py` | 4×4 입력 그리드 + 결과 시각화 |

> 인터페이스가 추가될 때마다 별도 ADR (Architecture Decision Record) 를 `docs/adr/` 에 기록한다.

---

## 10. 데이터 모델 (Data Model)

### 10.1 도메인 객체 (불변, 외부 의존성 0)
- `Grid` — 4×4 정수 행렬, 생성 시 형상 보장
- `Position` — `(row, col)` (도메인 내부 0-index)
- `Cell` — 위치 + 값
- `MissingPair` — 사용되지 않은 두 값
- `Placement` — 두 위치에 두 값을 배치한 결과 (boundary 에서 1-index 6-튜플로 직렬화)

### 10.2 도메인 서비스
- `BlankFinder` — 행 우선 스캔으로 빈칸 위치 추출
- `MissingNumberCalculator` — 사용되지 않은 두 값 계산
- `MagicSquareSpecification` — 행/열/대각합 = `MAGIC_CONSTANT` 검증
- `PlacementResolver` — Try-1 / Try-2 시도 후 첫 만족 배치 반환

### 10.3 저장소
- Port: `MatrixRepository`
- Adapter: `InMemoryMatrixRepository`, `FileMatrixRepository` (JSON 직렬화)

---

## 11. 테스트 전략 (Test Strategy)

### 11.1 카테고리

| 카테고리 | 디렉터리 | 책임 |
|---|---|---|
| Domain | `tests/domain/` | 불변량·규칙·결정성 |
| Application | `tests/application/` | Use Case 위임 검증 (도메인 서비스 호출 순서·계약) |
| Boundary | `tests/boundary/` | 입력 검증 순서, 출력 직렬화, 에러 메시지 정확 일치 |
| Data | `tests/data/` | Repository Contract Test (모든 Adapter 공유) |
| Integration | `tests/integration/` | 정상/실패/Adapter 교체 end-to-end |
| Architecture | `tests/architecture/` | 의존성 방향 + 커버리지 임계 정적 검증 |

### 11.2 컨벤션
- 패턴: AAA (Arrange-Act-Assert)
- 파일: `test_` 접두사, 함수: `test_` 접두사, 클래스: `Test` 접두사
- Fixture 스코프 기본값: `function`. `module`/`session` 은 read-only 고비용 자원에만 한정.
- Property-based: Hypothesis 로 마방진 불변식 확률적 검증

### 11.3 Contract Test
- `tests/data/matrix_repository_contract.py` 는 모든 Adapter 가 상속받아 실행한다.
- 새 Adapter 추가 시 본 Contract 통과는 **출시 차단 게이트**.

### 11.4 실행
```powershell
python -m pytest
python -m pytest --cov=magicsquare --cov-branch --cov-report=term-missing
```

### 11.5 Dual-Track Test Discipline

> **핵심 원리**: UI 는 디자인으로 RED 를 만들고, 로직은 규칙으로 RED 를 만든다 — GREEN 과 REFACTOR 는 항상 함께 간다.

#### 11.5.1 두 트랙의 정의

| 트랙 | 검증 대상 | 매핑되는 ECB 레이어 | RED 의 출처 |
|---|---|---|---|
| **UI Track** | 외부 입출력 / 화면 | `boundary/` | UX Contract (디자인·관찰 가능 상태) |
| **Logic Track** | 도메인 규칙 + 유스케이스 | `application/` + `domain/` | Logic Rule (불변식·결정) |

#### 11.5.2 트랙 독립성 (DT-01 ~ DT-03)
- **DT-01**: UI 테스트는 로직 모듈을 import 하지 않는다. 로직 테스트는 UI 모듈을 import 하지 않는다.
- **DT-02**: 두 트랙이 공유하는 것은 *boundary 의 공식 출력 형식·에러 코드·메시지* 뿐이다 (Frozen Contract).
- **DT-03**: 한 시나리오는 두 트랙 각각의 RED 테스트로 *독립 작성* 된다 — UI 트랙 RED 가 로직 구현을 기다리지 않으며, 그 반대도 같다.

#### 11.5.3 어휘 규율 (Vocabulary Discipline)

테스트 명·assertion 문구·요구사항 To-Do 작성 시 다음 동사 집합을 **반드시** 사용한다.

| UX Contract 동사 | Logic Rule 동사 |
|---|---|
| 보인다 / 안 보인다 | 허용한다 / 거부한다 |
| 가능하다 / 불가능하다 | 유지한다 / 중단한다 |
| 활성화 / 비활성화 | 반환한다 / 차단한다 |
| 포함한다 / 포함하지 않는다 | 계산한다 / 저장한다 |

#### 11.5.4 Decision 필터 (DT-04)
- **DT-04**: 위 동사들로 끝나지 않는 To-Do 는 **테스트로 변환하지 않는다**. *판단(Decision)을 포함한 항목만 변환 대상*.
  - 예) "버튼 색은 파랑" → 디자인 결정. UX Contract 동사 없음 → 테스트화 X (디자인 토큰/스토리북으로만)
  - 예) "솔브 버튼은 4×4 + 빈칸 정확히 2 일 때만 활성화" → "활성화" 동사 포함 → UI Track 테스트화 O

#### 11.5.5 시나리오 ↔ 트랙 3단 매핑 (Source of Truth)

> 본 표는 신규 시나리오 추가 시 **확장 대상**이며, 표가 갱신되지 않은 시나리오는 테스트로 작성하지 않는다.

| Scenario | Level | UX Contract (UI Track) | Logic Rule (Logic Track) | 에러코드 |
|---|---|---|---|---|
| 4×4 가 아닌 입력 | L3 | "행렬 형태 오류" 메시지가 보인다 | 입력이 거부된다 | `E-SHAPE-001` |
| 행 길이가 4 가 아님 | L3 | "행 길이 오류" 메시지가 보인다 | 입력이 거부된다 | `E-SHAPE-002` |
| 셀 값이 정수 아님 / 0 미만 | L2 | 해당 입력 필드가 빨간색으로 표시 | 입력이 차단된다 | `E-VALUE-001` |
| 셀 값이 16 초과 | L2 | 해당 입력 필드가 빨간색으로 표시 | 입력이 차단된다 | `E-VALUE-002` |
| 빈칸이 2 미만 | L3 | "빈칸 부족" 안내가 보인다 | 탐색이 중단된다 | `E-BLANK-001` |
| 빈칸이 2 초과 | L3 | "빈칸 과다" 안내가 보인다 | 탐색이 중단된다 | `E-BLANK-002` |
| 비-0 값 중복 | L3 | 중복 셀 두 개가 강조 표시된다 | 입력이 거부된다 | `E-DUP-001` |
| 풀이 가능한 배치 없음 | L3 | "해 없음" 메시지가 보인다 | 합 검증이 거부된다 | `E-UNSOLVABLE-001` |
| 정상 — 빈칸 채움 성공 | L1 | "완성!" 메시지가 보인다 + 두 셀이 채워진다 | 해가 반환된다 | (성공) |
| 솔브 버튼 활성 조건 | L1 | 4×4 + 빈칸 정확히 2 일 때만 솔브 버튼이 활성화된다 | (UX-only — Logic Rule 없음) | — |
| 풀이 결과 저장 | L2 | "저장됨" 토스트가 보인다 | 그리드가 저장된다 | (REPO-1) |
| 저장된 그리드 불러오기 | L2 | 저장된 그리드가 입력 영역에 채워진다 | 저장된 그리드가 반환된다 | (REPO-1) |

> **Level 정의**
> - **L1** Happy Path
> - **L2** 부분 실패 / 사용자 입력 정정 가능
> - **L3** 계약 위반 (Frozen Contract 의 에러 코드와 1:1 대응)

#### 11.5.6 디렉터리 매핑 (M5 착수 시 반영)
```
tests/
├── domain/         # Logic Track
├── application/    # Logic Track
├── boundary/       # Logic Track (서버측 boundary 검증)
├── data/           # Logic Track
├── ui/             # UI Track ← M5 에서 신설 (예: Vitest + Testing Library)
│   └── e2e/        # UI Track — 엔드투엔드 (Playwright 등)
├── integration/    # 두 트랙 결합 시나리오
└── architecture/   # 의존성 방향 정적 검증 + DT-01 ~ DT-04 정적 검증
```

#### 11.5.7 위반 차단 게이트
- **AR-DT-01**: `tests/architecture/` 가 UI 트랙 테스트가 `magicsquare.domain` / `magicsquare.application` 을 import 하지 않음을 정적 검증한다.
- **AR-DT-02**: PR 템플릿에 *"이 PR 은 UI Track / Logic Track 중 어느 트랙인가"* 체크박스가 강제된다.
- **AR-DT-03**: 본 §11.5.5 매핑표에 등재되지 않은 시나리오에 대한 테스트는 **리뷰에서 차단**한다.

---

## 12. 범위 외 (Out of Scope)
- OOS-01: 임의 크기 마방진
- OOS-02: 빈칸 ≠ 2 인 입력
- OOS-03: 성능 SLA / 부하 테스트
- OOS-04: 인증 · 권한
- OOS-05: 다국어 / i18n

---

## 13. 성공 지표 / Definition of Done

### 13.1 기능 DoD
- [ ] `demo.py` 의 CASE 1 ~ CASE 7 전부 통과
- [ ] InMemory ↔ File Adapter 교체 시 동일 출력 (US-08)

### 13.2 품질 DoD
- [x] *(0.3.0~)* `tests/architecture/` 17 케이스 모두 그린 — DEP-1~4, COV-1 5 종, AR-DT-03 5 종, DT-04 3 종
- [x] *(0.3.0~)* 레이어별 커버리지 목표 충족 (Domain ≥ 95%, Application ≥ 90%, Boundary ≥ 85%, Data ≥ 80%) — `tests/architecture/test_coverage_thresholds.py` 가 강제
- [ ] `mypy --strict`, `ruff`, `black` 위반 0건
- [ ] `.cursorrules.forbidden` 패턴 0건 (정적 검사)

### 13.3 프로세스 DoD
- [ ] 모든 신규 코드가 Red → Green → Refactor 순서로 커밋됨 (PR 단위로 phase 분리)
- [ ] PRD 변경 시 §7.2 Frozen Contract 절차 준수
- [x] *(0.3.0~)* `.github/pull_request_template.md` 가 트랙(UI/Logic/Architecture/Docs) + Phase(R/G/R/DOC/BREAKING) 체크박스를 강제 (AR-DT-02)
- [x] *(0.3.0~)* `tests/architecture/test_scenario_mapping_registry.py` 가 §11.5.5 매핑표 미등재 시나리오와 비-Frozen `ErrorCode` 를 차단 (AR-DT-03)
- [x] *(0.3.0~)* `tests/architecture/test_decision_filter.py` 가 `docs/TODO.md` 의 허용 동사 미준수 To-Do 를 차단 (DT-04)
- [x] *(0.3.0~)* `.github/workflows/ci.yml` 가 위 모든 정적 게이트를 push / PR 시점에 자동 강제
- [ ] (M5+) UI Track / Logic Track 이 서로의 모듈을 import 하지 않음 (DT-01) — UI Track 신설 시 `tests/architecture/test_dual_track_isolation.py` 로 활성화 예정

---

## 14. 리스크 / 가정 (Risks & Assumptions)

### 14.1 가정
- A-01: 입력은 항상 4×4, 빈칸 정확히 2 (그 외는 boundary 에서 거절)
- A-02: 학습자는 PRD/README/.cursorrules 를 정독한 상태로 PR 을 제출한다
- A-03: 단일 사용자/단일 프로세스 환경 (동시성 없음)

### 14.2 리스크
| ID | 리스크 | 완화책 |
|---|---|---|
| R-01 | Frozen Contract 변경 압박 | §7.2 변경 절차로 단일 PR 강제 |
| R-02 | 학습자가 phase 를 섞어 제출 | `.cursorrules.tdd_rules` + 리뷰어 체크리스트 |
| R-03 | Domain 레이어가 표준 라이브러리 외 의존을 들이는 사고 | `tests/architecture/` 정적 차단 |
| R-04 | 새 Adapter 가 Contract 일부만 구현 | Contract Test 상속 강제 |

---

## 15. 마일스톤 / 로드맵 (Roadmap)

| 마일스톤 | 범위 | 산출물 |
|---|---|---|
| **M1** | Domain + Application + Boundary + InMemory Adapter | `MagicSquareApp.solve()` 동작 |
| **M2** | File Adapter + Repository Contract Test | `solve_and_persist` / `solve_from_storage` |
| **M3** | CLI (`boundary/cli.py`) | `magicsquare solve <file>` |
| **M4** | REST API (`boundary/api.py`) | `POST /solve`, OpenAPI 문서 |
| **M5** | Web UI + **Dual-Track TDD 정식 도입** | 4×4 입력 그리드 + 결과 시각화. UX Contract RED 부터 시작. `tests/ui/` 신설. |
| **M6** *(보류)* | (검토 중) MLOps Triple-Track | ADR-0001 참조. 승인 시에만 착수. |

> M1, M2 는 현 코드베이스에서 이미 부분 달성 상태. M3 이후는 **각 마일스톤마다 별도 ADR 작성 후 착수**.
> M5 진입 시 §11.5 의 모든 규율(어휘 분리, 트랙 독립성, Decision 필터, 3단 매핑표)이 게이트로 작동한다.
> M6 는 현재 **Proposed** 상태이며 ADR-0001 의 Acceptance Criteria 가 충족되기 전까지 착수하지 않는다.

---

## 16. 용어집 (Glossary)
- **Magic Constant**: 4×4 마방진의 모든 행/열/대각의 합. 본 프로젝트에서는 `34`.
- **Frozen Contract**: 외부에 노출된 입출력/에러 형식의 변경 봉인 단위.
- **ECB**: Entity-Control-Boundary. Clean Architecture 의 3-레이어 변형.
- **Composition Root**: DI 와이어링이 일어나는 단일 지점.
- **Port / Adapter**: 추상 인터페이스(Port)와 그 구현(Adapter)의 분리.
- **Contract Test**: 동일 추상에 대해 구현체가 만족해야 할 행위를 검증하는 공유 테스트.
- **Red / Green / Refactor**: TDD 의 3 phase. 한 PR 은 한 phase 만.
- **Dual-Track TDD**: UI 트랙과 Logic 트랙을 어휘·모듈·테스트 디렉터리 모두에서 독립적으로 운영하는 방식 (§11.5).
- **UX Contract**: UI 트랙이 검증하는 *관찰 가능한 화면 상태*. 동사 집합: 보인다·가능하다·활성화·포함한다.
- **Logic Rule**: Logic 트랙이 검증하는 *도메인 결정·불변식*. 동사 집합: 허용·유지·반환·차단·계산·저장.
- **Decision Filter**: 위 동사로 끝나지 않는 To-Do 는 테스트로 변환하지 않는다는 사전 게이트 (§11.5.4).
- **Triple-Track** *(Proposed)*: Dual-Track 에 ML Eval Track 을 추가한 가설적 확장. 상세는 ADR-0001.

---

## 17. 참고 (References)

### 17.1 본 저장소
- `README.md` — 본 PRD 의 요약본
- `.cursorrules` — 코드 스타일 / 아키텍처 / TDD / 금지 패턴 정책
- `src/magicsquare/composition.py` — Composition Root
- `src/magicsquare/boundary/error_codes.py` — 에러 코드 정본
- `src/magicsquare/domain/constants.py` — 도메인 상수 정본
- `demo.py` — User Story 검수 시나리오
- `docs/adr/0001-mlops-triple-track.md` — MLOps 도입 검토 (Proposed)

### 17.3 교육 자료
- 강의 슬라이드 6.1 *Dual-Track UI + Logic TDD — 핵심 원리*
- 강의 슬라이드 6.2 *UX Contract · Logic Rule · 3단 매핑 표 작성*

### 17.2 외부
- Robert C. Martin, *Clean Architecture*
- Kent Beck, *Test-Driven Development: By Example*
- Vincent Driessen, *A successful Git branching model*
