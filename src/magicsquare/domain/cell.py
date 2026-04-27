"""Cell value object: a (Position, value) pair."""
from __future__ import annotations

from dataclasses import dataclass

from magicsquare.domain.position import Position


@dataclass(frozen=True, slots=True)
class Cell:
    position: Position
    value: int
