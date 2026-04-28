# Magic Square (4×4) — Clean Architecture × Dual-Track TDD

> **한 줄 정의** — 빈칸이 정확히 2 개인 4×4 마방진 행렬을 입력으로 받아, 모든 행·열·대각합이 34 가 되도록 두 빈칸을 결정적으로 채워 주는 솔버.
>
> **학습 목표** — 알고리즘 난이도가 아닌 **레이어 분리 · 계약 기반 테스트 · Red→Green→Refactor 사이클** 을 코드와 테스트로 *강제* 한다. 정본은 [`docs/PRD.md`](docs/PRD.md).

[![python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml) [![tests](https://img.shields.io/badge/tests-pytest-green.svg)](tests/) [![coverage](https://img.shields.io/badge/domain%20coverage-%E2%89%A595%25-brightgreen.svg)](tests/architecture/test_coverage_thresholds.py) [![architecture](https://img.shields.io/badge/ECB-enforced-success.svg)](tests/architecture/test_layer_dependencies.py)

---

## 목차

1. [프로젝트 개요](#1-프로젝트-개요)
2. [빠른 시작](#2-빠른-시작)
3. [입출력 계약 (Frozen Contract)](#3-입출력-계약-frozen-contract)
4. [아키텍처](#4-아키텍처)
5. [디렉터리 구조](#5-디렉터리-구조)
6. [문서 지도](#6-문서-지도)
7. [테스트 / 커버리지](#7-테스트--커버리지)
8. [빌드 To-Do (Roadmap)](#8-빌드-to-do-roadmap)
9. [코딩 표준](#9-코딩-표준)
10. [기여 워크플로 (PR 규약)](#10-기여-워크플로-pr-규약)
11. [출처 / 참고](#11-출처--참고)

---

## 1. 프로젝트 개요

### 1.1 무엇을 만드는가

4×4 행렬에서 **빈칸(0) 이 정확히 두 개** 일 때, 두 빈칸에 들어갈 두 수를 찾아 마방진을 완성하고 결과를 `int[6]` 으로 반환한다.

### 1.2 무엇을 훈련하는가

- **ECB(Entity-Control-Boundary) 의존성 방향** 을 정적 검증으로 강제 ([`tests/architecture/test_layer_dependencies.py`](tests/architecture/test_layer_dependencies.py))
- **Frozen Contract** — 입력 스키마·출력 스키마·에러 코드/메시지를 문자 단위로 동결
- **Red → Green → Refactor** 사이클 — 한 PR = 한 phase = 한 트랙
- **Dual-Track TDD** — UI 트랙과 Logic 트랙의 *어휘 분리* 와 *모듈 독립성*

### 1.3 비목표

- 임의 크기 마방진 / 빈칸 ≠ 2 / 비결정적 솔버 / 성능 벤치마크 / 머신러닝 (※ ML 트랙은 [ADR-0001](docs/adr/0001-mlops-triple-track.md) 로 *Proposed* 보류)

---

## 2. 빠른 시작

### 2.1 사전 요구사항

| 항목 | 버전 |
|---|---|
| Python | ≥ 3.11 |
| OS | Windows / macOS / Linux |
| Shell | PowerShell, bash, zsh 모두 가능 |

### 2.2 설치 (Windows / PowerShell)

```powershell
git clone https://github.com/<your-account>/MagicSquare.git
cd MagicSquare
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

### 2.3 설치 (macOS / Linux)

```bash
git clone https://github.com/<your-account>/MagicSquare.git
cd MagicSquare
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

### 2.4 첫 테스트

```bash
python -m pytest
```

### 2.5 데모 실행 (정상·실패·Adapter 교체 시나리오 7 종)

```bash
python demo.py
```

데모는 [Albrecht Dürer 4×4 마방진](https://en.wikipedia.org/wiki/Magic_square#Albrecht_D%C3%BCrer's_magic_square) 을 기반으로 빈칸 위치만 바꿔 가며 정상/역순/실패 케이스, 그리고 InMemory ↔ File Repository 어댑터 교체를 출력한다.

### 2.6 GUI 실행 (PyQt6 Screen 레이어)

```bash
python -m pip install -e ".[gui]"
python -m magicsquare        # 또는: python -m magicsquare.gui
```

PyQt6 기반 4×4 입력 그리드 + 「풀기」 버튼이 뜬다. 빈칸은 `0` 으로 둔다.
잘못된 입력은 `boundary` 의 Frozen 메시지를 그대로 다이얼로그로 표시한다.
Screen 레이어(`src/magicsquare/gui/`)는 `domain` / `application` 을 직접
import 하지 않으며, composition root 가 `MagicSquareApp.solve` 를
주입한다 (DT-01).

---

## 3. 입출력 계약 (Frozen Contract)

> **변경하려면 PR 제목에 `[BREAKING-CONTRACT]`** 를 붙이고 PRD §11.5.5 매핑표·`ERROR_MESSAGES` 동시 갱신.

### 3.1 입력

- `list[list[int]]` 형태의 **4×4** 행렬
- `0` = 빈칸, **정확히 2 개**
- 모든 셀 ∈ `{0, 1, 2, …, 16}`
- `0` 이 아닌 값은 **중복 금지**

### 3.2 출력 (성공)

- `list[int]`, **길이 6 고정**
- 형식: `[r1, c1, n1, r2, c2, n2]`
- 좌표는 **1-index** (1~4)
- `(r1, c1)` 은 행 우선 스캔에서 **첫 번째** 빈칸
- `n1, n2` 는 결정된 배치 그대로 (정렬 금지)

### 3.3 에러 코드 (`magicsquare.boundary.error_codes.ErrorCode`)

| Code | Message |
|---|---|
| `E-SHAPE-001` | `Input matrix must be a 4x4 array.` |
| `E-SHAPE-002` | `Each row of the input matrix must have exactly 4 columns.` |
| `E-VALUE-001` | `Cell values must be greater than or equal to 0.` |
| `E-VALUE-002` | `Cell values must be less than or equal to 16.` |
| `E-BLANK-001` | `Input matrix must contain exactly 2 blank cells (value 0).` |
| `E-BLANK-002` | (동일 메시지, 다른 케이스) |
| `E-DUP-001` | `Non-zero values must not be duplicated.` |
| `E-UNSOLVABLE-001` | `No valid magic square placement exists for the given input.` |
| `E-INTERNAL-001` | `Internal integrity violation: domain returned an invalid placement.` |

---

## 4. 아키텍처

### 4.1 ECB 레이어 (Entity / Control / Boundary)

| 레이어 | 패키지 | 책임 | 의존 가능 |
|---|---|---|---|
| **Entity** | `src/magicsquare/domain/` | 4×4 격자, 불변식 I1~I6, 도메인 서비스 | (없음) |
| **Control** | `src/magicsquare/application/` | `SolveMagicSquareUseCase` — 검증·해결 흐름 *조율* | `domain/` |
| **Boundary** | `src/magicsquare/boundary/`, `src/magicsquare/data/` | 입출력 어댑터, ErrorCode, Repository Port/Adapter | `application/`, `domain/` (DTO 변환만) |

### 4.2 의존성 방향 (정적 검증으로 강제)

```
boundary ──▶ application ──▶ domain
 data    ──▶ application (Port 구현체)
```

`tests/architecture/test_layer_dependencies.py` 가 위 방향을 위반하는 import 를 **CI 에서 차단** 한다.

### 4.3 Dual-Track TDD (PRD §11.5)

| 트랙 | 어휘 (Decision 필터 통과 동사만) | 디렉터리 |
|---|---|---|
| **UI Track** | `보인다 / 가능하다 / 활성화 / 포함한다` | `tests/ui/` *(M5 부터 신설)* |
| **Logic Track** | `허용 / 유지 / 반환 / 차단 / 계산 / 저장` | `tests/domain/`, `tests/application/`, `tests/boundary/`, `tests/data/` |

> **DT-04 Decision 필터** — 위 동사로 *끝나지 않는* To-Do 는 테스트로 변환하지 않는다. (PRD §11.5.4)

---

## 5. 디렉터리 구조

```
MagicSquare/
├── src/magicsquare/
│   ├── domain/                # Entity 레이어 — 순수 규칙
│   │   ├── grid.py            # Grid VO + 구조 검증 (I1~I4)
│   │   ├── blank_finder.py    # 빈칸 두 좌표 탐지
│   │   ├── missing_number_calculator.py
│   │   ├── magic_square_specification.py  # I5, I6 판정
│   │   ├── placement_resolver.py           # 출력 순서 정책
│   │   ├── cell.py · position.py · blanks.py · missing_pair.py · placement.py
│   │   ├── constants.py       # MAGIC_CONSTANT, GRID_SIZE
│   │   └── exceptions.py      # UnsolvableException
│   ├── application/           # Control 레이어 — 유스케이스
│   │   └── solve_magic_square_use_case.py
│   ├── boundary/              # Boundary 레이어 — IO 어댑터
│   │   ├── input_boundary.py
│   │   ├── output_boundary.py
│   │   ├── error_codes.py     # Frozen ErrorCode + ERROR_MESSAGES
│   │   └── exceptions.py
│   ├── data/                  # Boundary 레이어 — Repository
│   │   ├── matrix_repository.py            # Port
│   │   ├── in_memory_matrix_repository.py  # Adapter A
│   │   ├── file_matrix_repository.py       # Adapter B
│   │   └── exceptions.py
│   └── composition.py         # Composition Root (의존성 와이어링)
├── tests/
│   ├── domain/                # 단위 — Entity
│   ├── application/           # 단위 — Control
│   ├── boundary/              # 단위 — Boundary
│   ├── data/                  # 단위 + Cross-adapter contract
│   ├── integration/           # End-to-End + Composition Root
│   └── architecture/          # 의존성 방향 + 커버리지 임계 정적 검증
├── docs/
│   ├── PRD.md                 # 정본 (Source of Truth)
│   ├── TODO.md                # 본 README §8 의 상세 보드
│   └── adr/0001-mlops-triple-track.md
├── Report/1~8.*.md            # 작업 단계별 기록
├── .cursorrules               # Cursor AI 전용 정책 (YAML)
├── .cursor/rules/*.mdc        # 주제별 분할 규칙 5 종
├── pyproject.toml             # 패키지·pytest·coverage 설정
├── demo.py                    # End-to-End 데모
└── README.md                  # 이 파일
```

---

## 6. 문서 지도

| 문서 | 역할 | 언제 본다 |
|---|---|---|
| [`docs/PRD.md`](docs/PRD.md) | **정본** — 학습목표 / 계약 / DoD / 로드맵 / Dual-Track 규율 | 신규 기능·계약 변경 전 |
| [`docs/TODO.md`](docs/TODO.md) | 본 README §8 의 **상세 Task 보드** (RED/GREEN/REFACTOR · ECB · Test 매핑) | PR 작성 전 / 진척 점검 |
| [`docs/adr/0001-mlops-triple-track.md`](docs/adr/0001-mlops-triple-track.md) | MLOps 트랙 도입 여부 결정 (현재 *Proposed* 보류) | ML 동사 To-Do 가 떠올랐을 때 |
| [`Report/1.ProblemDefinition_Report.md`](Report/1.ProblemDefinition_Report.md) | 문제 정의 | 도메인 의도 재확인 시 |
| [`Report/2.CleanArchitecture_DualTrack_TDD_Design_Report.md`](Report/2.CleanArchitecture_DualTrack_TDD_Design_Report.md) | 계약·에러 코드·테스트 설계 | 새 테스트 케이스 도입 시 |
| [`Report/3.DevelopmentEnvironment_CursorRules_ECB_UserEntity_Report.md`](Report/3.DevelopmentEnvironment_CursorRules_ECB_UserEntity_Report.md) | 개발 환경·Cursor 규칙·ECB | 환경/규칙 디버깅 시 |
| [`Report/4.UserJourney_Epic_to_TechnicalScenario_Report.md`](Report/4.UserJourney_Epic_to_TechnicalScenario_Report.md) | Epic → Story → Gherkin | 새 Story 추가 시 원재료 |
| [`Report/5~8.*`](Report/) | PRD 작성·README·GitHub·Git 브랜치 작업 기록 | 운영 회고용 |

---

## 7. 테스트 / 커버리지

### 7.1 테스트 카테고리

| 카테고리 | 디렉터리 | 목적 | 트랙 |
|---|---|---|---|
| Domain | `tests/domain/` | 불변식 I1~I6 · 결정성 | Logic |
| Application | `tests/application/` | Use Case 위임 | Logic |
| Boundary | `tests/boundary/` | 입출력 계약 · 에러 메시지 동결 | Logic |
| Data | `tests/data/` | Repository Cross-adapter Contract | Logic |
| Integration | `tests/integration/` | E2E + Composition Root | Logic |
| Architecture | `tests/architecture/` | 의존성 방향 (DEP-1~4) · 커버리지 임계 (COV-1) · §11.5.5 매핑표 정합 (AR-DT-03) · Decision 필터 (DT-04) | (메타 게이트) |
| **UI** *(M5 신설 예정)* | `tests/ui/` | UX Contract | UI |

### 7.2 실행 명령

```bash
python -m pytest                                          # 전체
python -m pytest tests/domain                             # 도메인만
python -m pytest -m integration                           # 마커별
python -m pytest --cov=magicsquare --cov-branch --cov-report=term-missing
python -m pytest tests/architecture                       # 의존성·커버리지 게이트만
```

### 7.3 커버리지 목표 (정적 검증)

| 레이어 | 라인 | 분기 |
|---|---|---|
| Domain | ≥ 95% | ≥ 90% |
| Boundary | ≥ 85% | ≥ 80% |
| Data | ≥ 80% | ≥ 75% |

기준 미달 시 [`tests/architecture/test_coverage_thresholds.py`](tests/architecture/test_coverage_thresholds.py) 가 CI 를 **fail** 시킨다.

---

## 8. 빌드 To-Do (Roadmap)

> 본 섹션은 **체크박스 & 단계별 번호 체계 + Requirements 추적 매트릭스** 형식이다.
> 추적성 원칙: `Task → Req → Scenario → Test → Code` 의 5 단 연결고리가 끊어지지 않아야 머지된다.
> 부모 `TASK-NNN` 은 *결정 단위*, 자식 `TASK-NNN-K` 는 *Red→Green→Refactor 사이클의 한 단계*. PR 1 개 = 자식 Task 1 개.

### 8.1 상태 범례 (Legend)

| 표기 | 의미 |
|---|---|
| ✅ **PASS** | 부모 Task 의 R/G/R 자식이 모두 통과 + 머지됨 |
| 🟢 **GREEN** | 테스트 통과 / REFACTOR 대기 |
| 🔴 **RED** | 실패 테스트 등록됨 / GREEN 대기 |
| 📦 **TODO** | RED 도 아직 등록되지 않음 |
| 🔒 **BLOCKED** | 전제(ADR / 외부 결정 / 의존 Task) 미완 |

### 8.2 Requirements 정의 (Source of Truth)

| Req ID | 출처 | 의미 |
|---|---|---|
| **REQ-I1** | PRD §11.2 I1 | 격자 크기는 정확히 4×4 |
| **REQ-I2** | PRD §11.2 I2 | 셀 ∈ {0} ∪ [1, 16] |
| **REQ-I3** | PRD §11.2 I3 | 빈칸(0) 정확히 2 개 |
| **REQ-I4** | PRD §11.2 I4 | 1~16 의 비-0 값 중복 없음 |
| **REQ-I5** | PRD §11.2 I5 | 모든 행·열·두 대각 합 = `MAGIC_CONSTANT` |
| **REQ-I6** | PRD §11.2 I6 | `MAGIC_CONSTANT == 34` |
| **REQ-O1** | Output Schema | 빈칸 좌표는 행 우선 스캔 순서 (1-index) |
| **REQ-O2** | Output Schema | 누락 두 수는 오름차순 쌍 |
| **REQ-O3** | Output Schema | 결과는 `int[6] = [r1,c1,n1,r2,c2,n2]` 1-index |
| **REQ-O4** | Output Schema | (작→첫, 큰→둘) 우선 시도 → 실패 시 역순 배치 |
| **REQ-O5** | Output Schema | 두 배치 모두 실패 시 `E-UNSOLVABLE-001` |
| **REQ-C1** | Composition | 통합 R1 경로: Boundary → Application → Domain |
| **REQ-D1** | Data Layer | InMemory ↔ File 어댑터 교체 시 결과 동일 |
| **REQ-A1** | Architecture | ECB 의존성 방향 (DEP-1 ~ DEP-4) |
| **REQ-A2** | Architecture | 레이어별 커버리지 임계 (COV-1) |
| **REQ-A3** | Architecture (AR-DT-02) | PR 템플릿이 트랙·Phase 강제 |
| **REQ-A4** | Architecture (AR-DT-03) | §11.5.5 매핑표 미등재 시나리오 차단 |
| **REQ-A5** | Architecture (DT-04) | Decision 필터 — To-Do 동사 끝맺음 강제 |
| **REQ-U1** | UX (M5, AR-DT-01) | 4×4 입력 그리드 가시성 |
| **REQ-U2** | UX (M5) | 빈칸 입력 활성화 |
| **REQ-U3** | UX (M5) | 결과 영역 6 셀 포함 |
| **REQ-U4** | UX (M5) | 에러 배너 가시성 + 메시지 동결 |
| **REQ-M1** | MLOps (Proposed) | 🔒 ADR-0001 §5.2 AC-1~4 미충족 |

### 8.3 체크박스 & 단계별 번호 체계

#### Epic-001 — 4×4 Magic Square 결정적 솔버

---

##### US-001 · 입력 구조 검증 → 차단

- [x] **TASK-001** · 5 종 구조 위반 입력이 표준 `ErrorCode` 로 **차단된다** · ✅ PASS
  - [x] **TASK-001-1** · RED — 5 종 케이스 실패 테스트 등재
  - [x] **TASK-001-2** · GREEN — `Grid.__post_init__` + `InputBoundary.parse` 최소 구현
  - [x] **TASK-001-3** · REFACTOR — `ErrorCode` / `ERROR_MESSAGES` 단일 모듈로 분리
  - > **[Checkpoint]** 정책 A 채택 — Boundary 는 null/타입만, 구조·범위·중복은 도메인 단일 진실원천

##### US-002 · 빈칸 좌표 → 반환

- [x] **TASK-002** · `BlankFinder` 가 두 빈칸을 행 우선 스캔으로 **반환한다** · ✅ PASS
  - [x] **TASK-002-1** · RED — 두 빈칸을 행 우선 순서로 반환하는 실패 테스트
  - [x] **TASK-002-2** · GREEN — `BlankFinder.find_blanks` 최소 구현

##### US-003 · 누락 숫자 → 반환

- [x] **TASK-003** · `MissingNumberCalculator` 가 누락 두 수를 오름차순으로 **반환한다** · ✅ PASS
  - [x] **TASK-003-1** · RED
  - [x] **TASK-003-2** · GREEN
  - > **[Checkpoint]** 누락 두 수의 합이 항상 `2 × MAGIC_CONSTANT − Σ(채워진 셀)` 임을 명시

##### US-004 · 마방진 판정 → 계산

- [x] **TASK-004** · `MagicSquareSpecification` 이 행·열·대각 합 = 34 인지 **계산한다** · ✅ PASS
  - [x] **TASK-004-1** · RED — 완성 격자 / 미완성 격자 두 케이스
  - [x] **TASK-004-2** · GREEN — 10 선분 합 비교 최소 구현
  - * **선택**: `LineSum` 함수로 행/열/대각을 통일 (REFACTOR 단계에서)

##### US-005 · 두 배치 시도 (출력 순서 정책) → 반환

- [x] **TASK-005** · `PlacementResolver` 가 (작→첫, 큰→둘) → 실패 시 역순으로 **반환한다** · ✅ PASS
  - [x] **TASK-005-1** · RED — try1 (작→첫) 성공 케이스
  - [x] **TASK-005-2** · RED — try2 (역순) 성공 케이스
  - [x] **TASK-005-3** · RED — 두 배치 모두 실패 → `UnsolvableException`
  - [x] **TASK-005-4** · GREEN — `resolve` 최소 구현

##### US-006 · 통합 R1 경로 → 반환

- [x] **TASK-006** · `MagicSquareApp.solve` 가 유효 입력에서 `int[6]` 을 **반환한다** · ✅ PASS
  - [x] **TASK-006-1** · RED — End-to-End 정상 케이스
  - [x] **TASK-006-2** · GREEN — Composition Root 와이어링
  - > **[Checkpoint]** Repository 어댑터(InMemory ↔ File) 교체 시 Domain·Boundary 코드 변경 0 줄

##### US-007 · 도메인 해 없음 → 반환

- [x] **TASK-007** · `UnsolvableException` 이 `E-UNSOLVABLE-001` + 표준 메시지로 **반환된다** · ✅ PASS
  - [x] **TASK-007-1** · RED
  - [x] **TASK-007-2** · GREEN — `composition.py` 의 예외 매핑

##### US-008 · Repository 어댑터 → 저장·반환

- [x] **TASK-008** · 두 Repository 어댑터가 동일 Port 계약으로 **반환한다** · ✅ PASS
  - [x] **TASK-008-1** · RED — `InMemoryMatrixRepository` save→load 동일성
  - [x] **TASK-008-2** · RED — `FileMatrixRepository` save→load 동일성
  - [x] **TASK-008-3** · RED — Cross-adapter contract test (parametric)
  - [x] **TASK-008-4** · GREEN — 두 어댑터 최소 구현
  - * **선택**: **InMemory 기본 + JSON 파일 어댑터** (Report 2 §3.3 추천 옵션 채택)

##### US-009 · ECB 의존성 방향 → 차단

- [x] **TASK-009** · `boundary → application → domain` 외 import 가 정적으로 **차단된다** · ✅ PASS
  - [x] **TASK-009-1** · RED — DEP-1 ~ DEP-4 4 종 위반 검출
  - [x] **TASK-009-2** · GREEN — `domain` 의존성 0 외부 라이브러리 유지
  - > **[Checkpoint]** Domain ≥ 95% / Application ≥ 90% / Boundary ≥ 85% / Data ≥ 80% 임계 통과

##### US-010 · PR 템플릿 → 포함한다

- [x] **TASK-010** · PR 템플릿이 트랙(UI/Logic) + Phase(R/G/R) 체크박스를 **포함한다** · ✅ PASS
  - [x] **TASK-010-1** · GREEN — [`.github/pull_request_template.md`](.github/pull_request_template.md)
  - > **[Checkpoint]** 추적성 표(연결 Task / Story / PRD § / 매핑표 행) 가 PR 본문에서 강제됨

##### US-011 · §11.5.5 매핑표 정합 → 차단

- [x] **TASK-011** · 매핑표 미등재 시나리오 / 비-Frozen ErrorCode 가 **차단된다** · ✅ PASS
  - [x] **TASK-011-1** · RED — 헤더 prefix / 5 컬럼 / Level / ErrorCode 정합 5 개 케이스
  - [x] **TASK-011-2** · GREEN — `tests/architecture/test_scenario_mapping_registry.py` (5/5)

##### US-012 · Decision 필터 → 차단

- [x] **TASK-012** · 허용 동사로 끝나지 않는 To-Do 가 **차단된다** · ✅ PASS
  - [x] **TASK-012-1** · RED — TODO.md 에서 12 건 위반 검출
  - [x] **TASK-012-2** · GREEN — TODO.md 11 건 정정 + `[no-decision-filter]` 옵트아웃 마커 도입
  - > **[Checkpoint]** 옵트아웃은 *테스트 산출물이 없는 메타 작업* (`TASK-001`, `TASK-621` 등) 에만 사용

---

##### US-013 · UI 입력 그리드 → 보인다 (M5)

- [ ] **TASK-013** · 4×4 입력 그리드(16 셀) 가 화면에 **보인다** · 📦 TODO
  - [ ] **TASK-013-1** · RED — `tests/ui/test_grid_view.py::test_grid_view_with_16_cells_is_visible`
  - [ ] **TASK-013-2** · GREEN · 🔒 BLOCKED (선행: ADR-0002 — UI 프레임워크 1 택)
  - * **선택**: FastAPI(Jinja) / Flask / Streamlit 중 ADR-0002 에서 결정
  - > **[Checkpoint]** DT-01 — `tests/ui/` 가 `magicsquare.domain` / `magicsquare.application` import 0 건

##### US-014 · UI 빈칸 입력 → 활성화된다 (M5)

- [ ] **TASK-014** · 빈칸 두 곳에서 숫자 입력이 **활성화된다** · 📦 TODO
  - [ ] **TASK-014-1** · RED — `tests/ui/test_grid_view.py::test_blank_inputs_are_enabled`
  - [ ] **TASK-014-2** · GREEN · 🔒 BLOCKED (ADR-0002)

##### US-015 · UI 결과 영역 → 포함한다 (M5)

- [ ] **TASK-015** · 결과 영역이 `(r1,c1,n1,r2,c2,n2)` 6 셀을 **포함한다** · 📦 TODO
  - [ ] **TASK-015-1** · RED — `tests/ui/test_result_view.py::test_result_panel_contains_six_cells`
  - [ ] **TASK-015-2** · GREEN · 🔒 BLOCKED (ADR-0002)

##### US-016 · UI 에러 배너 → 보인다 (M5)

- [ ] **TASK-016** · 잘못된 입력 시 에러 배너가 **보인다** · 📦 TODO
  - [ ] **TASK-016-1** · RED — 5 종 ErrorCode 별 배너 가시성 테스트
  - [ ] **TASK-016-2** · GREEN · 🔒 BLOCKED (ADR-0002)
  - > **[Checkpoint]** 메시지 문자열은 `ERROR_MESSAGES` 와 *문자 단위로 동일* (Frozen Contract)

---

##### US-017 · MLOps 트랙 → 보류

- [ ] **TASK-017** · 🔒 BLOCKED — [ADR-0001](docs/adr/0001-mlops-triple-track.md) §5.2 AC-1 ~ AC-4 미충족 `[no-decision-filter]`
  - [ ] AC-1 · M5 (US-013 ~ US-016) Definition of Done 통과
  - [ ] AC-2 · ML use case 후보 1 종이 PRD §2.1 Goals 에 정식 등재
  - [ ] AC-3 · ML 동사 집합 + `src/magicsquare/ml/` 디렉터리 PRD 개정안 합의
  - [ ] AC-4 · `tests/architecture/` 가 트랙 독립성 정적 검증 강제 가능 확인

### 8.4 Requirements 추적 매트릭스 (Traceability Matrix)

> **추적성**: `Task → Req → Scenario → Test → Status` — 이 5 단 연결고리가 *Concept-to-Code Traceability* 의 실천이다.

| Task ID | Req ID | Scenario | 테스트 | 상태 |
|---|---|---|---|---|
| **TASK-001** | REQ-I1, REQ-I2, REQ-I3, REQ-I4 | L3 입력 5 종 위반 | [`tests/boundary/test_input_boundary.py`](tests/boundary/test_input_boundary.py) | ✅ PASS |
| **TASK-002** | REQ-O1 | L1 빈칸 좌표 행 우선 | [`tests/domain/test_blank_finder.py`](tests/domain/test_blank_finder.py) | ✅ PASS |
| **TASK-003** | REQ-O2 | L1 누락 두 수 오름차순 | [`tests/domain/test_missing_number_calculator.py`](tests/domain/test_missing_number_calculator.py) | ✅ PASS |
| **TASK-004** | REQ-I5, REQ-I6 | L1+L2 마방진 판정 | [`tests/domain/test_magic_square_specification.py`](tests/domain/test_magic_square_specification.py) | ✅ PASS |
| **TASK-005** | REQ-O4, REQ-O5 | L1+L2+L3 출력 순서 정책 | [`tests/domain/test_placement_resolver.py`](tests/domain/test_placement_resolver.py) | ✅ PASS |
| **TASK-006** | REQ-C1, REQ-O3 | L1 통합 R1 happy path | [`tests/integration/test_end_to_end.py`](tests/integration/test_end_to_end.py) | ✅ PASS |
| **TASK-007** | REQ-O5 | L3 도메인 해 없음 | [`tests/boundary/test_use_case_delegation.py`](tests/boundary/test_use_case_delegation.py) | ✅ PASS |
| **TASK-008** | REQ-D1 | L1+L3 어댑터 교체 / IO 실패 | [`tests/data/matrix_repository_contract.py`](tests/data/matrix_repository_contract.py) | ✅ PASS |
| **TASK-009** | REQ-A1, REQ-A2 | L0 메타 — 의존 방향 + 커버리지 | [`tests/architecture/test_layer_dependencies.py`](tests/architecture/test_layer_dependencies.py), [`test_coverage_thresholds.py`](tests/architecture/test_coverage_thresholds.py) | ✅ PASS |
| **TASK-010** | REQ-A3 | L0 메타 — PR 게이트 | [`.github/pull_request_template.md`](.github/pull_request_template.md) | ✅ PASS |
| **TASK-011** | REQ-A4 | L0 메타 — §11.5.5 정합 | [`tests/architecture/test_scenario_mapping_registry.py`](tests/architecture/test_scenario_mapping_registry.py) | ✅ PASS |
| **TASK-012** | REQ-A5 | L0 메타 — Decision 필터 | [`tests/architecture/test_decision_filter.py`](tests/architecture/test_decision_filter.py) | ✅ PASS |
| **TASK-013** | REQ-U1 | L0 UI 그리드 가시성 | `tests/ui/test_grid_view.py` *(예정)* | 📦 TODO |
| **TASK-014** | REQ-U2 | L1 UI 빈칸 활성화 | `tests/ui/test_grid_view.py::test_blank_inputs_are_enabled` *(예정)* | 📦 TODO |
| **TASK-015** | REQ-U3 | L1 UI 결과 영역 | `tests/ui/test_result_view.py` *(예정)* | 📦 TODO |
| **TASK-016** | REQ-U4 | L3 UI 에러 배너 | `tests/ui/test_error_banner.py` *(예정)* | 📦 TODO |
| **TASK-017** | REQ-M1 | — | — | 🔒 BLOCKED (ADR-0001) |

### 8.5 진척 통계

| 영역 | 완료 / 전체 | 비고 |
|---|---|---|
| **Logic Track** (US-001 ~ US-008) | 8 / 8 ✅ | Domain · Application · Boundary · Data · Integration |
| **Architecture / Meta** (US-009 ~ US-012) | 4 / 4 ✅ | 4 종 정적 게이트 가동 중 |
| **UI Track** (US-013 ~ US-016) | 0 / 4 📦 | M5 — ADR-0002 결정 후 시작 |
| **MLOps Track** (US-017) | 🔒 | ADR-0001 §5.2 AC-1 ~ AC-4 미충족 |
| **합계** | **12 / 17** Tasks ✅ | + 1 BLOCKED, 4 TODO |

### 8.6 다음 PR 후보 (우선순위 순)

1. **ADR-0002** — Web UI 프레임워크 1 택 (TASK-013 ~ 016 의 GREEN 단계 unblock)
2. **TASK-013-1** — `tests/ui/` 신설 + 그리드 가시성 RED (UI Track 의 첫 Decision)
3. **CI 워크플로** — `.github/workflows/ci.yml` 로 §8.4 매트릭스의 모든 ✅ 가 push/PR 마다 검증되도록 자동화 (현재는 로컬 게이트만)

> 본 To-Do 보드의 모든 항목은 [`docs/TODO.md`](docs/TODO.md) 의 자식 Task 단위 상세 보드와 1:1 정합되며, [`tests/architecture/test_decision_filter.py`](tests/architecture/test_decision_filter.py) 가 어휘 규율(DT-04) 위반을 자동으로 차단한다.

---

## 9. 코딩 표준

### 9.1 Python 스타일 (`.cursorrules.code_style`)

| 항목 | 정책 |
|---|---|
| Python 버전 | ≥ 3.11 |
| 스타일 | PEP 8 엄격 + Black 88 |
| 타입 힌트 | 모든 파라미터·반환값 필수 (mypy --strict 통과) |
| Docstring | Google 스타일, public 전수 |
| Import 순서 | isort (Black 호환) |
| 명명 | module=`snake_case`, class=`PascalCase`, const=`UPPER_SNAKE_CASE`, private=`_prefix` |

### 9.2 TDD 사이클 규약 (`.cursorrules.tdd_rules`)

| Phase | 허용 | 금지 |
|---|---|---|
| **RED** | 실패 테스트 1 개만 작성, 실패 메시지 검증 | 테스트 없이 구현 / 여러 동작 묶음 / 실패 미확인 |
| **GREEN** | *최소* 코드로 통과 (하드코딩·단순 반환 우선) | 리팩토링 / 무관 코드 추가 / 디자인 패턴 도입 |
| **REFACTOR** | 외부 동작 유지한 채 구조만 개선, **한 번에 한 가지** | 새 기능 / 새 테스트 / Red 상태에서 변경 |

### 9.3 금지 패턴 (`.cursorrules.forbidden`)

`print()` · 매직 넘버/문자열 · `bare except:` · `eval/exec` · 비밀키 하드코딩 · 타입 힌트 누락 · ECB 역방향 import · Red 단계 없는 프로덕션 코드 · Green 단계 리팩토링 → 모두 PR 리뷰에서 차단.

---

## 10. 기여 워크플로 (PR 규약)

### 10.1 PR 1 개 = (1 phase) × (1 트랙) × (1 Task)

| PR 제목 prefix | 의미 | 예시 |
|---|---|---|
| `[RED]` | 실패 테스트 추가 | `[RED] TASK-601 4×4 입력 그리드가 보인다` |
| `[GREEN]` | 직전 RED 통과 위한 *최소* 구현 | `[GREEN] TASK-601 minimal grid renderer` |
| `[REFACTOR]` | 외부 동작 유지 구조 개선 | `[REFACTOR] extract LineSum function` |
| `[BREAKING-CONTRACT]` | Frozen Contract 변경 (PRD·매핑표 동시 수정) | 거의 사용 금지 |

### 10.2 PR 체크리스트 (자동 게이트)

- [ ] 한 phase + 한 트랙만 포함
- [ ] `python -m pytest` 통과
- [ ] `tests/architecture/` 게이트 통과 (의존성 + 커버리지)
- [ ] PRD §11.5.5 매핑표에 등재된 시나리오만 다룸
- [ ] 어휘 규율: 새 테스트명이 Decision 필터 통과 동사로 끝남
- [ ] 매직 넘버/문자열 0 건
- [ ] (UI Track 인 경우) `domain/` · `application/` 모듈 import 0 건 (DT-01)

### 10.3 커밋 메시지 컨벤션

```
<type>(<scope>): <subject>

<body — 왜>

Refs: TASK-### / Story: US-### / PRD §<section>
```

`type ∈ {test, feat, fix, refactor, docs, chore}`. 하나의 커밋은 하나의 type 만.

---

## 11. 출처 / 참고

- 강의 슬라이드 6.1 *Dual-Track UI + Logic TDD — 핵심 원리*
- 강의 슬라이드 6.2 *UX Contract · Logic Rule · 3단 매핑 표 작성*
- Robert C. Martin, *Clean Architecture* (2017)
- Kent Beck, *Test-Driven Development: By Example* (2002)
- Albrecht Dürer, *Melencolia I* (1514) — 데모 입력의 원전 4×4 마방진

> **학습용 프로젝트** — 실제 프로덕션 마방진 솔버가 필요하다면 본 저장소가 아닌 충분한 알고리즘 라이브러리를 사용하기를 권장합니다.
