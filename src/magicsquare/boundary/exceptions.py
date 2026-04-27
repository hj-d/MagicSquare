"""Boundary exception — carries a fixed ErrorCode + exact message."""
from __future__ import annotations

from magicsquare.boundary.error_codes import ERROR_MESSAGES, ErrorCode


class BoundaryException(Exception):
    def __init__(self, code: ErrorCode) -> None:
        self.code = code
        self.message = ERROR_MESSAGES[code]
        super().__init__(f"{code.value}: {self.message}")
