"""Domain exceptions — raised only by domain rule violations."""


class InvalidGridException(Exception):
    """Domain precondition violated (shape, value range, blank count, duplicates, etc.)."""


class UnsolvableException(Exception):
    """Neither placement attempt yields a valid magic square."""
