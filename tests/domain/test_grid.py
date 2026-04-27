"""GridTest — GD-01 .. GD-10 (Invariants INV-1, INV-2, INV-3, INV-12)."""
from __future__ import annotations

import pytest

from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.position import Position
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


class TestGridConstruction:
    def test_GD_01_valid_4x4_with_two_blanks_constructs(self) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        assert grid.value_at(Position(0, 0)) == 0
        assert grid.value_at(Position(3, 3)) == 0
        assert grid.value_at(Position(1, 1)) == 10

    def test_GD_02_three_rows_raises(self) -> None:
        matrix = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
        with pytest.raises(InvalidGridException):
            Grid.of(matrix)

    def test_GD_03_four_rows_five_cols_raises(self) -> None:
        matrix = [[1, 2, 3, 4, 5]] * 4
        with pytest.raises(InvalidGridException):
            Grid.of(matrix)

    def test_GD_04_none_raises(self) -> None:
        with pytest.raises(InvalidGridException):
            Grid.of(None)

    def test_GD_05_negative_value_raises(self) -> None:
        matrix = [
            [-1, 3, 2, 13],
            [5, 10, 11, 8],
            [9, 6, 7, 12],
            [4, 15, 14, 1],
        ]
        with pytest.raises(InvalidGridException):
            Grid.of(matrix)

    def test_GD_06_value_above_16_raises(self) -> None:
        matrix = [
            [17, 3, 2, 13],
            [5, 10, 11, 8],
            [9, 6, 7, 12],
            [4, 15, 14, 1],
        ]
        with pytest.raises(InvalidGridException):
            Grid.of(matrix)

    def test_GD_07_duplicate_nonzero_raises(self) -> None:
        matrix = [
            [16, 3, 5, 13],  # 5 is already at (1,0)
            [5, 10, 11, 8],
            [9, 6, 7, 12],
            [4, 15, 14, 1],
        ]
        with pytest.raises(InvalidGridException):
            Grid.of(matrix)

    def test_GD_08_two_zeros_are_not_considered_duplicates(self) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        assert grid is not None


class TestGridImmutabilityAndEquality:
    def test_GD_09_with_value_at_returns_new_instance_and_does_not_mutate_original(self) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        original = Grid.of(matrix)
        new_grid = original.with_value_at(Position(0, 0), 16)
        assert new_grid is not original
        assert original.value_at(Position(0, 0)) == 0
        assert new_grid.value_at(Position(0, 0)) == 16

    def test_GD_10_grids_with_identical_cells_are_equal(self) -> None:
        a = Grid.of(DURER_MAGIC)
        b = Grid.of([row[:] for row in DURER_MAGIC])
        assert a == b
        assert hash(a) == hash(b)


class TestGridAdditionalSafetyNets:
    def test_with_value_at_out_of_range_raises(self) -> None:
        grid = Grid.of(DURER_MAGIC)
        with pytest.raises(InvalidGridException):
            grid.with_value_at(Position(0, 0), -1)
        with pytest.raises(InvalidGridException):
            grid.with_value_at(Position(0, 0), 17)

    def test_with_value_at_introducing_duplicate_raises(self) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        with pytest.raises(InvalidGridException):
            grid.with_value_at(Position(0, 0), 5)  # 5 already at (1,0)

    def test_position_validation_is_enforced(self) -> None:
        with pytest.raises(InvalidGridException):
            Position(4, 0)
        with pytest.raises(InvalidGridException):
            Position(0, 4)
        with pytest.raises(InvalidGridException):
            Position(-1, 0)
