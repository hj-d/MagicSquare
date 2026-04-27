"""InputBoundaryContractTest — IB-01 .. IB-13.

Each error message is compared *byte-for-byte* against the frozen catalog.
"""
from __future__ import annotations

import pytest

from magicsquare.boundary.error_codes import ERROR_MESSAGES, ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.boundary.input_boundary import InputBoundary
from magicsquare.domain.grid import Grid
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


@pytest.fixture
def boundary() -> InputBoundary:
    return InputBoundary()


def _capture(boundary: InputBoundary, matrix: object) -> BoundaryException:
    with pytest.raises(BoundaryException) as exc_info:
        boundary.parse(matrix)
    return exc_info.value


def _assert_error(err: BoundaryException, code: ErrorCode) -> None:
    assert err.code == code
    assert err.message == ERROR_MESSAGES[code]


class TestShapeViolations:
    def test_IB_01_none_input(self, boundary: InputBoundary) -> None:
        _assert_error(_capture(boundary, None), ErrorCode.SHAPE_001)

    def test_IB_02_three_rows(self, boundary: InputBoundary) -> None:
        matrix = [[0, 0, 0, 0]] * 3
        _assert_error(_capture(boundary, matrix), ErrorCode.SHAPE_001)

    def test_IB_03_five_rows(self, boundary: InputBoundary) -> None:
        matrix = [[0, 0, 0, 0]] * 5
        _assert_error(_capture(boundary, matrix), ErrorCode.SHAPE_001)

    def test_IB_04_row_of_three(self, boundary: InputBoundary) -> None:
        matrix = [[1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15]]
        _assert_error(_capture(boundary, matrix), ErrorCode.SHAPE_002)

    def test_IB_05_row_of_five(self, boundary: InputBoundary) -> None:
        matrix = [[1, 2, 3, 4, 5]] * 4
        _assert_error(_capture(boundary, matrix), ErrorCode.SHAPE_002)


class TestValueViolations:
    def test_IB_06_negative_one(self, boundary: InputBoundary) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        matrix[0][0] = -1
        _assert_error(_capture(boundary, matrix), ErrorCode.VALUE_001)

    def test_IB_07_seventeen(self, boundary: InputBoundary) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        matrix[0][0] = 17
        _assert_error(_capture(boundary, matrix), ErrorCode.VALUE_002)


class TestBlankCountViolations:
    def test_IB_08_zero_blanks(self, boundary: InputBoundary) -> None:
        _assert_error(_capture(boundary, DURER_MAGIC), ErrorCode.BLANK_001)

    def test_IB_09_one_blank(self, boundary: InputBoundary) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0))
        _assert_error(_capture(boundary, matrix), ErrorCode.BLANK_001)

    def test_IB_10_three_blanks(self, boundary: InputBoundary) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (1, 1), (2, 2))
        _assert_error(_capture(boundary, matrix), ErrorCode.BLANK_002)


class TestDuplicateViolations:
    def test_IB_11_five_appears_twice(self, boundary: InputBoundary) -> None:
        matrix = [
            [16, 3, 5, 13],
            [5, 10, 11, 8],
            [9, 6, 7, 12],
            [4, 15, 14, 1],
        ]
        # Need to also make blanks==2 so we test DUP_001 in priority order:
        # but DUP_001 is checked AFTER blank count. Make the matrix have 0 zeros (blanks=0)
        # then BLANK_001 fires first. To test DUP_001 specifically, ensure exactly 2 blanks AND a duplicate.
        matrix = [
            [0, 3, 5, 13],
            [5, 10, 11, 8],
            [9, 6, 7, 12],
            [4, 15, 14, 0],
        ]
        _assert_error(_capture(boundary, matrix), ErrorCode.DUP_001)


class TestHappyPathDelegation:
    def test_IB_12_valid_input_returns_grid(self, boundary: InputBoundary) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = boundary.parse(matrix)
        assert isinstance(grid, Grid)


class TestPriorityOrdering:
    def test_IB_13_shape_violation_takes_priority_over_duplicate(
        self, boundary: InputBoundary
    ) -> None:
        # Row 0 has length 3 (SHAPE_002) AND value 5 is duplicated below.
        matrix = [[1, 2, 3], [5, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15]]
        _assert_error(_capture(boundary, matrix), ErrorCode.SHAPE_002)
