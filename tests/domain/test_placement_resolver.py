"""PlacementResolverTest — PR-01..PR-06 (UC-D4 policy + INV-11, INV-12).

Note on PR-03: it is mathematically impossible for *both* arrangements to satisfy
the magic-square specification when the two missing values are distinct (any swap
shifts column sums by +/- (large-small)). The test instead asserts the determinism
guarantee that the same input always produces the same Placement.
"""
from __future__ import annotations

import pytest

from magicsquare.domain.blank_finder import BlankFinder
from magicsquare.domain.exceptions import UnsolvableException
from magicsquare.domain.grid import Grid
from magicsquare.domain.missing_number_calculator import MissingNumberCalculator
from magicsquare.domain.placement_resolver import PlacementResolver
from magicsquare.domain.position import Position
from tests._fixtures.known_grids import DURER_MAGIC, swap_cells, with_blanks


@pytest.fixture
def resolver() -> PlacementResolver:
    return PlacementResolver()


@pytest.fixture
def finder() -> BlankFinder:
    return BlankFinder()


@pytest.fixture
def calc() -> MissingNumberCalculator:
    return MissingNumberCalculator()


class TestPlacementResolverHappyPath:
    def test_PR_01_try1_wins_when_small_belongs_to_first_blank(
        self,
        resolver: PlacementResolver,
        finder: BlankFinder,
        calc: MissingNumberCalculator,
    ) -> None:
        # Blank (0,2)=2 (small) and (0,3)=13 (large). small=2 at first blank in row-major scan.
        matrix = with_blanks(DURER_MAGIC, (0, 2), (0, 3))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        missing = calc.calculate(grid)
        placement = resolver.resolve(grid, blanks, missing)

        assert placement.first_position == Position(0, 2)
        assert placement.first_value == missing.small  # = 2
        assert placement.second_position == Position(0, 3)
        assert placement.second_value == missing.large  # = 13

    def test_PR_02_try2_wins_when_large_belongs_to_first_blank(
        self,
        resolver: PlacementResolver,
        finder: BlankFinder,
        calc: MissingNumberCalculator,
    ) -> None:
        # Blank (0,0)=16 (large) and (0,1)=3 (small). small=3 at second blank.
        matrix = with_blanks(DURER_MAGIC, (0, 0), (0, 1))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        missing = calc.calculate(grid)
        placement = resolver.resolve(grid, blanks, missing)

        assert placement.first_position == Position(0, 0)
        assert placement.first_value == missing.large  # = 16
        assert placement.second_position == Position(0, 1)
        assert placement.second_value == missing.small  # = 3


class TestPlacementResolverFailure:
    def test_PR_04_neither_arrangement_yields_magic_square(
        self,
        resolver: PlacementResolver,
        finder: BlankFinder,
        calc: MissingNumberCalculator,
    ) -> None:
        # Pre-corrupt non-blank cells (swap 2<->11) so that no placement of 16,10 helps.
        corrupted = swap_cells(DURER_MAGIC, (0, 2), (1, 2))
        matrix = with_blanks(corrupted, (0, 0), (1, 1))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        missing = calc.calculate(grid)
        with pytest.raises(UnsolvableException):
            resolver.resolve(grid, blanks, missing)


class TestPlacementResolverPurityAndDeterminism:
    def test_PR_05_original_grid_not_mutated(
        self,
        resolver: PlacementResolver,
        finder: BlankFinder,
        calc: MissingNumberCalculator,
    ) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        snapshot = grid.to_list()
        blanks = finder.find(grid)
        missing = calc.calculate(grid)
        resolver.resolve(grid, blanks, missing)
        assert grid.to_list() == snapshot

    def test_PR_06_determinism_repeated_calls_yield_same_placement(
        self,
        resolver: PlacementResolver,
        finder: BlankFinder,
        calc: MissingNumberCalculator,
    ) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 2), (0, 3))
        grid = Grid.of(matrix)
        blanks = finder.find(grid)
        missing = calc.calculate(grid)
        placements = {resolver.resolve(grid, blanks, missing) for _ in range(50)}
        assert len(placements) == 1


class TestPlacementResolverPolicyDocumentation:
    def test_PR_03_when_both_arrangements_were_to_be_magic_try1_would_be_chosen(
        self, resolver: PlacementResolver
    ) -> None:
        # Mathematically impossible for distinct missing values; we encode the policy
        # by stubbing the specification to always return True and asserting that
        # try1 (small->first, large->second) is selected.
        from magicsquare.domain.blanks import Blanks
        from magicsquare.domain.missing_pair import MissingPair

        class AlwaysTrueSpec:
            def is_satisfied_by(self, _grid: Grid) -> bool:
                return True

        rsv = PlacementResolver(specification=AlwaysTrueSpec())  # type: ignore[arg-type]
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        grid = Grid.of(matrix)
        blanks = Blanks(first=Position(0, 0), second=Position(3, 3))
        missing = MissingPair(small=1, large=16)
        placement = rsv.resolve(grid, blanks, missing)
        assert placement.first_value == 1  # small went to first blank (try1)
        assert placement.second_value == 16
