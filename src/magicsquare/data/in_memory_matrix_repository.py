"""InMemoryMatrixRepository — process-local Adapter.

Defensive copies are achieved naturally because Grid is immutable, but we
still take a snapshot of the underlying tuple-of-tuples to defend against
hypothetical mutable subclasses.
"""
from __future__ import annotations

from magicsquare.data.exceptions import NotFoundException
from magicsquare.data.matrix_repository import MatrixRepository
from magicsquare.domain.grid import Grid


class InMemoryMatrixRepository(MatrixRepository):
    def __init__(self) -> None:
        self._store: dict[str, Grid] = {}

    def save(self, identifier: str, grid: Grid) -> None:
        key = self._validate_id(identifier)
        if not isinstance(grid, Grid):
            raise ValueError("grid must be a Grid instance")
        self._store[key] = Grid(grid.rows())

    def load(self, identifier: str) -> Grid:
        key = self._validate_id(identifier)
        if key not in self._store:
            raise NotFoundException(f"no grid stored for id {key!r}")
        return Grid(self._store[key].rows())

    def exists(self, identifier: str) -> bool:
        key = self._validate_id(identifier)
        return key in self._store

    def delete(self, identifier: str) -> None:
        key = self._validate_id(identifier)
        if key not in self._store:
            raise NotFoundException(f"no grid stored for id {key!r}")
        del self._store[key]
