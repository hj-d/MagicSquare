"""Domain-wide constants. Single source of truth for magic numbers (literally)."""
from typing import Final

GRID_SIZE: Final[int] = 4
TOTAL_SUM: Final[int] = sum(range(1, GRID_SIZE * GRID_SIZE + 1))
MAGIC_CONSTANT: Final[int] = TOTAL_SUM // GRID_SIZE
MIN_VALUE: Final[int] = 1
MAX_VALUE: Final[int] = GRID_SIZE * GRID_SIZE
BLANK_VALUE: Final[int] = 0
EXPECTED_BLANK_COUNT: Final[int] = 2
