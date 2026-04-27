# Magic Square (4x4) — Clean Architecture × Dual-Track TDD

> 알고리즘 난이도가 아니라 **레이어 분리 + 계약 기반 테스트 + 리팩토링**을 훈련하기 위한 학습용 프로젝트.

## 입력/출력 계약 (Frozen Contract)

### 입력
- `list[list[int]]` 형태의 4×4 행렬
- `0` 은 빈칸을 의미
- 빈칸은 **정확히 2개**
- 모든 셀 ∈ `{0, 1, 2, …, 16}`
- `0` 이 아닌 값은 서로 중복 불가

### 출력 (성공)
- `list[int]`, **길이 6 고정**
- 형식: `[r1, c1, n1, r2, c2, n2]`
- 좌표는 **1-index** (1~4)
- `(r1, c1)` 은 행 우선 스캔에서 **첫 번째** 빈칸, `(r2, c2)` 는 두 번째 빈칸
- `n1, n2` 는 결정된 배치 순서 그대로 (정렬 금지)

## 레이어 구조

```
src/magicsquare/
├── domain/        # 순수 규칙·불변량 (다른 레이어를 참조하지 않음)
├── application/   # Use Case (Port에만 의존)
├── boundary/      # 입출력 경계 — 검증·번역
└── data/          # 저장/로드 Port + Adapter (InMemory, File)
```

## 빠른 시작

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
python -m pytest --cov=magicsquare --cov-branch --cov-report=term-missing
```

## 테스트 카테고리

| 카테고리 | 디렉터리 | 목적 |
|---|---|---|
| Domain | `tests/domain/` | 불변량·규칙·결정성 |
| Application | `tests/application/` | Use Case 위임 검증 |
| Boundary | `tests/boundary/` | 입출력 계약·에러 메시지 |
| Data | `tests/data/` | Repository Contract Test |
| Integration | `tests/integration/` | 정상/실패/Adapter 교체 |
| Architecture | `tests/architecture/` | 의존성 방향 정적 검증 |

## 커버리지 목표

| 레이어 | 라인 | 분기 |
|---|---|---|
| Domain | ≥ 95% | ≥ 90% |
| Boundary | ≥ 85% | ≥ 80% |
| Data | ≥ 80% | ≥ 75% |
