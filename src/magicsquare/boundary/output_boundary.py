"""OutputBoundary — translates a domain Placement to int[6], 1-indexed coordinates."""
from __future__ import annotations

from magicsquare.boundary.error_codes import ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.domain.constants import MAX_VALUE, MIN_VALUE
from magicsquare.domain.placement import Placement


class OutputBoundary:
    def serialize(self, placement: object) -> list[int]:
        if not isinstance(placement, Placement):
            raise BoundaryException(ErrorCode.INTERNAL_001)

        try:
            r1 = placement.first_position.row + 1
            c1 = placement.first_position.col + 1
            n1 = placement.first_value
            r2 = placement.second_position.row + 1
            c2 = placement.second_position.col + 1
            n2 = placement.second_value
        except AttributeError as exc:  # pragma: no cover - defensive
            raise BoundaryException(ErrorCode.INTERNAL_001) from exc

        if not (MIN_VALUE <= n1 <= MAX_VALUE and MIN_VALUE <= n2 <= MAX_VALUE):
            raise BoundaryException(ErrorCode.INTERNAL_001)
        if n1 == n2:
            raise BoundaryException(ErrorCode.INTERNAL_001)

        return [r1, c1, n1, r2, c2, n2]
