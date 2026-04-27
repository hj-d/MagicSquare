"""Reusable fixtures: known-correct magic squares + helpers for blanking cells."""
from __future__ import annotations

from copy import deepcopy

DURER_MAGIC: list[list[int]] = [
    [16, 3, 2, 13],
    [5, 10, 11, 8],
    [9, 6, 7, 12],
    [4, 15, 14, 1],
]


def with_blanks(matrix: list[list[int]], *positions: tuple[int, int]) -> list[list[int]]:
    """Return a deep copy of `matrix` with the given (row, col) cells set to 0."""
    out = deepcopy(matrix)
    for r, c in positions:
        out[r][c] = 0
    return out


def swap_cells(
    matrix: list[list[int]],
    pos_a: tuple[int, int],
    pos_b: tuple[int, int],
) -> list[list[int]]:
    """Swap two cell values, useful for constructing 'corrupted' (non-magic) grids."""
    out = deepcopy(matrix)
    ar, ac = pos_a
    br, bc = pos_b
    out[ar][ac], out[br][bc] = out[br][bc], out[ar][ac]
    return out
