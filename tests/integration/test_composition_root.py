"""Composition root edge cases — guard rails when no repository is configured."""
from __future__ import annotations

import pytest

from magicsquare.composition import MagicSquareApp
from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


pytestmark = pytest.mark.integration


class TestRepositoryGuard:
    def test_solve_and_persist_without_repo_raises(self) -> None:
        app = MagicSquareApp()
        with pytest.raises(RuntimeError):
            app.solve_and_persist("x", with_blanks(DURER_MAGIC, (0, 0), (3, 3)))

    def test_solve_from_storage_without_repo_raises(self) -> None:
        app = MagicSquareApp()
        with pytest.raises(RuntimeError):
            app.solve_from_storage("x")
