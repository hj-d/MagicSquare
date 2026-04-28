# MagicSquare 4×4 — 구현 To-Do Board

> **방법론**: Concept-to-Code Traceability · Dual-Track UI + Logic TDD · `To-Do → Scenario → Test → Code` · ECB(Entity / Control / Boundary) · RED → GREEN → REFACTOR
> **언어**: 한국어 (정본 동기화)
> **본 보드는 [`README.md` §8](../README.md#8-빌드-to-do-roadmap) 의 *상세본*** 이다. 마일스톤 단위 요약은 README 가 정본.

---

## 0. 메타 / 정본 매핑

| 출처 | 파일 | 사용 부분 |
|---|---|---|
| 정본 (Source of Truth) | `docs/PRD.md` | §1.3, §2, §11.5(어휘·Decision 필터·3단 매핑), §13(DoD), §15(Roadmap) |
| 스토리 분해 | `Report/4.UserJourney_Epic_to_TechnicalScenario_Report.md` | §3 Journey, §4 Stories, §5 Gherkin |
| 계약·오류 코드 | `Report/2.CleanArchitecture_DualTrack_TDD_Design_Report.md` | §1.4 Domain API, §2.2 UI Schema, §2.4 Message, §4 Trace Matrix |
| TDD·ECB·Cursor 규칙 | `Report/3.DevelopmentEnvironment_CursorRules_ECB_UserEntity_Report.md`, `.cursorrules`, `.cursor/rules/*.mdc` | TDD 3단계, AAA, naming, dependency_direction |
| 보류 (제외) | `docs/adr/0001-mlops-triple-track.md` | ML 동사 To-Do 는 본 보드에 **포함하지 않음** (ADR Proposed) |

### ECB ↔ 실제 패키지 별칭

| ECB 스테레오타입 | 실제 패키지 | 책임(요약) |
|---|---|---|
| Entity | `src/magicsquare/domain/` | 4×4 격자, 불변식 I1~I6, Specification, BlankFinder, MissingNumberCalculator, PlacementResolver |
| Control | `src/magicsquare/application/` | `SolveMagicSquareUseCase` — 검증·해결 흐름 *조율* |
| Boundary | `src/magicsquare/boundary/`, `src/magicsquare/data/` | Input/Output 어댑터, ErrorCode, Repository |

### Frozen Error Codes (`magicsquare.boundary.error_codes.ErrorCode`)

`E-SHAPE-001` · `E-SHAPE-002` · `E-VALUE-001` · `E-VALUE-002` · `E-BLANK-001` · `E-BLANK-002` · `E-DUP-001` · `E-UNSOLVABLE-001` · `E-INTERNAL-001`

### Scenario Level 정의

- **L0** 기능 개요 — *무엇을 한다*
- **L1** 정상 흐름 — Happy path
- **L2** 경계 상황 — 단일/이중 분기 경계
- **L3** 실패 상황 — 계약 위반 / 해 없음

### 어휘 규율 (PRD §11.5.3 — Decision 필터 통과 동사만 사용)

- **Logic Rule**: `허용 / 유지 / 반환 / 차단 / 계산 / 저장`
- **UX Contract**: `보인다 / 가능하다 / 활성화 / 포함한다`
- 위 동사로 끝나지 않는 항목은 **체크리스트 보조 항목**으로만 두고 *Task 로 변환하지 않음* (DT-04).

### 표기 규약

- ✅ : Task 자체 + 연결 테스트가 GREEN 상태로 머지됨
- ☐ : 미진행 (RED 가 아직 등재되지 않음)
- 🔁 REFACTOR : Phase 끝 정리 단계에서 발생할 수 있는 후속 개선 (Task 폴링 대상)

---

## 1. Epic

### Epic-001 — Invariant 기반 결정적 4×4 마방진 솔버

> 부분적으로 비어 있는 4×4 Magic Square(빈칸 정확히 2)를 **Frozen Contract** 와 **ECB 의존 방향** 을 위반하지 않고 결정적으로 완성한다. 알고리즘이 아닌 **레이어 분리·계약 기반 테스트·Red-Green-Refactor 사이클** 의 체화를 목적으로 한다.

**Epic 성공 기준** (PRD §13 DoD 발췌)
- [x] Domain 커버리지 **≥ 95%**, Boundary **≥ 85%**, Data **≥ 80%** (`tests/architecture/test_coverage_thresholds.py` 통과)
- [x] 모든 도메인 불변식 I1~I6 이 RED 테스트로 선행 등재됨 (Phase 1 완료)
- [x] `tests/architecture/test_layer_dependencies.py` 가 의존성 방향(`boundary → application → domain`) 위반을 정적으로 차단함
- [ ] 모든 Task 가 *Scenario → Test → Code* 로 추적 가능함 (M5 Web UI 도입 시 §11.5.5 매핑표 등재 강제 필요)

---

## 2. User Stories

| ID | As a | I want | So that | 출처 | 상태 |
|---|---|---|---|---|---|
| US-001 | 학습자 | 입력이 정확히 4×4·빈칸 2·범위 1~16·중복 없음을 **차단**(거부)되길 | 잘못된 데이터가 Domain 으로 새지 않도록 | Report 4 §4 Story 1 | ✅ |
| US-002 | 학습자 | 두 빈칸 좌표를 행 우선 스캔 순서로 **반환**받길 | 두 배치 시도가 가능하도록 | Report 4 §4 Story 2 | ✅ |
| US-003 | 학습자 | 1~16 중 누락된 두 수를 오름차순으로 **반환**받길 | 두 배치 후보가 확정되도록 | Report 4 §4 Story 3 | ✅ |
| US-004 | 학습자 | 행·열·두 대각의 합이 34 와 동일한지 **계산·반환**되길 | 마방진 판정이 가능하도록 | Report 4 §4 Story 4 | ✅ |
| US-005 | 학습자 | (작→첫, 큰→둘) 우선 시도가 실패하면 역순 배치를 **계산**·**반환**하길 | 결정적 두 배치 정책이 유지되도록 | Report 4 §4 Story 5 | ✅ |
| US-006 | 학습자 | Boundary→Control→Entity 의 한 사이클로 `int[6]` 결과를 **반환**받길 | 통합 경로 R1 이 유지되도록 | Report 2 §4.1 R1 | ✅ |
| US-007 | 학습자 | 도메인 해 없음 시 `E-UNSOLVABLE-001` 코드와 표준 메시지가 **반환**되길 | 실패 계약이 동결되도록 | Report 2 §2.4 | ✅ |
| US-008 | 학습자 | 입력·결과 세션을 InMemory/File 어댑터로 **저장·반환**하길 | Repository 어댑터 교체가 가능하도록 | Report 2 §3 | ✅ |
| US-009 | 학습자 | 4×4 입력 그리드와 결과 영역이 **보이고**, 빈칸 입력이 **활성화** 되길 | UI Track 의 UX Contract 가 시작되도록 | PRD §15 M5 | ☐ |

---

## 3. Phase 별 Task 보드

> **PR 1 개 = Phase 1 단계 (RED 또는 GREEN 또는 REFACTOR) + 1 트랙** 만 담는다 (PRD §11.5.7 AR-DT-02).
> 체크포인트는 PR 머지 직전 게이트.

### Phase 0 — Bootstrap & 계약 동결 ✅

- [x] **TASK-001** · *DOC* · **Frozen Contract 정합성 검토 체크리스트 작성** `[no-decision-filter]`
  - PRD.md v0.2.0 등재 + Report 1~8 정합 검수
  - Code 대상: `docs/PRD.md`
- [x] **TASK-002** · *RED* → *GREEN* · **의존성 방향 위반 import 가 정적으로 차단된다**
  - Connected Test: `tests/architecture/test_layer_dependencies.py`
  - Code 대상: `src/magicsquare/{domain,application,boundary,data}/`

---

### Phase 1 — Entity (`domain/`) — Logic Track ✅

#### 1.1 보드(격자) 생성

- [x] **TASK-101** · *RED* → *GREEN* · **`Grid` 가 4×4 정수 격자를 유지한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/domain/test_grid.py`
  - Code 대상: `src/magicsquare/domain/grid.py::Grid`
  - ECB: **Entity**

- [x] **TASK-103** · *REFACTOR* · **좌표 일관성 — `Position` VO 로 1-index 변환 책임이 유지된다**
  - Scenario Level: **L0**
  - Connected Test: `tests/domain/test_value_objects_edge_cases.py`
  - Code 대상: `src/magicsquare/domain/position.py::Position`, `cell.py::Cell`
  - ECB: **Entity**

#### 1.2 보드 유효성 검사 (구조 불변식 I1~I4)

- [x] **TASK-111** · *RED* → *GREEN* · **3×4 등 크기 불일치 입력을 `E-SHAPE-001/002` 로 차단한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_input_boundary.py::test_*shape*`
  - Code 대상: `src/magicsquare/boundary/input_boundary.py`, `domain/grid.py::Grid.__post_init__`
  - ECB: **Boundary** + **Entity** (정책 A — 도메인 단일 진실원천)

- [x] **TASK-112** · *RED* → *GREEN* · **17 / 음수 등 범위 밖 값을 `E-VALUE-001/002` 로 차단한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_input_boundary.py::test_*value*`
  - Code 대상: 위
  - ECB: **Boundary** + **Entity**

- [x] **TASK-113** · *RED* → *GREEN* · **0 의 개수가 정확히 2 가 아닐 때 `E-BLANK-001/002` 로 차단한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_input_boundary.py::test_*blank*`
  - Code 대상: 위
  - ECB: **Boundary** + **Entity**

- [x] **TASK-114** · *RED* → *GREEN* · **1~16 중복을 `E-DUP-001` 로 차단한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_input_boundary.py::test_*dup*`
  - Code 대상: 위
  - ECB: **Boundary** + **Entity**

- [x] **TASK-116** · *REFACTOR* · **`ErrorCode` 와 `ERROR_MESSAGES` 가 단일 모듈로 분리되어 유지된다**
  - Connected Test: 기존 모든 Boundary 테스트 그대로 통과
  - Code 대상: `src/magicsquare/boundary/error_codes.py::ErrorCode, ERROR_MESSAGES`

#### 1.3 빈칸 탐지

- [x] **TASK-121** · *RED* → *GREEN* · **빈칸 두 좌표를 행 우선 스캔 순서로 반환한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/domain/test_blank_finder.py`
  - Code 대상: `src/magicsquare/domain/blank_finder.py::BlankFinder`
  - ECB: **Entity**

#### 1.4 후보값(누락 숫자) 필터링

- [x] **TASK-131** · *RED* → *GREEN* · **1~16 중 누락된 두 수를 오름차순 쌍으로 반환한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/domain/test_missing_number_calculator.py`
  - Code 대상: `src/magicsquare/domain/missing_number_calculator.py::MissingNumberCalculator`
  - ECB: **Entity**

#### 1.5 마방진 판정 (I5, I6)

- [x] **TASK-141** · *RED* → *GREEN* · **모든 행·열·두 대각의 합이 34 와 동일함을 계산·반환한다**
  - Scenario Level: **L1 + L2**
  - Connected Test: `tests/domain/test_magic_square_specification.py`
  - Code 대상: `src/magicsquare/domain/magic_square_specification.py::MagicSquareSpecification`, `constants.py::MAGIC_CONSTANT`
  - ECB: **Entity**

#### 1.6 두 배치 시도 (출력 순서 정책)

- [x] **TASK-151** · *RED* → *GREEN* · **(작→첫, 큰→둘) 시도가 마방진을 만족하면 그 순서로 `int[6]` 을 반환한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/domain/test_placement_resolver.py::test_try1_*`
  - Code 대상: `src/magicsquare/domain/placement_resolver.py::PlacementResolver`
  - ECB: **Entity**

- [x] **TASK-152** · *RED* → *GREEN* · **첫 시도 실패 시 역순 배치 결과를 반환한다**
  - Scenario Level: **L2**
  - Connected Test: `tests/domain/test_placement_resolver.py::test_try2_*`
  - Code 대상: 위
  - ECB: **Entity**

- [x] **TASK-153** · *RED* → *GREEN* · **두 배치 모두 실패 시 `UnsolvableException` 으로 차단한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/domain/test_placement_resolver.py::test_unsolvable_*`
  - Code 대상: `src/magicsquare/domain/exceptions.py::UnsolvableException`
  - ECB: **Entity**

#### 1.7 Phase 1 게이트

- [x] **CHECK-1A** · `pytest tests/domain --cov=src/magicsquare/domain` Domain 커버리지 ≥ 95% 통과
- [x] **CHECK-1B** · `tests/architecture/test_layer_dependencies.py` 가 `domain → boundary` import 0 건임을 정적 확인
- [x] **CHECK-1C** · 어휘 규율: 모든 Phase 1 테스트명이 `반환 / 차단 / 계산 / 유지 / 허용 / 저장` 동사로 끝남

---

### Phase 2 — Control (`application/`) — Logic Track ✅

- [x] **TASK-201** · *RED* → *GREEN* · **`SolveMagicSquareUseCase.execute` 가 검증→탐지→누락→배치 시퀀스를 한 사이클로 반환한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/application/test_solve_magic_square_use_case.py::test_returns_*`
  - Code 대상: `src/magicsquare/application/solve_magic_square_use_case.py::SolveMagicSquareUseCase.execute`
  - ECB: **Control**

- [x] **TASK-202** · *RED* → *GREEN* · **유스케이스가 `UnsolvableException` 을 그대로 차단하여 위로 반환한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/application/test_solve_magic_square_use_case.py::test_propagates_*`
  - Code 대상: 위
  - ECB: **Control**

- [x] **TASK-204** · *REFACTOR* · **유스케이스에서 비즈니스 규칙 누출이 차단된다 — 합 계산·중복 검사 등은 Entity 호출로만 유지된다**
  - Connected Test: Phase 1 + Phase 2 전체 그대로 통과
  - Code 대상: 위
  - Checkpoint: `application/` 어떤 모듈도 `MAGIC_CONSTANT`, `range(1,17)` 같은 도메인 리터럴을 *직접* 사용하지 않음

#### 2.x Phase 2 게이트 ✅

- [x] **CHECK-2A** · `application/` 가 `boundary/`·외부 프레임워크를 import 하지 않음을 정적 검증이 차단
- [x] **CHECK-2B** · `pytest tests/application` 통과

---

### Phase 3 — Boundary (`boundary/`) — Logic Track ✅

#### 3.1 입력 어댑터 (정책 A — 도메인 단일 진실원천)

- [x] **TASK-301** · *RED* → *GREEN* · **`InputBoundary.parse` 가 잘못된 입력 5 종을 코드별로 차단한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_input_boundary.py`
  - Code 대상: `src/magicsquare/boundary/input_boundary.py::InputBoundary.parse`
  - ECB: **Boundary**

#### 3.2 에러 코드·메시지 매핑

- [x] **TASK-311** · *RED* → *GREEN* · **도메인 오류가 boundary 표준 코드/메시지로 반환된다** (문자 단위 동일)
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_use_case_delegation.py`
  - Code 대상: `src/magicsquare/boundary/error_codes.py::ErrorCode, ERROR_MESSAGES`, `boundary/exceptions.py::BoundaryException`
  - ECB: **Boundary**

#### 3.3 출력 어댑터

- [x] **TASK-321** · *RED* → *GREEN* · **성공 응답이 `int[6]` 길이·1-index·범위 1~4 를 포함한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/boundary/test_output_boundary.py::test_serialize_*`
  - Code 대상: `src/magicsquare/boundary/output_boundary.py::OutputBoundary.serialize`
  - ECB: **Boundary**

- [x] **TASK-322** · *RED* → *GREEN* · **`UnsolvableException` 가 `E-UNSOLVABLE-001` 응답으로 반환된다**
  - Scenario Level: **L3**
  - Connected Test: `tests/boundary/test_use_case_delegation.py::test_unsolvable_*`
  - Code 대상: `src/magicsquare/composition.py::MagicSquareApp.solve` (예외 매핑)
  - ECB: **Boundary**

#### 3.x Phase 3 게이트 ✅

- [x] **CHECK-3A** · `pytest tests/boundary --cov=src/magicsquare/boundary` Boundary 커버리지 ≥ 85% 통과
- [x] **CHECK-3B** · 메시지 문자열 일치성 — Report 2 §2.4 / `ERROR_MESSAGES` 와 diff 0
- [x] **CHECK-3C** · 어휘 규율: 모든 Boundary 테스트가 `반환 / 차단 / 포함한다` 등 통과 동사로 끝남

---

### Phase 4 — Data Adapter (`data/`) ✅

- [x] **TASK-341** · *RED* → *GREEN* · **InMemory `MatrixRepository` 가 save 후 load 시 동일 grid 를 반환한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/data/test_in_memory_matrix_repository.py`, `tests/data/matrix_repository_contract.py`
  - Code 대상: `src/magicsquare/data/in_memory_matrix_repository.py::InMemoryMatrixRepository`
  - ECB: **Boundary** (Data Adapter)

- [x] **TASK-342** · *RED* → *GREEN* · **File(JSON) `MatrixRepository` 가 동일 Port 계약을 유지한다**
  - Scenario Level: **L1 + L3**
  - Connected Test: `tests/data/test_file_matrix_repository.py`, `tests/data/matrix_repository_contract.py`
  - Code 대상: `src/magicsquare/data/file_matrix_repository.py::FileMatrixRepository`
  - ECB: **Boundary**

- [x] **TASK-343** · *RED* → *GREEN* · **두 어댑터가 동일 시나리오에서 동일 결과를 반환한다**
  - Connected Test: `tests/data/matrix_repository_contract.py` (parametric)
  - Code 대상: `src/magicsquare/data/matrix_repository.py` (Port)

#### 4.x Phase 4 게이트 ✅

- [x] **CHECK-4A** · `pytest tests/data --cov=src/magicsquare/data` Data 커버리지 ≥ 80% 통과

---

### Phase 5 — Integration & Architecture Gates ✅

- [x] **TASK-401** · *RED* → *GREEN* · **`MagicSquareApp.solve` 가 유효 입력에서 `int[6]` 을 반환한다** (R1 경로)
  - Scenario Level: **L1**
  - Connected Test: `tests/integration/test_end_to_end.py`
  - Code 대상: `src/magicsquare/composition.py::MagicSquareApp.solve`
  - ECB: 통합 (Boundary→Control→Entity)

- [x] **TASK-402** · *RED* → *GREEN* · **잘못된 입력 시 도메인 미호출 + 코드/메시지 고정을 반환한다**
  - Scenario Level: **L3**
  - Connected Test: `tests/integration/test_end_to_end.py::test_invalid_*`
  - Code 대상: 위
  - ECB: 통합

- [x] **TASK-403** · *RED* → *GREEN* · **`solve_and_persist` / `solve_from_storage` 가 Repository 교체 시에도 결과를 유지한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/integration/test_end_to_end.py::test_repository_*`, `tests/integration/test_composition_root.py`
  - Code 대상: `src/magicsquare/composition.py::MagicSquareApp.solve_and_persist, solve_from_storage`
  - ECB: 통합

- [x] **TASK-405** · *REFACTOR* · **Composition Root 외 어떤 모듈도 의존성 와이어링을 포함하지 않는다**
  - Connected Test: 통합 + 아키텍처 테스트 그대로 통과
  - Code 대상: `src/magicsquare/composition.py`
  - Checkpoint: Repository 어댑터(InMemory ↔ File) 교체 시 Domain·Boundary 코드 변경 0 줄

#### 5.x Phase 5 게이트 ✅

- [x] **CHECK-5A** · `tests/architecture/test_layer_dependencies.py` 가 ECB 의존 방향 위반 0 건임을 차단
- [x] **CHECK-5B** · `tests/architecture/test_coverage_thresholds.py` 가 레이어별 임계 미달을 차단
- [x] **CHECK-5C** · `python demo.py` 7 케이스 모두 기대대로 출력

---

### Phase 6 — Web UI Dual-Track TDD ☐ (M5, 진행 예정)

> 본 Phase 부터 **Dual-Track TDD 가 정식 가동** 된다. UI Track 테스트는 `domain/`·`application/` 모듈을 import 하지 않는다 (DT-01).

- [ ] **TASK-601** · *RED* · **4×4 입력 그리드가 화면에 보인다**
  - Scenario Level: **L0**
  - Connected Test: `tests/ui/test_grid_view.py::test_grid_view_with_16_cells_is_visible`
  - Code 대상: `src/magicsquare/ui/grid_view.py` (M5 신설)
  - ECB: **Boundary** (UI Adapter)
  - 어휘: UX Contract — `보인다`

- [ ] **TASK-602** · *RED* · **빈칸 두 곳에서 숫자 입력이 활성화된다**
  - Scenario Level: **L1**
  - Connected Test: `tests/ui/test_grid_view.py::test_blank_inputs_are_enabled`
  - Code 대상: 위
  - 어휘: UX Contract — `활성화`

- [ ] **TASK-603** · *RED* · **결과 영역이 6 개 셀(`r1,c1,n1,r2,c2,n2`)을 포함한다**
  - Scenario Level: **L1**
  - Connected Test: `tests/ui/test_result_view.py::test_result_panel_contains_six_cells`
  - Code 대상: `src/magicsquare/ui/result_view.py`
  - 어휘: UX Contract — `포함한다`

- [ ] **TASK-604** · *RED* · **잘못된 입력 시 에러 메시지가 보인다**
  - Scenario Level: **L3**
  - Connected Test: `tests/ui/test_error_banner.py::test_error_banner_is_visible_for_e_blank_001`
  - Code 대상: `src/magicsquare/ui/error_banner.py`
  - 어휘: UX Contract — `보인다`

- [ ] **TASK-611** · *GREEN* · **UI 어댑터 최소 구현** `[no-decision-filter]` (FastAPI / Flask / Streamlit 중 1 택 — 별도 ADR-0002 등재 후 진행, 개별 RED 테스트는 TASK-601~604 가 단일 진실원천)
  - Connected Test: TASK-601 ~ 604 통과
  - Code 대상: 위
  - Checkpoint: 새 의존성은 `pyproject.toml [project.optional-dependencies] ui` 로 격리

- [x] **TASK-621** · *DOC/CI* · **PR 템플릿에 UI Track / Logic Track 체크박스 활성화** `[no-decision-filter]`
  - Connected Test: PR 템플릿 자체 (수동 검수). 향후 `tests/architecture/test_pr_template.py` 로 정적 검증 가능.
  - Code 대상: `.github/pull_request_template.md`
  - 출처: PRD §11.5.7 AR-DT-02

- [x] **TASK-622** · *RED* → *GREEN* · **§11.5.5 3 단 매핑표 미등재 시나리오의 테스트가 차단된다**
  - Scenario Level: **L0** (메타 게이트)
  - Connected Test: `tests/architecture/test_scenario_mapping_registry.py` (5 케이스)
  - Code 대상: `tests/architecture/test_scenario_mapping_registry.py`, `docs/PRD.md` §11.5.5 매핑표 파서
  - 출처: PRD §11.5.7 AR-DT-03

- [x] **TASK-623** · *RED* → *GREEN* · **DT-04 Decision 필터 — 허용 동사로 끝나지 않는 To-Do 가 차단된다**
  - Scenario Level: **L0**
  - Connected Test: `tests/architecture/test_decision_filter.py` (3 케이스)
  - Code 대상: `tests/architecture/test_decision_filter.py` + `docs/TODO.md` 파서
  - 출처: PRD §11.5.4 DT-04
  - Checkpoint: 의도적으로 동사 게이트 밖에 두는 메타 Task 는 라인에 `[no-decision-filter]` 마커를 붙임

#### 6.x Phase 6 게이트 ☐

- [ ] **CHECK-6A** · `tests/ui/` 가 `domain/` · `application/` 모듈 import 0 건 (DT-01 정적 검증)
- [ ] **CHECK-6B** · UI 트랙 커버리지 ≥ 85%
- [ ] **CHECK-6C** · UX Contract 테스트명 모두 `보인다 / 가능하다 / 활성화 / 포함한다` 동사로 끝남

---

### Phase 7 — MLOps Triple-Track 🔒 (Proposed, 보류)

> [ADR-0001](adr/0001-mlops-triple-track.md) **Proposed** 상태. AC-1 ~ AC-4 가 모두 충족될 때까지 본 보드에 Task 추가 금지.
> ML 동사(`예측한다 / 추론한다 / 거부한다 / 회복한다 / 감지한다 / 재학습한다`) 로 끝나는 To-Do 는 등재되지 않는다.

- [ ] **AC-1** · M5 (Web UI + Dual-Track TDD) 가 §13 Definition of Done 통과
- [ ] **AC-2** · ML use case 후보 중 하나가 정식으로 PRD §2.1 Goals 에 등재 (학습 데이터·평가 메트릭·서빙 인터페이스 정의)
- [ ] **AC-3** · ML 동사 집합 + `src/magicsquare/ml/` 디렉터리 PRD 개정안이 작성·합의됨
- [ ] **AC-4** · 트랙 독립성 정적 검증을 `tests/architecture/` 가 강제 가능함을 확인

---

## 4. Concept-to-Code Traceability 요약

| Invariant / Rule | Story | Task (RED) | Test | Code | 상태 |
|---|---|---|---|---|---|
| I1 행·열 길이 4 | US-001 | TASK-111 | `test_input_boundary.py::test_*shape*` | `domain/grid.py`, `boundary/input_boundary.py` | ✅ |
| I2 셀 ∈ {0}∪[1,16] | US-001 | TASK-112 | `test_input_boundary.py::test_*value*` | 위 | ✅ |
| I3 count(0)=2 | US-001 | TASK-113 | `test_input_boundary.py::test_*blank*` | 위 | ✅ |
| I4 1~16 중복 없음 | US-001 | TASK-114 | `test_input_boundary.py::test_*dup*` | 위 | ✅ |
| I5 모든 합 = 34 | US-004 | TASK-141 | `test_magic_square_specification.py` | `domain/magic_square_specification.py` | ✅ |
| I6 `MAGIC_CONSTANT=34` | US-004 | TASK-141 | 위 | `domain/constants.py::MAGIC_CONSTANT` | ✅ |
| 빈칸 스캔 순서 | US-002 | TASK-121 | `test_blank_finder.py` | `domain/blank_finder.py` | ✅ |
| 누락 두 수 오름차순 | US-003 | TASK-131 | `test_missing_number_calculator.py` | `domain/missing_number_calculator.py` | ✅ |
| 출력 (n1,n2) 순서 | US-005 | TASK-151/152 | `test_placement_resolver.py::test_try{1,2}_*` | `domain/placement_resolver.py` | ✅ |
| 해 없음 | US-007 | TASK-153/322 | `test_placement_resolver.py::test_unsolvable_*`, `test_use_case_delegation.py::test_unsolvable_*` | `domain/exceptions.py`, `boundary/error_codes.py` | ✅ |
| 1-index / `int[6]` 외부 계약 | US-006 | TASK-321 | `test_output_boundary.py::test_serialize_*` | `boundary/output_boundary.py` | ✅ |
| 통합 R1 | US-006 | TASK-401 | `test_end_to_end.py` | `composition.py` | ✅ |
| Repository save = load | US-008 | TASK-341/342 | `tests/data/matrix_repository_contract.py` | `data/in_memory_matrix_repository.py`, `data/file_matrix_repository.py` | ✅ |
| UX 그리드 가시성 | US-009 | TASK-601 | `tests/ui/test_grid_view.py` (예정) | `src/magicsquare/ui/grid_view.py` (예정) | ☐ |

---

## 5. 사용 규약 (작성·검토 시 반드시 점검)

1. **한 PR = 한 Task = 한 phase** (RED 전용 / GREEN 전용 / REFACTOR 전용).
2. RED Task 머지는 *해당 테스트가 실패함* 을 CI 에서 확인한 뒤 GREEN PR 로만 닫는다.
3. GREEN PR 은 *RED 와 무관한 코드를 수정하지 않는다*.
4. REFACTOR PR 은 *새 테스트 추가 금지*. 기존 테스트만으로 회귀를 차단한다.
5. UI/Boundary 테스트는 도메인 모듈을 import 하지 않는다 (DT-01).
6. ML/예측/추론 동사로 끝나는 To-Do 는 본 보드에 **추가하지 않는다** (ADR-0001 보류).
7. Decision 필터 통과 동사로 끝나지 않는 항목은 **체크포인트** 로만 둔다 (Task 화 금지).
