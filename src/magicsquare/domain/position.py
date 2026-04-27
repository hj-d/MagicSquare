"""Position value object: 0-indexed (row, col) within the 4x4 grid."""
from __future__ import annotations

from dataclasses import dataclass

from magicsquare.domain.constants import GRID_SIZE
from magicsquare.domain.exceptions import InvalidGridException


@dataclass(frozen=True, slots=True)
class Position:
    row: int
    col: int

    def __post_init__(self) -> None:
        if not isinstance(self.row, int) or isinstance(self.row, bool):
            raise InvalidGridException(f"row must be int, got {type(self.row).__name__}")
        if not isinstance(self.col, int) or isinstance(self.col, bool):
            raise InvalidGridException(f"col must be int, got {type(self.col).__name__}")
        if not (0 <= self.row < GRID_SIZE):
            raise InvalidGridException(f"row out of range: {self.row}")
        if not (0 <= self.col < GRID_SIZE):
            raise InvalidGridException(f"col out of range: {self.col}")
