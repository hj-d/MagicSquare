"""SolveMagicSquareUseCaseTest — happy path + delegation contract."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from magicsquare.application.solve_magic_square_use_case import SolveMagicSquareUseCase
from magicsquare.domain.blank_finder import BlankFinder
from magicsquare.domain.blanks import Blanks
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.missing_number_calculator import MissingNumberCalculator
from magicsquare.domain.missing_pair import MissingPair
from magicsquare.domain.placement import Placement
from magicsquare.domain.placement_resolver import PlacementResolver
from magicsquare.domain.position import Position
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


class TestSolveMagicSquareUseCaseHappyPath:
    def test_solves_durer_with_corner_blanks(self) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        usecase = SolveMagicSquareUseCase()
        placement = usecase.execute(grid)
        assert placement.first_position == Position(0, 0)
        assert placement.first_value == 16
        assert placement.second_position == Position(3, 3)
        assert placement.second_value == 1


class TestSolveMagicSquareUseCaseDelegation:
    def test_each_domain_service_is_called_exactly_once(self) -> None:
        finder = MagicMock(spec=BlankFinder)
        calc = MagicMock(spec=MissingNumberCalculator)
        resolver = MagicMock(spec=PlacementResolver)

        fake_blanks = Blanks(first=Position(0, 0), second=Position(3, 3))
        fake_missing = MissingPair(small=1, large=16)
        fake_placement = Placement(
            first_position=Position(0, 0),
            first_value=16,
            second_position=Position(3, 3),
            second_value=1,
        )
        finder.find.return_value = fake_blanks
        calc.calculate.return_value = fake_missing
        resolver.resolve.return_value = fake_placement

        grid = Grid.of(with_blanks(DURER_MAGIC, (0, 0), (3, 3)))
        usecase = SolveMagicSquareUseCase(
            blank_finder=finder, missing_calculator=calc, placement_resolver=resolver
        )

        result = usecase.execute(grid)
        assert result is fake_placement
        finder.find.assert_called_once_with(grid)
        calc.calculate.assert_called_once_with(grid)
        resolver.resolve.assert_called_once_with(grid, fake_blanks, fake_missing)

    def test_blank_finder_failure_propagates_and_skips_subsequent_services(self) -> None:
        finder = MagicMock(spec=BlankFinder)
        calc = MagicMock(spec=MissingNumberCalculator)
        resolver = MagicMock(spec=PlacementResolver)
        finder.find.side_effect = InvalidGridException("blanks != 2")

        grid = Grid.of(DURER_MAGIC)
        usecase = SolveMagicSquareUseCase(
            blank_finder=finder, missing_calculator=calc, placement_resolver=resolver
        )
        with pytest.raises(InvalidGridException):
            usecase.execute(grid)
        calc.calculate.assert_not_called()
        resolver.resolve.assert_not_called()
