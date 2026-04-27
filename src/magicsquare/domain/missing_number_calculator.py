"""MissingNumberCalculator — derives the two missing numbers via set complement.

Set complement (rather than sum-difference) is chosen for explicitness and
robustness against future generalization (e.g., more blanks).
"""
from __future__ import annotations

from magicsquare.domain.constants import (
    BLANK_VALUE,
    EXPECTED_BLANK_COUNT,
    GRID_SIZE,
    MAX_VALUE,
    MIN_VALUE,
)
from magicsquare.domain.exceptions import InvalidGridException
from magicsquare.domain.grid import Grid
from magicsquare.domain.missing_pair import MissingPair


class MissingNumberCalculator:
    def calculate(self, grid: Grid) -> MissingPair:
        used: set[int] = set()
        blank_count = 0
        rows = grid.rows()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                val = rows[r][c]
                if val == BLANK_VALUE:
                    blank_count += 1
                    continue
                if val in used:  # pragma: no cover - blocked by Grid uniqueness invariant
                    raise InvalidGridException(
                        f"non-zero value duplicated: {val}"
                    )
                if not (MIN_VALUE <= val <= MAX_VALUE):  # pragma: no cover - blocked by Grid range invariant
                    raise InvalidGridException(
                        f"value {val} outside [{MIN_VALUE},{MAX_VALUE}]"
                    )
                used.add(val)
        if blank_count != EXPECTED_BLANK_COUNT:
            raise InvalidGridException(
                f"expected exactly {EXPECTED_BLANK_COUNT} blanks, found {blank_count}"
            )
        full = set(range(MIN_VALUE, MAX_VALUE + 1))
        missing = sorted(full - used)
        if len(missing) != EXPECTED_BLANK_COUNT:  # pragma: no cover - implied by 14 unique values + 2 blanks
            raise InvalidGridException(
                f"missing-set size mismatch: expected {EXPECTED_BLANK_COUNT}, got {len(missing)}"
            )
        return MissingPair(small=missing[0], large=missing[1])
