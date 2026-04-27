"""Data layer — storage Port + Adapters. Knows about the domain Grid only."""
from magicsquare.data.exceptions import CorruptedDataException, NotFoundException
from magicsquare.data.matrix_repository import MatrixRepository
from magicsquare.data.in_memory_matrix_repository import InMemoryMatrixRepository
from magicsquare.data.file_matrix_repository import FileMatrixRepository

__all__ = [
    "CorruptedDataException",
    "NotFoundException",
    "MatrixRepository",
    "InMemoryMatrixRepository",
    "FileMatrixRepository",
]
