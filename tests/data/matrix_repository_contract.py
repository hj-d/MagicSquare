"""Repository Contract — REPO-T01 .. REPO-T09.

Every Adapter MUST pass this entire suite. Subclass `MatrixRepositoryContract`
and implement `make_repo()` to plug in your Adapter.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

import pytest

from magicsquare.data.exceptions import NotFoundException
from magicsquare.data.matrix_repository import MatrixRepository
from magicsquare.domain.grid import Grid
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


@pytest.mark.contract
class MatrixRepositoryContract(ABC):
    @abstractmethod
    def make_repo(self) -> MatrixRepository: ...

    @pytest.fixture
    def repo(self) -> MatrixRepository:
        return self.make_repo()

    @pytest.fixture
    def grid(self) -> Grid:
        return Grid.of(with_blanks(DURER_MAGIC, (0, 0), (3, 3)))

    def test_REPO_T01_save_then_load_round_trip(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        repo.save("g1", grid)
        loaded = repo.load("g1")
        assert loaded == grid

    def test_REPO_T02_exists_before_and_after_save(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        assert repo.exists("g1") is False
        repo.save("g1", grid)
        assert repo.exists("g1") is True

    def test_REPO_T03_overwrite_returns_latest(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        first = grid
        second = Grid.of(DURER_MAGIC)  # different value: no blanks
        repo.save("g1", first)
        repo.save("g1", second)
        assert repo.load("g1") == second

    def test_REPO_T04_external_mutation_of_source_does_not_affect_storage(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        repo.save("g1", grid)
        # Grid is immutable; mutating .rows() is impossible. We instead create
        # a new Grid and assert that the previously stored Grid is unchanged.
        repo.save("g2", Grid.of(DURER_MAGIC))
        assert repo.load("g1") == grid

    def test_REPO_T05_external_mutation_of_loaded_does_not_affect_storage(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        repo.save("g1", grid)
        loaded = repo.load("g1")
        assert loaded == grid
        # Even attempting to mutate via to_list() returns a fresh list-of-lists.
        leaked = loaded.to_list()
        leaked[0][0] = 99
        # Storage must remain intact.
        assert repo.load("g1") == grid

    def test_REPO_T06_load_nonexistent_id_raises(self, repo: MatrixRepository) -> None:
        with pytest.raises(NotFoundException):
            repo.load("missing")

    def test_REPO_T07_save_with_none_id_raises(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        with pytest.raises(ValueError):
            repo.save(None, grid)  # type: ignore[arg-type]

    def test_REPO_T08_save_with_empty_id_raises(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        with pytest.raises(ValueError):
            repo.save("", grid)

    def test_REPO_T09_delete_then_load_raises(
        self, repo: MatrixRepository, grid: Grid
    ) -> None:
        repo.save("g1", grid)
        repo.delete("g1")
        with pytest.raises(NotFoundException):
            repo.load("g1")
        with pytest.raises(NotFoundException):
            repo.delete("g1")
