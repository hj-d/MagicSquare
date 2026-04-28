"""Architecture Test (AR-DT-03) — verifies the §11.5.5 Scenario ↔ Track mapping registry.

PRD §11.5.7 AR-DT-03 states:
    "본 §11.5.5 매핑표에 등재되지 않은 시나리오에 대한 테스트는 리뷰에서 차단한다."

This test makes the gate *static* — the registry is parsed from `docs/PRD.md`
and validated against the Frozen Contract error codes in
`magicsquare.boundary.error_codes.ErrorCode`.

Pure-Python: no third-party Markdown parsing. The §11.5.5 block is identified
by its exact heading marker so PRD edits anywhere else do not affect the gate.

Rules:
  AR-DT-03-1: §11.5.5 mapping table is parseable and has at least 1 row.
  AR-DT-03-2: Every row has the 5 frozen columns
              (Scenario | Level | UX Contract | Logic Rule | 에러코드).
  AR-DT-03-3: Levels are members of {L0, L1, L2, L3}.
  AR-DT-03-4: Every error code reference of the form ``E-XXX-NNN`` in the
              mapping table corresponds to a real ErrorCode enum member.
  AR-DT-03-5: Every ErrorCode enum member (except INTERNAL_001) appears in
              the mapping table at least once. INTERNAL_001 is a guard
              against domain↔boundary contract drift and is intentionally
              not user-facing.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pytest

from magicsquare.boundary.error_codes import ErrorCode

ROOT = Path(__file__).resolve().parent.parent.parent
PRD_PATH = ROOT / "docs" / "PRD.md"

SECTION_HEADING_PREFIX = "#### 11.5.5"
NEXT_HEADING_PREFIX = "#### "

EXPECTED_HEADER_PREFIXES = ("Scenario", "Level", "UX Contract", "Logic Rule", "에러코드")
KNOWN_LEVELS = {"L0", "L1", "L2", "L3"}

ERROR_CODE_PATTERN = re.compile(r"E-[A-Z]+-\d{3}")
INTERNAL_GUARD_CODES = {ErrorCode.INTERNAL_001}

pytestmark = pytest.mark.architecture


@dataclass(frozen=True)
class MappingRow:
    scenario: str
    level: str
    ux_contract: str
    logic_rule: str
    error_code_cell: str


def _read_section_lines() -> list[str]:
    text = PRD_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    try:
        start = next(
            i
            for i, line in enumerate(lines)
            if line.strip().startswith(SECTION_HEADING_PREFIX)
        )
    except StopIteration:  # pragma: no cover
        pytest.fail(f"§11.5.5 heading not found in {PRD_PATH}")
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith(NEXT_HEADING_PREFIX):
            end = i
            break
    return lines[start:end]


def _parse_table(section_lines: list[str]) -> tuple[list[str], list[MappingRow]]:
    rows: list[list[str]] = []
    for line in section_lines:
        stripped = line.strip()
        if not stripped.startswith("|") or not stripped.endswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        rows.append(cells)
    if len(rows) < 3:
        return [], []
    headers = rows[0]
    separator = rows[1]
    if not all(set(c) <= set("-: ") and c.strip("-: ") == "" for c in separator):
        return headers, []
    body_rows: list[MappingRow] = []
    for cells in rows[2:]:
        if len(cells) != len(EXPECTED_HEADER_PREFIXES):
            continue
        body_rows.append(MappingRow(*cells))
    return headers, body_rows


@pytest.fixture(scope="module")
def parsed_table() -> tuple[list[str], list[MappingRow]]:
    return _parse_table(_read_section_lines())


class TestScenarioMappingRegistry:
    def test_AR_DT_03_1_table_is_parseable_and_has_rows(
        self, parsed_table: tuple[list[str], list[MappingRow]]
    ) -> None:
        _headers, body = parsed_table
        assert body, (
            "§11.5.5 매핑표를 파싱하지 못했거나 본문 행이 0 개. "
            "PRD.md 의 표 형식(헤더 | 구분선 | 본문)이 유지되는지 확인하라."
        )

    def test_AR_DT_03_2_each_row_has_five_frozen_columns(
        self, parsed_table: tuple[list[str], list[MappingRow]]
    ) -> None:
        headers, body = parsed_table
        assert len(headers) == len(EXPECTED_HEADER_PREFIXES), (
            f"§11.5.5 표 컬럼 수 변경됨. "
            f"기대: {len(EXPECTED_HEADER_PREFIXES)}, 실제: {len(headers)} ({headers})"
        )
        mismatched = [
            (i, headers[i], prefix)
            for i, prefix in enumerate(EXPECTED_HEADER_PREFIXES)
            if not headers[i].startswith(prefix)
        ]
        assert not mismatched, f"§11.5.5 헤더가 기대 prefix 와 불일치: {mismatched}"
        for row in body:
            assert row.scenario, f"빈 시나리오 행: {row}"
            assert row.level, f"빈 Level: {row}"

    def test_AR_DT_03_3_levels_are_known(
        self, parsed_table: tuple[list[str], list[MappingRow]]
    ) -> None:
        _headers, body = parsed_table
        unknown = [(r.scenario, r.level) for r in body if r.level not in KNOWN_LEVELS]
        assert not unknown, (
            f"§11.5.5 에 알 수 없는 Level 등재: {unknown}. "
            f"허용: {sorted(KNOWN_LEVELS)}"
        )

    def test_AR_DT_03_4_referenced_error_codes_exist_in_frozen_contract(
        self, parsed_table: tuple[list[str], list[MappingRow]]
    ) -> None:
        _headers, body = parsed_table
        valid_codes = {ec.value for ec in ErrorCode}
        offenders: list[tuple[str, str]] = []
        for row in body:
            for code_str in ERROR_CODE_PATTERN.findall(row.error_code_cell):
                if code_str not in valid_codes:
                    offenders.append((row.scenario, code_str))
        assert not offenders, (
            f"§11.5.5 가 Frozen Contract 에 없는 에러코드를 참조함: {offenders}. "
            f"`magicsquare.boundary.error_codes.ErrorCode` 와 정합 필요."
        )

    def test_AR_DT_03_5_all_user_facing_error_codes_appear_in_mapping(
        self, parsed_table: tuple[list[str], list[MappingRow]]
    ) -> None:
        _headers, body = parsed_table
        referenced: set[str] = set()
        for row in body:
            referenced.update(ERROR_CODE_PATTERN.findall(row.error_code_cell))
        required = {ec.value for ec in ErrorCode if ec not in INTERNAL_GUARD_CODES}
        missing = sorted(required - referenced)
        assert not missing, (
            f"Frozen Contract 의 사용자-노출 에러코드가 §11.5.5 매핑표에 누락됨: {missing}. "
            f"새 에러코드를 ErrorCode 에 추가했다면 PRD §11.5.5 에도 등재해야 함."
        )
