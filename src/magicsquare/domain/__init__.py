"""Domain layer — pure rules and invariants. No outward dependencies."""
from magicsquare.domain.constants import GRID_SIZE, MAGIC_CONSTANT, TOTAL_SUM
from magicsquare.domain.exceptions import InvalidGridException, UnsolvableException
from magicsquare.domain.position import Position
from magicsquare.domain.cell import Cell
from magicsquare.domain.grid import Grid
from magicsquare.domain.blanks import Blanks
from magicsquare.domain.missing_pair import MissingPair
from magicsquare.domain.placement import Placement
from magicsquare.domain.blank_finder import BlankFinder
from magicsquare.domain.missing_number_calculator import MissingNumberCalculator
from magicsquare.domain.magic_square_specification import MagicSquareSpecification
from magicsquare.domain.placement_resolver import PlacementResolver

__all__ = [
    "GRID_SIZE",
    "MAGIC_CONSTANT",
    "TOTAL_SUM",
    "InvalidGridException",
    "UnsolvableException",
    "Position",
    "Cell",
    "Grid",
    "Blanks",
    "MissingPair",
    "Placement",
    "BlankFinder",
    "MissingNumberCalculator",
    "MagicSquareSpecification",
    "PlacementResolver",
]
