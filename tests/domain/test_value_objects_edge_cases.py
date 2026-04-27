"""Edge-case coverage for domain VOs — drives Domain coverage past 95%."""
from __future__ import annotations

import pytest

from magicsquare.domain.blanks import Blanks
from magicsquare.domain.cell import Cell
from magicsquare.domain.constants import EXPECTED_BLANK_COUNT
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.magic_square_specification import MagicSquareSpecification
from magicsquare.domain.missing_pair import MissingPair
from magicsquare.domain.placement import Placement
from magicsquare.domain.position import Position
from tests._fixtures.known_grids import DURER_MAGIC


# ---------- Position ----------

class TestPositionTypeValidation:
    @pytest.mark.parametrize("bad", [True, 1.5, "0", None])
    def test_non_int_row_raises(self, bad: object) -> None:
        with pytest.raises(InvalidGridException):
            Position(bad, 0)  # type: ignore[arg-type]

    @pytest.mark.parametrize("bad", [True, 1.5, "0", None])
    def test_non_int_col_raises(self, bad: object) -> None:
        with pytest.raises(InvalidGridException):
            Position(0, bad)  # type: ignore[arg-type]


# ---------- Blanks ----------

class TestBlanksValidation:
    def test_distinct_positions_required(self) -> None:
        p = Position(0, 0)
        with pytest.raises(InvalidGridException):
            Blanks(first=p, second=p)

    def test_as_tuple(self) -> None:
        b = Blanks(first=Position(0, 0), second=Position(3, 3))
        assert b.as_tuple() == (Position(0, 0), Position(3, 3))

    def test_expected_count_constant(self) -> None:
        assert Blanks.expected_count() == EXPECTED_BLANK_COUNT


# ---------- MissingPair ----------

class TestMissingPairValidation:
    @pytest.mark.parametrize("bad", [True, 1.5, "1", None])
    def test_non_int_small_raises(self, bad: object) -> None:
        with pytest.raises(InvalidGridException):
            MissingPair(small=bad, large=10)  # type: ignore[arg-type]

    @pytest.mark.parametrize("bad", [True, 1.5, "1", None])
    def test_non_int_large_raises(self, bad: object) -> None:
        with pytest.raises(InvalidGridException):
            MissingPair(small=1, large=bad)  # type: ignore[arg-type]

    def test_value_below_one_raises(self) -> None:
        with pytest.raises(InvalidGridException):
            MissingPair(small=0, large=5)

    def test_value_above_sixteen_raises(self) -> None:
        with pytest.raises(InvalidGridException):
            MissingPair(small=1, large=17)

    def test_small_must_be_strictly_less_than_large(self) -> None:
        with pytest.raises(InvalidGridException):
            MissingPair(small=5, large=5)
        with pytest.raises(InvalidGridException):
            MissingPair(small=10, large=5)


# ---------- Placement ----------

class TestPlacementValidation:
    def test_distinct_positions_required(self) -> None:
        p = Position(0, 0)
        with pytest.raises(InvalidGridException):
            Placement(first_position=p, first_value=1, second_position=p, second_value=2)

    def test_distinct_values_required(self) -> None:
        with pytest.raises(InvalidGridException):
            Placement(
                first_position=Position(0, 0),
                first_value=5,
                second_position=Position(3, 3),
                second_value=5,
            )


# ---------- Grid ----------

class TestGridStructuralEdgeCases:
    def test_non_iterable_matrix_raises(self) -> None:
        with pytest.raises(InvalidGridException):
            Grid.of(42)  # type: ignore[arg-type]

    def test_non_iterable_row_raises(self) -> None:
        with pytest.raises(InvalidGridException):
            Grid.of([42, 42, 42, 42])  # type: ignore[arg-type]

    def test_non_int_cell_raises(self) -> None:
        bad = [list(row) for row in DURER_MAGIC]
        bad[0][0] = "16"  # type: ignore[assignment]
        with pytest.raises(InvalidGridException):
            Grid.of(bad)  # type: ignore[arg-type]

    def test_with_value_at_non_int_raises(self) -> None:
        grid = Grid.of(DURER_MAGIC)
        with pytest.raises(InvalidGridException):
            grid.with_value_at(Position(0, 0), "5")  # type: ignore[arg-type]

    def test_cells_returns_sixteen_cell_objects(self) -> None:
        grid = Grid.of(DURER_MAGIC)
        cells = grid.cells()
        assert len(cells) == 16
        assert all(isinstance(c, Cell) for c in cells)
        assert cells[0] == Cell(Position(0, 0), 16)
        assert cells[-1] == Cell(Position(3, 3), 1)

    def test_equality_with_non_grid_returns_not_implemented(self) -> None:
        grid = Grid.of(DURER_MAGIC)
        assert (grid == "not a grid") is False
        assert (grid != "not a grid") is True


# ---------- MagicSquareSpecification negative branches ----------

class TestSpecificationNegativeBranches:
    def test_value_outside_range_via_with_value_at_returns_false(self) -> None:
        # Grid.of forbids out-of-range values; with_value_at also guards.
        # We bypass via direct Grid construction (Grid public ctor accepts raw rows).
        rows = (
            (16, 3, 2, 13),
            (5, 10, 11, 8),
            (9, 6, 7, 12),
            (4, 15, 14, 99),  # out of range
        )
        bad = Grid(rows)
        assert MagicSquareSpecification().is_satisfied_by(bad) is False

    def test_duplicate_via_direct_construction_returns_false(self) -> None:
        rows = (
            (16, 3, 2, 13),
            (5, 10, 11, 8),
            (9, 6, 7, 12),
            (4, 15, 14, 16),  # 16 duplicated, not 1
        )
        bad = Grid(rows)
        assert MagicSquareSpecification().is_satisfied_by(bad) is False

    def test_missing_some_of_one_to_sixteen_returns_false(self) -> None:
        rows = (
            (1, 2, 3, 4),
            (5, 6, 7, 8),
            (9, 10, 11, 12),
            (13, 14, 15, 1),  # 16 missing, 1 duplicated
        )
        bad = Grid(rows)
        assert MagicSquareSpecification().is_satisfied_by(bad) is False
