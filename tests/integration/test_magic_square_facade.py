"""Logic Track Tests — `magicsquare.magic_square` Facade.

`magic_square.py` 는 학습용 진입점으로, composition root 의 `MagicSquareApp`
을 *그대로* 재export 한다. 본 테스트는 두 가지를 보장한다:

1. `from magicsquare.magic_square import MagicSquareApp` 이 가능하다 → **포함한다**.
2. 그 `MagicSquareApp.solve` 가 유효 입력에서 길이 6 의 int 리스트를 **반환한다**.
"""
from __future__ import annotations

import importlib

import pytest

from tests._fixtures.known_grids import DURER_MAGIC, with_blanks


pytestmark = pytest.mark.integration


@pytest.fixture
def facade_module() -> object:
    return importlib.import_module("magicsquare.magic_square")


class TestFacadeReexportsMagicSquareApp:
    def test_FAC_01_module_exposes_magic_square_app(
        self, facade_module: object
    ) -> None:
        assert hasattr(facade_module, "MagicSquareApp"), (
            "magicsquare.magic_square 가 MagicSquareApp 을 포함하지 않음"
        )

    def test_FAC_02_app_is_identical_to_composition_root_class(
        self, facade_module: object
    ) -> None:
        from magicsquare.composition import MagicSquareApp as ComposedApp

        assert getattr(facade_module, "MagicSquareApp") is ComposedApp


class TestFacadeSolveReturnsSixIntList:
    def test_FAC_03_solve_returns_int_list_of_length_six(
        self, facade_module: object
    ) -> None:
        app_cls = getattr(facade_module, "MagicSquareApp")
        app = app_cls()
        matrix = with_blanks(DURER_MAGIC, (0, 0), (3, 3))
        result = app.solve(matrix)
        assert isinstance(result, list)
        assert len(result) == 6
        assert all(isinstance(x, int) for x in result)
