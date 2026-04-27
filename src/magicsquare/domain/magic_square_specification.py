"""MagicSquareSpecification — qualifies a fully-filled Grid as a magic square."""
from __future__ import annotations

from magicsquare.domain.constants import (
    BLANK_VALUE,
    GRID_SIZE,
    MAGIC_CONSTANT,
    MAX_VALUE,
    MIN_VALUE,
)
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid


class MagicSquareSpecification:
    """Checks: full multiset {1..16} + 4 row sums + 4 col sums + 2 diagonal sums all equal MAGIC_CONSTANT."""

    def is_satisfied_by(self, grid: Grid) -> bool:
        rows = grid.rows()
        if any(rows[r][c] == BLANK_VALUE for r in range(GRID_SIZE) for c in range(GRID_SIZE)):
            raise InvalidGridException(
                "specification requires a fully-filled grid (no blanks)"
            )
        if not self._uses_one_to_sixteen_uniquely(rows):
            return False
        return all(s == MAGIC_CONSTANT for s in self._all_ten_sums(rows))

    @staticmethod
    def _uses_one_to_sixteen_uniquely(rows: tuple[tuple[int, ...], ...]) -> bool:
        seen: set[int] = set()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                val = rows[r][c]
                if not (MIN_VALUE <= val <= MAX_VALUE):
                    return False
                if val in seen:
                    return False
                seen.add(val)
        return seen == set(range(MIN_VALUE, MAX_VALUE + 1))

    @staticmethod
    def _all_ten_sums(rows: tuple[tuple[int, ...], ...]) -> list[int]:
        sums = [sum(rows[r]) for r in range(GRID_SIZE)]
        sums += [sum(rows[r][c] for r in range(GRID_SIZE)) for c in range(GRID_SIZE)]
        sums.append(sum(rows[i][i] for i in range(GRID_SIZE)))
        sums.append(sum(rows[i][GRID_SIZE - 1 - i] for i in range(GRID_SIZE)))
        return sums
