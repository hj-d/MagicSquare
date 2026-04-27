"""Data layer exceptions."""


class NotFoundException(Exception):
    """Requested id does not exist in the repository."""


class CorruptedDataException(Exception):
    """Stored data could not be parsed or violates Grid invariants."""
