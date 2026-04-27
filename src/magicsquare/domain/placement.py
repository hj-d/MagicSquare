"""Placement value object — the resolved (Position, value) pairs for the two blanks."""
from __future__ import annotations

from dataclasses import dataclass

from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.position import Position


@dataclass(frozen=True, slots=True)
class Placement:
    first_position: Position
    first_value: int
    second_position: Position
    second_value: int

    def __post_init__(self) -> None:
        if self.first_position == self.second_position:
            raise InvalidGridException("placement positions must be distinct")
        if self.first_value == self.second_value:
            raise InvalidGridException("placement values must be distinct")
