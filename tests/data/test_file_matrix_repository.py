"""FileMatrixRepositoryTest — runs the Contract + File-specific failure modes (FILE-T01..05)."""
from __future__ import annotations

from pathlib import Path

import pytest

from magicsquare.data.exceptions import CorruptedDataException, NotFoundException
from magicsquare.data.file_matrix_repository import FileMatrixRepository
from magicsquare.data.matrix_repository import MatrixRepository
from tests.data.matrix_repository_contract import MatrixRepositoryContract


@pytest.fixture
def tmp_root(tmp_path: Path) -> Path:
    return tmp_path / "store"


class TestFileMatrixRepositoryContract(MatrixRepositoryContract):
    """Contract conformance for the file adapter."""

    @pytest.fixture(autouse=True)
    def _wire(self, tmp_root: Path) -> None:
        self._root = tmp_root

    def make_repo(self) -> MatrixRepository:
        return FileMatrixRepository(self._root)


class TestFileMatrixRepositorySpecific:
    def test_FILE_T01_load_nonexistent_path_raises_notfound(self, tmp_root: Path) -> None:
        repo = FileMatrixRepository(tmp_root)
        with pytest.raises(NotFoundException):
            repo.load("ghost")

    def test_FILE_T02_corrupted_json_raises(self, tmp_root: Path) -> None:
        tmp_root.mkdir(parents=True, exist_ok=True)
        (tmp_root / "broken.json").write_text("{ this is not json", encoding="utf-8")
        repo = FileMatrixRepository(tmp_root)
        with pytest.raises(CorruptedDataException):
            repo.load("broken")

    def test_FILE_T03_wrong_shape_raises_corrupted(self, tmp_root: Path) -> None:
        tmp_root.mkdir(parents=True, exist_ok=True)
        (tmp_root / "bad_shape.json").write_text("[[1,2,3],[4,5,6,7]]", encoding="utf-8")
        repo = FileMatrixRepository(tmp_root)
        with pytest.raises(CorruptedDataException):
            repo.load("bad_shape")

    def test_FILE_T04_value_out_of_range_raises_corrupted(self, tmp_root: Path) -> None:
        tmp_root.mkdir(parents=True, exist_ok=True)
        (tmp_root / "bad_value.json").write_text(
            "[[17,3,2,13],[5,10,11,8],[9,6,7,12],[4,15,14,1]]", encoding="utf-8"
        )
        repo = FileMatrixRepository(tmp_root)
        with pytest.raises(CorruptedDataException):
            repo.load("bad_value")

    def test_FILE_T05_save_creates_directory_if_missing(self, tmp_path: Path) -> None:
        nested = tmp_path / "nested" / "deep" / "store"
        repo = FileMatrixRepository(nested)
        from magicsquare.domain.grid import Grid
        from tests._fixtures.known_grids import DURER_MAGIC

        repo.save("g1", Grid.of(DURER_MAGIC))
        assert nested.exists()
        assert (nested / "g1.json").exists()
