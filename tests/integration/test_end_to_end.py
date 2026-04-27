"""Integration tests — INT-OK, INT-FAIL, INT-SWAP.

Proves end-to-end determinism *and* Adapter swap-without-change."""
from __future__ import annotations

from pathlib import Path

import pytest

from magicsquare.boundary.error_codes import ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.composition import MagicSquareApp
from magicsquare.data.file_matrix_repository import FileMatrixRepository
from magicsquare.data.in_memory_matrix_repository import InMemoryMatrixRepository
from tests._fixtures.known_grids import DURER_MAGIC, swap_cells, with_blanks


pytestmark = pytest.mark.integration


@pytest.fixture
def app() -> MagicSquareApp:
    return MagicSquareApp(repository=InMemoryMatrixRepository())


# -------- INT-OK --------

class TestSuccessScenarios:
    def test_INT_OK_1_try1_wins_small_to_first_blank(self, app: MagicSquareApp) -> None:
        # Blank (0,2)=2 (small) and (0,3)=13 (large): small belongs to first blank.
        matrix = with_blanks(DURER_MAGIC, (0, 2), (0, 3))
        assert app.solve(matrix) == [1, 3, 2, 1, 4, 13]

    def test_INT_OK_2_try2_wins_large_to_first_blank(self, app: MagicSquareApp) -> None:
        # Blank (0,0)=16 (large) and (0,1)=3 (small): large belongs to first blank.
        matrix = with_blanks(DURER_MAGIC, (0, 0), (0, 1))
        assert app.solve(matrix) == [1, 1, 16, 1, 2, 3]

    def test_INT_OK_3_repository_round_trip(self, app: MagicSquareApp) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        first = app.solve_and_persist("case-1", matrix)
        second = app.solve_from_storage("case-1")
        assert first == second == [1, 1, 16, 4, 4, 1]


# -------- INT-FAIL --------

class TestFailureScenarios:
    def test_INT_FAIL_1_five_rows(self, app: MagicSquareApp) -> None:
        with pytest.raises(BoundaryException) as exc:
            app.solve([[0, 0, 0, 0]] * 5)
        assert exc.value.code == ErrorCode.SHAPE_001
        assert exc.value.message == "Input matrix must be a 4x4 array."

    def test_INT_FAIL_2_only_one_blank(self, app: MagicSquareApp) -> None:
        matrix = with_blanks(DURER_MAGIC, (0, 0))
        with pytest.raises(BoundaryException) as exc:
            app.solve(matrix)
        assert exc.value.code == ErrorCode.BLANK_001
        assert (
            exc.value.message
            == "Input matrix must contain exactly 2 blank cells (value 0)."
        )

    def test_INT_FAIL_3_duplicate_nonzero(self, app: MagicSquareApp) -> None:
        matrix = [
            [0, 3, 5, 13],
            [5, 10, 11, 8],
            [9, 6, 7, 12],
            [4, 15, 14, 0],
        ]
        with pytest.raises(BoundaryException) as exc:
            app.solve(matrix)
        assert exc.value.code == ErrorCode.DUP_001
        assert exc.value.message == "Non-zero values must not be duplicated."

    def test_INT_FAIL_4_unsolvable_propagates_as_e_unsolvable_001(
        self, app: MagicSquareApp
    ) -> None:
        corrupted = swap_cells(DURER_MAGIC, (0, 2), (1, 2))
        matrix = with_blanks(corrupted, (0, 0), (1, 1))
        with pytest.raises(BoundaryException) as exc:
            app.solve(matrix)
        assert exc.value.code == ErrorCode.UNSOLVABLE_001

    def test_INT_FAIL_5_repository_missing_id(self, app: MagicSquareApp) -> None:
        from magicsquare.data.exceptions import NotFoundException

        with pytest.raises(NotFoundException):
            app.solve_from_storage("never-saved")


# -------- INT-SWAP --------

class TestSwapAdapter:
    @pytest.fixture
    def matrix(self) -> list[list[int]]:
        return with_blanks(DURER_MAGIC, (0, 0), (3, 3))

    def test_INT_SWAP_1_in_memory_works(self, matrix: list[list[int]]) -> None:
        app = MagicSquareApp(repository=InMemoryMatrixRepository())
        result_a = app.solve_and_persist("k", matrix)
        result_b = app.solve_from_storage("k")
        assert result_a == result_b == [1, 1, 16, 4, 4, 1]

    def test_INT_SWAP_2_file_adapter_passes_same_test_unchanged(
        self, tmp_path: Path, matrix: list[list[int]]
    ) -> None:
        app = MagicSquareApp(repository=FileMatrixRepository(tmp_path / "store"))
        result_a = app.solve_and_persist("k", matrix)
        result_b = app.solve_from_storage("k")
        assert result_a == result_b == [1, 1, 16, 4, 4, 1]
