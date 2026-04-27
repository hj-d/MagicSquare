"""BlankFinderTest — BF-01 .. BF-06 (Invariant INV-4 + scan-order determinism)."""
from __future__ import annotations

import pytest

from magicsquare.domain.blank_finder import BlankFinder
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.position import Position
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


@pytest.fixture
def finder() -> BlankFinder:
    return BlankFinder()


class TestBlankFinderHappyPath:
    def test_BF_01_two_blanks_returned_in_row_major_order(self, finder: BlankFinder) -> None:
        matrix = with_blanks(DURER_MAGIC, (1, 2), (0, 0))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        assert blanks.first == Position(0, 0)
        assert blanks.second == Position(1, 2)


class TestBlankFinderInvalidBlankCount:
    def test_BF_02_zero_blanks_raises(self, finder: BlankFinder) -> None:
        grid = Grid.of(DURER_MAGIC)
        with pytest.raises(InvalidGridException):
            finder.find(grid)

    def test_BF_03_one_blank_raises(self, finder: BlankFinder) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0))
        grid = Grid.of(matrix)
        with pytest.raises(InvalidGridException):
            finder.find(grid)

    def test_BF_04_three_blanks_raises(self, finder: BlankFinder) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (1, 1), (2, 2))
        grid = Grid.of(matrix)
        with pytest.raises(InvalidGridException):
            finder.find(grid)


class TestBlankFinderScanOrderEdgeCases:
    def test_BF_05_corners_first_is_top_left(self, finder: BlankFinder) -> None:
        matrix = with_blanks(DURER_MAGIC, (3, 3), (0, 0))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        assert blanks.first == Position(0, 0)
        assert blanks.second == Position(3, 3)

    def test_BF_06_first_row_end_then_second_row_start(self, finder: BlankFinder) -> None:
        matrix = with_blanks(DURER_MAGIC, (1, 0), (0, 3))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        assert blanks.first == Position(0, 3)
        assert blanks.second == Position(1, 0)
