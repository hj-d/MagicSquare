"""MatrixRepository — Port (abstract base class).

Adapter contract (REPO-1..REPO-5):
  REPO-1: save(id, x) directly followed by load(id) returns an equal Grid.
  REPO-2: save twice with same id => second wins.
  REPO-3: external mutation of the source object MUST NOT affect stored value.
  REPO-4: external mutation of the loaded object MUST NOT affect stored value.
  REPO-5: corrupted backing data => CorruptedDataException at load time.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from magicsquare.domain.grid import Grid


class MatrixRepository(ABC):
    @abstractmethod
    def save(self, identifier: str, grid: Grid) -> None: ...

    @abstractmethod
    def load(self, identifier: str) -> Grid: ...

    @abstractmethod
    def exists(self, identifier: str) -> bool: ...

    @abstractmethod
    def delete(self, identifier: str) -> None: ...

    @staticmethod
    def _validate_id(identifier: object) -> str:
        if not isinstance(identifier, str) or identifier == "":
            raise ValueError("identifier must be a non-empty string")
        return identifier
