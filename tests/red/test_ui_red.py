"""UI / Boundary RED — Track A.

Six failing tests that protect the input/output *contract* of the function
``solution(matrix) -> int[6]``. The implementation does **not yet exist**;
each test below is therefore expected to FAIL until GREEN phase.

Mapping to the design report (§3.2 of
``Report/9.Git_Feature_Dual_Track_TDD_Branch_Report.md``):

    UI-RED-01  test_UI_RED_01_non_4x4_input_raises
    UI-RED-02  test_UI_RED_02_blank_count_not_two_raises
    UI-RED-03  test_UI_RED_03_out_of_range_value_raises
    UI-RED-04  test_UI_RED_04_duplicate_nonzero_value_raises
    UI-RED-05  test_UI_RED_05_return_length_is_six
    UI-RED-06  test_UI_RED_06_returned_coords_are_one_indexed
"""
from __future__ import annotations

import pytest


class TestTrackAInputContract:
    def test_UI_RED_01_non_4x4_input_raises(self, solver, grid_3x4) -> None:
        with pytest.raises(Exception):
            solver.solution(grid_3x4)

    def test_UI_RED_01b_5x5_input_raises(self, solver, grid_5x5) -> None:
        with pytest.raises(Exception):
            solver.solution(grid_5x5)

    def test_UI_RED_02_blank_count_not_two_raises(
        self, solver, grid_zero_blanks, grid_three_blanks
    ) -> None:
        with pytest.raises(Exception):
            solver.solution(grid_zero_blanks)
        with pytest.raises(Exception):
            solver.solution(grid_three_blanks)

    def test_UI_RED_03_out_of_range_value_raises(
        self, solver, grid_value_seventeen, grid_value_negative
    ) -> None:
        with pytest.raises(Exception):
            solver.solution(grid_value_seventeen)
        with pytest.raises(Exception):
            solver.solution(grid_value_negative)

    def test_UI_RED_04_duplicate_nonzero_value_raises(
        self, solver, grid_duplicate_seven
    ) -> None:
        with pytest.raises(Exception):
            solver.solution(grid_duplicate_seven)


class TestTrackAOutputContract:
    def test_UI_RED_05_return_length_is_six(self, solver, grid_corners_blank) -> None:
        result = solver.solution(grid_corners_blank)
        assert isinstance(result, (list, tuple))
        assert len(result) == 6

    def test_UI_RED_06_returned_coords_are_one_indexed(
        self, solver, grid_corners_blank
    ) -> None:
        result = solver.solution(grid_corners_blank)
        r1, c1, _n1, r2, c2, _n2 = result
        assert (r1, c1) == (1, 1), (
            "blank at 0-index (0,0) must surface as 1-index (1,1)"
        )
        assert (r2, c2) == (4, 4), (
            "blank at 0-index (3,3) must surface as 1-index (4,4)"
        )
        for coord in (r1, c1, r2, c2):
            assert 1 <= coord <= 4, f"coord {coord} out of 1-index range [1, 4]"
