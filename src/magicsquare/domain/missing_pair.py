"""MissingPair value object: two missing numbers, ordered (small, large), small < large."""
from __future__ import annotations

from dataclasses import dataclass

from magicsquare.domain.constants import MAX_VALUE, MIN_VALUE
from magicsquare.domain.exceptions import InvalidGridException


@dataclass(frozen=True, slots=True)
class MissingPair:
    small: int
    large: int

    def __post_init__(self) -> None:
        for label, val in (("small", self.small), ("large", self.large)):
            if isinstance(val, bool) or not isinstance(val, int):
                raise InvalidGridException(f"{label} must be int")
            if not (MIN_VALUE <= val <= MAX_VALUE):
                raise InvalidGridException(
                    f"{label} must be in [{MIN_VALUE},{MAX_VALUE}], got {val}"
                )
        if self.small >= self.large:
            raise InvalidGridException(
                f"small ({self.small}) must be strictly less than large ({self.large})"
            )
