"""BlankFinder — locates the two blank cells in row-major scan order."""
from __future__ import annotations

from magicsquare.domain.blanks import Blanks
from magicsquare.domain.constants import BLANK_VALUE, EXPECTED_BLANK_COUNT, GRID_SIZE
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.position import Position


class BlankFinder:
    """Stateless service: domain rule = exactly EXPECTED_BLANK_COUNT blanks."""

    def find(self, grid: Grid) -> Blanks:
        positions: list[Position] = []
        rows = grid.rows()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if rows[r][c] == BLANK_VALUE:
                    positions.append(Position(r, c))
        if len(positions) != EXPECTED_BLANK_COUNT:
            raise InvalidGridException(
                f"grid must contain exactly {EXPECTED_BLANK_COUNT} blanks, "
                f"found {len(positions)}"
            )
        return Blanks(first=positions[0], second=positions[1])
