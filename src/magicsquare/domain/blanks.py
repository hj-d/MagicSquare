"""Blanks value object — exactly two Positions in row-major scan order."""
from __future__ import annotations

from dataclasses import dataclass

from magicsquare.domain.constants import EXPECTED_BLANK_COUNT
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.position import Position


@dataclass(frozen=True, slots=True)
class Blanks:
    first: Position
    second: Position

    def __post_init__(self) -> None:
        if self.first == self.second:
            raise InvalidGridException("two blanks must be distinct positions")

    def as_tuple(self) -> tuple[Position, Position]:
        return (self.first, self.second)

    @staticmethod
    def expected_count() -> int:
        return EXPECTED_BLANK_COUNT
