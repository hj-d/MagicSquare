"""Boundary layer — input/output translation. Knows about external shape, not domain rules."""
from magicsquare.boundary.error_codes import ErrorCode, ERROR_MESSAGES
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.boundary.input_boundary import InputBoundary
from magicsquare.boundary.output_boundary import OutputBoundary

__all__ = [
    "ErrorCode",
    "ERROR_MESSAGES",
    "BoundaryException",
    "InputBoundary",
    "OutputBoundary",
]
