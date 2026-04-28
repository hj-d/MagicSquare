"""Logic RED — Track B.

Nine failing tests that pin down each domain *invariant* of the four
function-style entry points described in the practice prompt. None of the
target functions exist yet; every test below is therefore expected to FAIL
until GREEN phase.

Mapping to the design report (§3.3 of
``Report/9.Git_Feature_Dual_Track_TDD_Branch_Report.md``):

    LOGIC-RED-01   test_LOGIC_RED_01_find_blank_coords_returns_two_in_row_major
    LOGIC-RED-02   test_LOGIC_RED_02_find_not_exist_nums_returns_two_ascending
    LOGIC-RED-03a  test_LOGIC_RED_03a_is_magic_square_rejects_unequal_row_sums
    LOGIC-RED-03b  test_LOGIC_RED_03b_is_magic_square_rejects_unequal_col_sums
    LOGIC-RED-03c  test_LOGIC_RED_03c_is_magic_square_rejects_unequal_diagonals
    LOGIC-RED-03d  test_LOGIC_RED_03d_is_magic_square_constant_is_thirty_four
    LOGIC-RED-04a  test_LOGIC_RED_04a_solution_tries_small_to_first_blank_first
    LOGIC-RED-04b  test_LOGIC_RED_04b_solution_falls_back_to_reverse_mapping
    LOGIC-RED-04c  test_LOGIC_RED_04c_solution_returns_six_length_one_indexed
"""
from __future__ import annotations


class TestFindBlankCoords:
    def test_LOGIC_RED_01_find_blank_coords_returns_two_in_row_major(
        self, solver, grid_blanks_at_1_2_and_3_0
    ) -> None:
        coords = solver.find_blank_coords(grid_blanks_at_1_2_and_3_0)
        coords = list(coords)
        assert len(coords) == 2, "must return exactly 2 blank coordinates"
        first, second = coords[0], coords[1]
        assert tuple(first) == (1, 2), (
            "row-major scan must surface (1,2) before (3,0)"
        )
        assert tuple(second) == (3, 0)


class TestFindNotExistNums:
    def test_LOGIC_RED_02_find_not_exist_nums_returns_two_ascending(
        self, solver, grid_missing_5_and_12
    ) -> None:
        missing = list(solver.find_not_exist_nums(grid_missing_5_and_12))
        assert len(missing) == 2
        assert missing == [5, 12], "must be sorted ascending"


class TestIsMagicSquare:
    def test_LOGIC_RED_03_accepts_true_magic_square(
        self, solver, magic_durer
    ) -> None:
        """Sanity anchor for the predicate (true positive)."""
        assert solver.is_magic_square(magic_durer) is True

    def test_LOGIC_RED_03a_rejects_unequal_row_sums(
        self, solver, grid_unequal_row_sums
    ) -> None:
        assert solver.is_magic_square(grid_unequal_row_sums) is False

    def test_LOGIC_RED_03b_rejects_unequal_col_sums(
        self, solver, grid_unequal_col_sums
    ) -> None:
        assert solver.is_magic_square(grid_unequal_col_sums) is False

    def test_LOGIC_RED_03c_rejects_unequal_diagonals(
        self, solver, grid_unequal_diagonals
    ) -> None:
        assert solver.is_magic_square(grid_unequal_diagonals) is False

    def test_LOGIC_RED_03d_constant_is_thirty_four(
        self, solver, grid_uniform_sum_not_34
    ) -> None:
        assert solver.is_magic_square(grid_uniform_sum_not_34) is False


class TestSolutionStrategy:
    def test_LOGIC_RED_04a_tries_small_to_first_blank_first(
        self, solver, grid_small_to_first_blank
    ) -> None:
        result = solver.solution(grid_small_to_first_blank)
        r1, c1, n1, r2, c2, n2 = result
        assert (r1, c1) == (1, 2), "first blank in 1-index = (row 1, col 2)"
        assert (r2, c2) == (1, 4), "second blank in 1-index = (row 1, col 4)"
        assert n1 == 3, "small candidate (3) must land on the first blank"
        assert n2 == 13, "large candidate (13) must land on the second blank"

    def test_LOGIC_RED_04b_falls_back_to_reverse_mapping(
        self, solver, grid_reverse_mapping
    ) -> None:
        result = solver.solution(grid_reverse_mapping)
        r1, c1, n1, r2, c2, n2 = result
        assert (r1, c1) == (1, 1), "first blank in 1-index = (row 1, col 1)"
        assert (r2, c2) == (1, 3), "second blank in 1-index = (row 1, col 3)"
        assert n1 == 16, "first attempt (small→first) fails → reverse mapping puts 16 first"
        assert n2 == 2

    def test_LOGIC_RED_04c_returns_six_length_one_indexed(
        self, solver, grid_small_to_first_blank
    ) -> None:
        result = solver.solution(grid_small_to_first_blank)
        assert isinstance(result, (list, tuple))
        assert len(result) == 6
        r1, c1, _n1, r2, c2, _n2 = result
        for coord in (r1, c1, r2, c2):
            assert 1 <= coord <= 4
