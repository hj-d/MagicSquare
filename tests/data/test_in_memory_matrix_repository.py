"""InMemoryMatrixRepositoryTest — runs the full Repository Contract."""
from __future__ import annotations

from magicsquare.data.in_memory_matrix_repository import InMemoryMatrixRepository
from magicsquare.data.matrix_repository import MatrixRepository
from tests.data.matrix_repository_contract import MatrixRepositoryContract


class TestInMemoryMatrixRepository(MatrixRepositoryContract):
    def make_repo(self) -> MatrixRepository:
        return InMemoryMatrixRepository()
