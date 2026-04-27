"""UseCaseDelegationTest — UD-01 .. UD-03 (boundary-side translation)."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from magicsquare.application.solve_magic_square_use_case import SolveMagicSquareUseCase
from magicsquare.boundary.error_codes import ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.boundary.input_boundary import InputBoundary
from magicsquare.boundary.output_boundary import OutputBoundary
from magicsquare.domain.exceptions import UnsolvableException
from magicsquare.domain.grid import Grid
from magicsquare.domain.placement import Placement
from magicsquare.domain.position import Position
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


class _Composer:
    """Tiny boundary -> usecase -> output composer used in this test only."""

    def __init__(self, usecase: SolveMagicSquareUseCase) -> None:
        self._input = InputBoundary()
        self._output = OutputBoundary()
        self._usecase = usecase

    def run(self, matrix: object) -> list[int]:
        grid = self._input.parse(matrix)
        try:
            placement = self._usecase.execute(grid)
        except UnsolvableException as exc:
            raise BoundaryException(ErrorCode.UNSOLVABLE_001) from exc
        return self._output.serialize(placement)


class TestUseCaseDelegation:
    def test_UD_01_valid_input_invokes_usecase_exactly_once(self) -> None:
        usecase = MagicMock(spec=SolveMagicSquareUseCase)
        usecase.execute.return_value = Placement(
            first_position=Position(0, 0),
            first_value=16,
            second_position=Position(3, 3),
            second_value=1,
        )
        composer = _Composer(usecase)
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        result = composer.run(matrix)
        assert result == [1, 1, 16, 4, 4, 1]
        usecase.execute.assert_called_once()
        (called_grid,) = usecase.execute.call_args.args
        assert isinstance(called_grid, Grid)

    def test_UD_02_validation_failure_does_not_invoke_usecase(self) -> None:
        usecase = MagicMock(spec=SolveMagicSquareUseCase)
        composer = _Composer(usecase)
        with pytest.raises(BoundaryException) as exc:
            composer.run(None)
        assert exc.value.code == ErrorCode.SHAPE_001
        usecase.execute.assert_not_called()

    def test_UD_03_domain_unsolvable_is_translated_to_e_unsolvable_001(self) -> None:
        usecase = MagicMock(spec=SolveMagicSquareUseCase)
        usecase.execute.side_effect = UnsolvableException("boom")
        composer = _Composer(usecase)
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        with pytest.raises(BoundaryException) as exc:
            composer.run(matrix)
        assert exc.value.code == ErrorCode.UNSOLVABLE_001
