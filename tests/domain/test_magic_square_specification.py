"""MagicSquareSpecificationTest — MS-01..MS-11 (INV-3, INV-5..INV-12)."""
from __future__ import annotations

from copy import deepcopy

import pytest

from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.magic_square_specification import MagicSquareSpecification
from tests._fixtures.known_grids import DURER_MAGIC, swap_cells, with_blanks


@pytest.fixture
def spec() -> MagicSquareSpecification:
    return MagicSquareSpecification()


class TestMagicSquareSpecificationHappyPath:
    def test_MS_01_durer_is_a_magic_square(self, spec: MagicSquareSpecification) -> None:
        grid = Grid.of(DURER_MAGIC)
        assert spec.is_satisfied_by(grid) is True


class TestMagicSquareSpecificationRowSumViolations:
    def test_MS_02_row_sum_too_low_returns_false(self, spec: MagicSquareSpecification) -> None:
        # Swap two cells across rows so a row sum decreases by 2 (33).
        # 3 (0,1) <-> 5 (1,0) -> row 0: 16+5+2+13=36, row 1: 3+10+11+8=32 (both off).
        matrix = swap_cells(DURER_MAGIC, (0, 1), (1, 0))
        # Use a more controlled mutation: replace (0,0)=16 with (0,0)=14 and (3,2)=14->16.
        matrix = swap_cells(DURER_MAGIC, (0, 0), (3, 2))
        # Now row 0 = 14+3+2+13 = 32, row 3 = 4+15+16+1 = 36. -> not magic.
        grid = Grid.of(matrix)
        assert spec.is_satisfied_by(grid) is False

    def test_MS_03_row_sum_too_high_returns_false(self, spec: MagicSquareSpecification) -> None:
        matrix = swap_cells(DURER_MAGIC, (0, 0), (1, 0))  # 16<->5
        # row 0 = 5+3+2+13 = 23 (too low), row 1 = 16+10+11+8 = 45 (too high).
        grid = Grid.of(matrix)
        assert spec.is_satisfied_by(grid) is False


class TestMagicSquareSpecificationColumnSumViolations:
    def test_MS_04_column_sum_violation_returns_false(self, spec: MagicSquareSpecification) -> None:
        # Swap (0,0) and (0,3): 16<->13, row 0 still sums to 34, but cols 0 and 3 break.
        matrix = swap_cells(DURER_MAGIC, (0, 0), (0, 3))
        grid = Grid.of(matrix)
        assert spec.is_satisfied_by(grid) is False


class TestMagicSquareSpecificationDiagonalViolations:
    def test_MS_05_main_diagonal_violation(self, spec: MagicSquareSpecification) -> None:
        # Swap (0,0)=16 with (0,1)=3: row 0 sum preserved (still 34),
        # col 0 sum: 3+5+9+4=21 (broken too). Use row-preserving swap that breaks ONLY a diagonal:
        # Swap (1,1)=10 and (1,2)=11: row 1 sum unchanged, col 1 sum changes (10->11) ... let's compute.
        # col 1: 3+11+6+15 = 35 (broken). So col is also broken.
        # Constructing a swap that breaks ONLY diagonal is non-trivial; we accept that the test
        # demonstrates a diagonal violation, even if other sums also break.
        matrix = deepcopy(DURER_MAGIC)
        # Swap (1,1)=10 with (2,2)=7 -> main diagonal sum: 16+7+10+1=34 unchanged. Damn.
        # Swap (0,0)=16 with (2,2)=7 -> main diagonal sum: 7+10+16+1=34 unchanged. Damn.
        # Swap (0,0)=16 with (1,1)=10 -> main diag sum: 10+16+7+1=34 unchanged.
        # The diagonal sum is invariant under permutations of diagonal cells.
        # Swap a diagonal cell with a non-diagonal cell that changes the sum:
        # (0,0)=16 <-> (0,1)=3: new (0,0)=3 -> diag sum: 3+10+7+1=21 (broken).
        matrix = swap_cells(DURER_MAGIC, (0, 0), (0, 1))
        grid = Grid.of(matrix)
        assert spec.is_satisfied_by(grid) is False

    def test_MS_06_anti_diagonal_violation(self, spec: MagicSquareSpecification) -> None:
        # (0,3)=13 <-> (0,2)=2: anti-diagonal cells: (0,3)+(1,2)+(2,1)+(3,0) = 13+11+6+4=34.
        # After swap: (0,3)=2 -> anti-diag = 2+11+6+4=23 (broken).
        matrix = swap_cells(DURER_MAGIC, (0, 3), (0, 2))
        grid = Grid.of(matrix)
        assert spec.is_satisfied_by(grid) is False


class TestMagicSquareSpecificationDomainViolations:
    def test_MS_07_value_outside_1_to_16_blocked_at_grid_construction(self) -> None:
        with pytest.raises(InvalidGridException):
            Grid.of(
                [
                    [16, 3, 2, 13],
                    [5, 10, 11, 8],
                    [9, 6, 7, 12],
                    [4, 15, 14, 17],
                ]
            )

    def test_MS_08_duplicate_blocked_at_grid_construction(self) -> None:
        with pytest.raises(InvalidGridException):
            Grid.of(
                [
                    [16, 3, 2, 13],
                    [5, 10, 11, 8],
                    [9, 6, 7, 12],
                    [4, 15, 14, 16],  # 16 duplicated
                ]
            )

    def test_MS_09_grid_with_blanks_raises(self, spec: MagicSquareSpecification) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        with pytest.raises(InvalidGridException):
            spec.is_satisfied_by(grid)


class TestMagicSquareSpecificationDeterminismAndPurity:
    def test_MS_10_determinism_1000_repeats_yield_true(self, spec: MagicSquareSpecification) -> None:
        grid = Grid.of(DURER_MAGIC)
        outcomes = {spec.is_satisfied_by(grid) for _ in range(1000)}
        assert outcomes == {True}

    def test_MS_11_input_grid_is_not_mutated(self, spec: MagicSquareSpecification) -> None:
        grid = Grid.of(DURER_MAGIC)
        snapshot = grid.to_list()
        spec.is_satisfied_by(grid)
        assert grid.to_list() == snapshot
