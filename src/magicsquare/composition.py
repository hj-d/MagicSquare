"""Composition Root — the *only* place where layers are wired together.

Tests use this to demonstrate that swapping the Repository Adapter does NOT
require changes to UI or Domain code.
"""
from __future__ import annotations

from magicsquare.application.solve_magic_square_use_case import SolveMagicSquareUseCase
from magicsquare.boundary.error_codes import ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.boundary.input_boundary import InputBoundary
from magicsquare.boundary.output_boundary import OutputBoundary
from magicsquare.data.matrix_repository import MatrixRepository
from magicsquare.domain.exceptions import UnsolvableException


class MagicSquareApp:
    def __init__(
        self,
        repository: MatrixRepository | None = None,
        usecase: SolveMagicSquareUseCase | None = None,
        input_boundary: InputBoundary | None = None,
        output_boundary: OutputBoundary | None = None,
    ) -> None:
        self._repo = repository
        self._usecase = usecase or SolveMagicSquareUseCase()
        self._input = input_boundary or InputBoundary()
        self._output = output_boundary or OutputBoundary()

    def solve(self, matrix: object) -> list[int]:
        grid = self._input.parse(matrix)
        try:
            placement = self._usecase.execute(grid)
        except UnsolvableException as exc:
            raise BoundaryException(ErrorCode.UNSOLVABLE_001) from exc
        return self._output.serialize(placement)

    def solve_and_persist(self, identifier: str, matrix: object) -> list[int]:
        if self._repo is None:
            raise RuntimeError("repository not configured")
        grid = self._input.parse(matrix)
        self._repo.save(identifier, grid)
        try:
            placement = self._usecase.execute(grid)
        except UnsolvableException as exc:
            raise BoundaryException(ErrorCode.UNSOLVABLE_001) from exc
        return self._output.serialize(placement)

    def solve_from_storage(self, identifier: str) -> list[int]:
        if self._repo is None:
            raise RuntimeError("repository not configured")
        grid = self._repo.load(identifier)
        try:
            placement = self._usecase.execute(grid)
        except UnsolvableException as exc:
            raise BoundaryException(ErrorCode.UNSOLVABLE_001) from exc
        return self._output.serialize(placement)
