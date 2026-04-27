"""InputBoundary — validates an external matrix and translates to a domain Grid.

Validation order (deterministic, top-to-bottom):
  E-SHAPE-001 -> E-SHAPE-002 -> E-VALUE-001 -> E-VALUE-002
  -> E-BLANK-001 -> E-BLANK-002 -> E-DUP-001
On the first violation, raises BoundaryException with that exact code.
"""
from __future__ import annotations

from magicsquare.boundary.error_codes import ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.domain.constants import (
    BLANK_VALUE,
    EXPECTED_BLANK_COUNT,
    GRID_SIZE,
    MAX_VALUE,
)
from magicsquare.domain.grid import Grid


class InputBoundary:
    def parse(self, matrix: object) -> Grid:
        if matrix is None or not isinstance(matrix, list) or len(matrix) != GRID_SIZE:
            raise BoundaryException(ErrorCode.SHAPE_001)

        for row in matrix:
            if not isinstance(row, list) or len(row) != GRID_SIZE:
                raise BoundaryException(ErrorCode.SHAPE_002)

        for row in matrix:
            for val in row:
                if isinstance(val, bool) or not isinstance(val, int):
                    raise BoundaryException(ErrorCode.VALUE_001)
                if val < BLANK_VALUE:
                    raise BoundaryException(ErrorCode.VALUE_001)

        for row in matrix:
            for val in row:
                if val > MAX_VALUE:
                    raise BoundaryException(ErrorCode.VALUE_002)

        blank_count = sum(1 for row in matrix for val in row if val == BLANK_VALUE)
        if blank_count < EXPECTED_BLANK_COUNT:
            raise BoundaryException(ErrorCode.BLANK_001)
        if blank_count > EXPECTED_BLANK_COUNT:
            raise BoundaryException(ErrorCode.BLANK_002)

        seen: set[int] = set()
        for row in matrix:
            for val in row:
                if val == BLANK_VALUE:
                    continue
                if val in seen:
                    raise BoundaryException(ErrorCode.DUP_001)
                seen.add(val)

        return Grid.of(matrix)
