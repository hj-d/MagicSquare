"""SolveMagicSquareUseCase — orchestrates domain services to resolve a Placement.

It owns NO domain logic itself. Every rule is delegated to domain services.
"""
from __future__ import annotations

from magicsquare.domain.blank_finder import BlankFinder
from magicsquare.domain.grid import Grid
from magicsquare.domain.magic_square_specification import MagicSquareSpecification
from magicsquare.domain.missing_number_calculator import MissingNumberCalculator
from magicsquare.domain.placement import Placement
from magicsquare.domain.placement_resolver import PlacementResolver


class SolveMagicSquareUseCase:
    def __init__(
        self,
        blank_finder: BlankFinder | None = None,
        missing_calculator: MissingNumberCalculator | None = None,
        placement_resolver: PlacementResolver | None = None,
    ) -> None:
        self._blank_finder = blank_finder or BlankFinder()
        self._missing_calculator = missing_calculator or MissingNumberCalculator()
        self._resolver = placement_resolver or PlacementResolver(MagicSquareSpecification())

    def execute(self, grid: Grid) -> Placement:
        blanks = self._blank_finder.find(grid)
        missing = self._missing_calculator.calculate(grid)
        return self._resolver.resolve(grid, blanks, missing)
