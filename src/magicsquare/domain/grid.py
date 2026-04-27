"""Grid value object — immutable 4x4 board.

Enforces shape, value-domain, and (0-excluded) uniqueness invariants at construction.
"""
from __future__ import annotations

from typing import Iterable

from magicsquare.domain.cell import Cell
from magicsquare.domain.constants import (
    BLANK_VALUE,
    GRID_SIZE,
    MAX_VALUE,
)
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.position import Position


class Grid:
    __slots__ = ("_rows",)

    def __init__(self, rows: tuple[tuple[int, ...], ...]) -> None:
        self._rows = rows

    @classmethod
    def of(cls, matrix: Iterable[Iterable[int]] | None) -> "Grid":
        rows = cls._validate_and_freeze(matrix)
        cls._validate_uniqueness(rows)
        return cls(rows)

    @staticmethod
    def _validate_and_freeze(matrix: Iterable[Iterable[int]] | None) -> tuple[tuple[int, ...], ...]:
        if matrix is None:
            raise InvalidGridException("matrix is None")
        try:
            rows_list = list(matrix)
        except TypeError as exc:
            raise InvalidGridException("matrix is not iterable") from exc
        if len(rows_list) != GRID_SIZE:
            raise InvalidGridException(
                f"matrix must have {GRID_SIZE} rows, got {len(rows_list)}"
            )
        frozen: list[tuple[int, ...]] = []
        for r_idx, row in enumerate(rows_list):
            try:
                row_list = list(row)
            except TypeError as exc:
                raise InvalidGridException(f"row {r_idx} is not iterable") from exc
            if len(row_list) != GRID_SIZE:
                raise InvalidGridException(
                    f"row {r_idx} must have {GRID_SIZE} columns, got {len(row_list)}"
                )
            for c_idx, val in enumerate(row_list):
                if isinstance(val, bool) or not isinstance(val, int):
                    raise InvalidGridException(
                        f"cell ({r_idx},{c_idx}) must be int, got {type(val).__name__}"
                    )
                if val < BLANK_VALUE:
                    raise InvalidGridException(
                        f"cell ({r_idx},{c_idx}) value {val} < {BLANK_VALUE}"
                    )
                if val > MAX_VALUE:
                    raise InvalidGridException(
                        f"cell ({r_idx},{c_idx}) value {val} > {MAX_VALUE}"
                    )
            frozen.append(tuple(row_list))
        return tuple(frozen)

    @staticmethod
    def _validate_uniqueness(rows: tuple[tuple[int, ...], ...]) -> None:
        seen: set[int] = set()
        for r_idx, row in enumerate(rows):
            for c_idx, val in enumerate(row):
                if val == BLANK_VALUE:
                    continue
                if val in seen:
                    raise InvalidGridException(
                        f"non-zero value {val} duplicated (found again at ({r_idx},{c_idx}))"
                    )
                seen.add(val)

    def value_at(self, position: Position) -> int:
        return self._rows[position.row][position.col]

    def with_value_at(self, position: Position, value: int) -> "Grid":
        if isinstance(value, bool) or not isinstance(value, int):
            raise InvalidGridException(f"value must be int, got {type(value).__name__}")
        if value < BLANK_VALUE or value > MAX_VALUE:
            raise InvalidGridException(f"value {value} out of range")
        new_rows: list[tuple[int, ...]] = []
        for r in range(GRID_SIZE):
            if r == position.row:
                row = list(self._rows[r])
                row[position.col] = value
                new_rows.append(tuple(row))
            else:
                new_rows.append(self._rows[r])
        new_grid = Grid(tuple(new_rows))
        Grid._validate_uniqueness(new_grid._rows)
        return new_grid

    def cells(self) -> tuple[Cell, ...]:
        return tuple(
            Cell(Position(r, c), self._rows[r][c])
            for r in range(GRID_SIZE)
            for c in range(GRID_SIZE)
        )

    def rows(self) -> tuple[tuple[int, ...], ...]:
        return self._rows

    def to_list(self) -> list[list[int]]:
        return [list(row) for row in self._rows]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Grid):
            return NotImplemented
        return self._rows == other._rows

    def __hash__(self) -> int:
        return hash(self._rows)

    def __repr__(self) -> str:  # pragma: no cover - debug only
        return f"Grid({self._rows!r})"
