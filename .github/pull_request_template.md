<!--
이 템플릿은 PRD §11.5.7 AR-DT-02 에 의해 강제된다.
한 PR = (한 phase) × (한 트랙) × (한 Task) 만 포함한다.
README §10 (기여 워크플로) 도 함께 참고.
-->

## 요약 (Summary)

<!-- 1~3 문장으로 *왜* 이 PR 이 필요한지 적는다. *무엇* 은 diff 가 말한다. -->

## 트랙 (Track) — 정확히 하나만 체크

> PRD §11.5.1 정의에 따라 한 PR 은 단일 트랙만 포함한다 (DT-01 ~ DT-03).

- [ ] **UI Track** — `boundary/`, `tests/ui/`, UX Contract 동사 (`보인다 / 가능하다 / 활성화 / 포함한다`)
- [ ] **Logic Track** — `domain/`, `application/`, `boundary/`, `data/`, `tests/{domain,application,boundary,data,integration}/`, Logic Rule 동사 (`허용 / 유지 / 반환 / 차단 / 계산 / 저장`)
- [ ] **Architecture / Meta** — `tests/architecture/`, 정적 게이트, PR 템플릿, ADR (트랙 게이트 자체)
- [ ] **Docs Only** — `docs/**`, `Report/**`, `README.md` 등 (코드 변경 0)

## Phase — 정확히 하나만 체크

> PRD §11.4 / `.cursorrules.tdd_rules` 사이클. 한 PR 에 두 phase 를 섞지 않는다.

- [ ] **RED** — 실패하는 테스트 *추가*. 프로덕션 코드는 변경하지 않는다.
- [ ] **GREEN** — 직전 RED 테스트를 통과시키는 *최소* 구현. 리팩토링은 하지 않는다.
- [ ] **REFACTOR** — 외부 동작을 *유지* 한 채 구조만 개선. 새 테스트 추가 금지.
- [ ] **DOC / CHORE** — 문서·CI·도구. 테스트 동작에 영향이 없다.
- [ ] **BREAKING-CONTRACT** — Frozen Contract (입출력 스키마, ErrorCode, 메시지) 변경. PRD §7.2 절차를 따른다.

## 추적성 (Traceability) — 적어도 한 행은 채운다

> README §6 문서 지도 / `docs/TODO.md` §4 Traceability Matrix 와 정합되어야 한다.

| 항목 | 값 |
|---|---|
| 연결 Task | `TASK-XXX` |
| 연결 Story | `US-XXX` |
| PRD 섹션 | `§X.Y` |
| §11.5.5 매핑표 행 | `(시나리오 이름)` 또는 `N/A (Architecture/Meta)` |

## 게이트 체크리스트 (자동 / 수동)

> 모든 항목이 체크되어야 머지된다. 미체크 사유는 PR 설명에 명시.

### 자동 게이트 (CI)

- [ ] `python -m pytest` 가 로컬에서 통과
- [ ] `tests/architecture/test_layer_dependencies.py` 통과 (DEP-1 ~ DEP-4)
- [ ] `tests/architecture/test_coverage_thresholds.py` 통과 (Domain ≥ 95%, Application ≥ 90%, Boundary ≥ 85%, Data ≥ 80%)
- [ ] `tests/architecture/test_scenario_mapping_registry.py` 통과 (AR-DT-03)
- [ ] `tests/architecture/test_decision_filter.py` 통과 (DT-04)

### Phase 별 수동 게이트

- [ ] **RED** 인 경우: 추가한 테스트가 *현재 코드* 에서 실패함을 확인했다 (`pytest tests/path::test_name` 출력 첨부)
- [ ] **GREEN** 인 경우: 직전 RED 외 다른 테스트는 손대지 않았다 (diff 가 *최소* 임을 확인)
- [ ] **REFACTOR** 인 경우: 새 테스트가 추가되지 않았다 (`git diff --stat tests/` 가 0 줄)
- [ ] **BREAKING-CONTRACT** 인 경우: PRD §11.5.5 매핑표 / `ErrorCode` / `ERROR_MESSAGES` 가 동시에 갱신됐다

### 트랙 게이트

- [ ] **UI Track** 인 경우: `tests/ui/**` 가 `magicsquare.domain` / `magicsquare.application` 을 import 하지 않는다 (DT-01)
- [ ] **Logic Track** 인 경우: 새 테스트명이 Logic Rule 동사로 끝난다 (DT-04)

## 금지 패턴 (`.cursorrules.forbidden` — 자동 검사)

- [ ] `print()` 0 건
- [ ] 매직 넘버 / 매직 문자열 0 건 (`MAGIC_CONSTANT`, `ErrorCode` 등 상수만 사용)
- [ ] `bare except:` 0 건
- [ ] `eval()` / `exec()` 0 건
- [ ] 비밀키 / API 토큰 0 건
- [ ] 타입 힌트 누락 0 건
- [ ] ECB 역방향 import 0 건 (DEP-1 ~ DEP-3)

## 참고 (References)

<!-- 관련 ADR / PRD 변경 / 외부 자료 -->

- PRD: §
- ADR: <!-- 해당 시 -->
- TODO.md: TASK-

---

> 이 PR 이 위 어느 항목과도 정합되지 않는 *순수 메타 작업* (예: 본 템플릿 자체 수정) 인 경우, 본 템플릿의 모든 체크박스를 비워 두고 제목 prefix `[META]` 를 사용한다.
