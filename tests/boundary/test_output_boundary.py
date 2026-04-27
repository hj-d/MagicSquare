"""OutputBoundaryContractTest — OB-01 .. OB-06."""
from __future__ import annotations

import pytest

from magicsquare.boundary.error_codes import ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.boundary.output_boundary import OutputBoundary
from magicsquare.domain.placement import Placement
from magicsquare.domain.position import Position


@pytest.fixture
def boundary() -> OutputBoundary:
    return OutputBoundary()


class TestOutputSerialization:
    def test_OB_01_corner_placement_one_indexed(self, boundary: OutputBoundary) -> None:
        placement = Placement(
            first_position=Position(0, 0),
            first_value=1,
            second_position=Position(3, 3),
            second_value=16,
        )
        assert boundary.serialize(placement) == [1, 1, 1, 4, 4, 16]

    def test_OB_02_scan_order_preserved(self, boundary: OutputBoundary) -> None:
        placement = Placement(
            first_position=Position(0, 3),
            first_value=2,
            second_position=Position(1, 0),
            second_value=15,
        )
        assert boundary.serialize(placement) == [1, 4, 2, 2, 1, 15]

    def test_OB_03_result_length_is_six(self, boundary: OutputBoundary) -> None:
        placement = Placement(
            first_position=Position(0, 2),
            first_value=2,
            second_position=Position(0, 3),
            second_value=13,
        )
        assert len(boundary.serialize(placement)) == 6

    def test_OB_04_no_sorting_when_n1_greater_than_n2(self, boundary: OutputBoundary) -> None:
        placement = Placement(
            first_position=Position(0, 0),
            first_value=16,
            second_position=Position(0, 1),
            second_value=3,
        )
        result = boundary.serialize(placement)
        assert result[2] == 16
        assert result[5] == 3
        assert result[2] > result[5]


class TestOutputIntegrityViolations:
    def test_OB_05_non_placement_input_raises_internal(self, boundary: OutputBoundary) -> None:
        with pytest.raises(BoundaryException) as exc:
            boundary.serialize(None)
        assert exc.value.code == ErrorCode.INTERNAL_001

    def test_OB_06_value_outside_one_to_sixteen_raises_internal(
        self, boundary: OutputBoundary
    ) -> None:
        # Bypass dataclass validation by constructing directly with object.__setattr__
        placement = Placement(
            first_position=Position(0, 0),
            first_value=1,
            second_position=Position(3, 3),
            second_value=16,
        )
        object.__setattr__(placement, "first_value", 99)
        with pytest.raises(BoundaryException) as exc:
            boundary.serialize(placement)
        assert exc.value.code == ErrorCode.INTERNAL_001
