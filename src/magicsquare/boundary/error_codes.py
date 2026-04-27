"""Frozen error codes and exact-match messages (Section 2.4 of the design doc)."""
from __future__ import annotations

from enum import Enum


class ErrorCode(str, Enum):
    SHAPE_001 = "E-SHAPE-001"
    SHAPE_002 = "E-SHAPE-002"
    VALUE_001 = "E-VALUE-001"
    VALUE_002 = "E-VALUE-002"
    BLANK_001 = "E-BLANK-001"
    BLANK_002 = "E-BLANK-002"
    DUP_001 = "E-DUP-001"
    UNSOLVABLE_001 = "E-UNSOLVABLE-001"
    INTERNAL_001 = "E-INTERNAL-001"


ERROR_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.SHAPE_001: "Input matrix must be a 4x4 array.",
    ErrorCode.SHAPE_002: "Each row of the input matrix must have exactly 4 columns.",
    ErrorCode.VALUE_001: "Cell values must be greater than or equal to 0.",
    ErrorCode.VALUE_002: "Cell values must be less than or equal to 16.",
    ErrorCode.BLANK_001: "Input matrix must contain exactly 2 blank cells (value 0).",
    ErrorCode.BLANK_002: "Input matrix must contain exactly 2 blank cells (value 0).",
    ErrorCode.DUP_001: "Non-zero values must not be duplicated.",
    ErrorCode.UNSOLVABLE_001: "No valid magic square placement exists for the given input.",
    ErrorCode.INTERNAL_001: "Internal integrity violation: domain returned an invalid placement.",
}
