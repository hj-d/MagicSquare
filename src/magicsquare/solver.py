"""Function-style facade for the Magic Square 4x4 puzzle.

Re-exposes the Clean Architecture pipeline (``InputBoundary`` →
``SolveMagicSquareUseCase`` → ``OutputBoundary``) as four flat functions
matching the practice prompt's API:

    solution(matrix)            -> list[int]   # length 6, 1-indexed
    find_blank_coords(grid)     -> list[(r, c)]
    find_not_exist_nums(grid)   -> list[int]
    is_magic_square(grid)       -> bool

This module owns *no* domain logic. ``solution`` simply delegates to
``MagicSquareApp.solve``. The three small helpers are pure list-of-list
implementations of well-known invariants and exist so that the LOGIC-RED
tests can pin them down independently of the layered services.
"""
from __future__ import annotations

from magicsquare.composition import MagicSquareApp
from magicsquare.domain.constants import (
    BLANK_VALUE,
    EXPECTED_BLANK_COUNT,
    GRID_SIZE,
    MAGIC_CONSTANT,
    MAX_VALUE,
    MIN_VALUE,
)


def solution(matrix: list[list[int]]) -> list[int]:
    """Return ``[r1, c1, n1, r2, c2, n2]`` (1-indexed) for the solving placement.

    Validation (shape / value / blank-count / duplicates) and the
    deterministic small→first / reverse fallback strategy are inherited
    from the existing Clean Architecture pipeline.
    """
    return MagicSquareApp().solve(matrix)


def find_blank_coords(grid: list[list[int]]) -> list[tuple[int, int]]:
    """Return the two blank cell coordinates in row-major order.

    Raises ``ValueError`` if the grid does not have exactly two blanks.
    This is a pure domain helper; full boundary error codes are produced
    by ``solution`` via ``InputBoundary``.
    """
    coords: list[tuple[int, int]] = []
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == BLANK_VALUE:
                coords.append((r, c))
    if len(coords) != EXPECTED_BLANK_COUNT:
        raise ValueError(
            f"expected {EXPECTED_BLANK_COUNT} blanks, found {len(coords)}"
        )
    return coords


def find_not_exist_nums(grid: list[list[int]]) -> list[int]:
    """Return the missing numbers (ascending) of a 4x4 grid drawing from 1..16."""
    present = {value for row in grid for value in row if value != BLANK_VALUE}
    full = set(range(MIN_VALUE, MAX_VALUE + 1))
    return sorted(full - present)


def is_magic_square(grid: list[list[int]]) -> bool:
    """Return ``True`` iff every row, column, and both diagonals sum to 34."""
    if len(grid) != GRID_SIZE:
        return False
    if any(len(row) != GRID_SIZE for row in grid):
        return False

    target = MAGIC_CONSTANT

    for row in grid:
        if sum(row) != target:
            return False

    for c in range(GRID_SIZE):
        if sum(grid[r][c] for r in range(GRID_SIZE)) != target:
            return False

    if sum(grid[i][i] for i in range(GRID_SIZE)) != target:
        return False
    if sum(grid[i][GRID_SIZE - 1 - i] for i in range(GRID_SIZE)) != target:
        return False

    return True


__all__ = [
    "solution",
    "find_blank_coords",
    "find_not_exist_nums",
    "is_magic_square",
]
