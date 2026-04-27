"""PlacementResolver — decides which value goes to which blank.

Policy (UC-D4):
  1. Try1: first_blank <- small,  second_blank <- large
  2. Try2: first_blank <- large,  second_blank <- small
  3. Neither -> UnsolvableException

Try1 wins ties (mathematically vacuous for distinct missing values, but
enforced for determinism — INV-11).
"""
from __future__ import annotations

from magicsquare.domain.blanks import Blanks
from magicsquare.domain.exceptions import UnsolvableException
from magicsquare.domain.grid import Grid
from magicsquare.domain.magic_square_specification import MagicSquareSpecification
from magicsquare.domain.missing_pair import MissingPair
from magicsquare.domain.placement import Placement


class PlacementResolver:
    def __init__(self, specification: MagicSquareSpecification | None = None) -> None:
        self._spec = specification or MagicSquareSpecification()

    def resolve(self, grid: Grid, blanks: Blanks, missing: MissingPair) -> Placement:
        try1 = grid.with_value_at(blanks.first, missing.small).with_value_at(
            blanks.second, missing.large
        )
        if self._spec.is_satisfied_by(try1):
            return Placement(
                first_position=blanks.first,
                first_value=missing.small,
                second_position=blanks.second,
                second_value=missing.large,
            )

        try2 = grid.with_value_at(blanks.first, missing.large).with_value_at(
            blanks.second, missing.small
        )
        if self._spec.is_satisfied_by(try2):
            return Placement(
                first_position=blanks.first,
                first_value=missing.large,
                second_position=blanks.second,
                second_value=missing.small,
            )

        raise UnsolvableException(
            "no valid magic square placement exists for the given input"
        )
