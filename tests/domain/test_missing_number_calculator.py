"""MissingNumberCalculatorTest — MN-01..MN-05 (INV-3, INV-9, INV-11)."""
from __future__ import annotations

import pytest

from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.missing_number_calculator import MissingNumberCalculator
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


@pytest.fixture
def calc() -> MissingNumberCalculator:
    return MissingNumberCalculator()


class TestMissingNumberCalculator:
    def test_MN_01_returns_small_then_large(self, calc: MissingNumberCalculator) -> None:
        matrix = with_blanks(DURER_MAGIC, (1, 1), (0, 0))  # remove 10 and 16
        grid = Grid.of(matrix)
        pair = calc.calculate(grid)
        assert pair.small == 10
        assert pair.large == 16

    def test_MN_02_extreme_pair_one_and_sixteen(self, calc: MissingNumberCalculator) -> None:
        matrix = with_blanks(DURER_MAGIC, (3, 3), (0, 0))  # remove 1 and 16
        grid = Grid.of(matrix)
        pair = calc.calculate(grid)
        assert pair.small == 1
        assert pair.large == 16

    def test_MN_03_value_out_of_range_is_blocked_at_grid_level(self) -> None:
        # Note: 17 is rejected by Grid.of long before the calculator can see it (INV-2).
        with pytest.raises(InvalidGridException):
            Grid.of(
                [
                    [17, 3, 2, 13],
                    [5, 10, 11, 8],
                    [9, 6, 7, 12],
                    [4, 15, 14, 1],
                ]
            )

    def test_MN_04_duplicate_nonzero_is_blocked_at_grid_level(self) -> None:
        with pytest.raises(InvalidGridException):
            Grid.of(
                [
                    [16, 3, 5, 13],
                    [5, 10, 11, 8],
                    [9, 6, 7, 12],
                    [4, 15, 14, 1],
                ]
            )

    def test_MN_05_determinism_repeated_calls_yield_same_result(
        self, calc: MissingNumberCalculator
    ) -> None:
        matrix = with_blanks(DURER_MAGIC, (1, 1), (0, 0))
        grid = Grid.of(matrix)
        results = {(calc.calculate(grid).small, calc.calculate(grid).large) for _ in range(50)}
        assert results == {(10, 16)}

    def test_MN_calculator_rejects_non_two_blanks(self, calc: MissingNumberCalculator) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0))
        grid = Grid.of(matrix)
        with pytest.raises(InvalidGridException):
            calc.calculate(grid)
