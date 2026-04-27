"""FileMatrixRepository — JSON-on-disk Adapter (one file per id).

File layout: <root_dir>/<identifier>.json
File contents: a JSON array of 4 arrays of 4 integers.
"""
from __future__ import annotations

import json
from pathlib import Path

from magicsquare.data.exceptions import CorruptedDataException, NotFoundException
from magicsquare.data.matrix_repository import MatrixRepository
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid


class FileMatrixRepository(MatrixRepository):
    def __init__(self, root_dir: Path | str) -> None:
        self._root = Path(root_dir)

    def _path_for(self, identifier: str) -> Path:
        return self._root / f"{identifier}.json"

    def save(self, identifier: str, grid: Grid) -> None:
        key = self._validate_id(identifier)
        if not isinstance(grid, Grid):
            raise ValueError("grid must be a Grid instance")
        self._root.mkdir(parents=True, exist_ok=True)
        path = self._path_for(key)
        path.write_text(json.dumps(grid.to_list()), encoding="utf-8")

    def load(self, identifier: str) -> Grid:
        key = self._validate_id(identifier)
        path = self._path_for(key)
        if not path.exists():
            raise NotFoundException(f"no file at {path}")
        try:
            raw = path.read_text(encoding="utf-8")
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise CorruptedDataException(f"invalid JSON at {path}: {exc}") from exc
        try:
            return Grid.of(data)
        except InvalidGridException as exc:
            raise CorruptedDataException(f"invalid grid at {path}: {exc}") from exc

    def exists(self, identifier: str) -> bool:
        key = self._validate_id(identifier)
        return self._path_for(key).exists()

    def delete(self, identifier: str) -> None:
        key = self._validate_id(identifier)
        path = self._path_for(key)
        if not path.exists():
            raise NotFoundException(f"no file at {path}")
        path.unlink()
