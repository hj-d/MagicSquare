"""UI Track Tests (UX Contract) — TASK-013 ~ TASK-016 의 RED.

이 모듈은 PRD §11.5.3 UX Contract 어휘만 사용한다:
  - 보인다 (visible)
  - 활성화 (enabled)
  - 포함한다 (contains)

DT-01 (UI 트랙 독립성): 본 모듈은 ``magicsquare.domain`` /
``magicsquare.application`` 을 import 하지 않는다. UI 가 보는 것은 오직
``boundary`` 가 노출하는 ErrorCode/Exception 과 외부에서 주입된 solver 콜러블뿐.

테스트는 tkinter 가 설치되지 않은 환경(예: 일부 헤드리스 Linux CI)에서는
자동으로 skip 된다.
"""
from __future__ import annotations

from typing import Callable

import pytest

tk = pytest.importorskip("tkinter")

from magicsquare.boundary.error_codes import ERROR_MESSAGES, ErrorCode
from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.boundary.grid_ui import MagicSquareGridView


GRID_SIZE: int = 4
EXPECTED_INPUT_CELLS: int = GRID_SIZE * GRID_SIZE
EXPECTED_RESULT_CELLS: int = 6


SolverFn = Callable[[list[list[int]]], list[int]]


def _success_solver(_matrix: list[list[int]]) -> list[int]:
    """Stub solver — returns a fixed valid 6-int placement for happy-path tests."""
    return [1, 1, 16, 4, 4, 1]


def _failing_solver(code: ErrorCode) -> SolverFn:
    """Stub solver factory — always raises a BoundaryException with the given code."""

    def _raise(_matrix: list[list[int]]) -> list[int]:
        raise BoundaryException(code)

    return _raise


@pytest.fixture
def root() -> "tk.Tk":
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"tkinter display unavailable: {exc}")
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def view(root: "tk.Tk") -> MagicSquareGridView:
    return MagicSquareGridView(root, solver=_success_solver)


class TestGridIsVisible:
    """REQ-U1 — 4×4 입력 그리드가 보인다."""

    def test_GV_01_grid_view_with_16_input_cells_is_visible(
        self, root: "tk.Tk", view: MagicSquareGridView
    ) -> None:
        root.update_idletasks()
        assert len(view.input_cells) == EXPECTED_INPUT_CELLS
        for cell in view.input_cells:
            assert cell.winfo_manager() != "", (
                f"입력 셀이 geometry manager 에 등록되지 않음 → 보이지 않음: {cell}"
            )


class TestBlankInputIsEnabled:
    """REQ-U2 — 빈칸 입력이 활성화된다."""

    def test_GV_02_all_input_cells_are_enabled(
        self, view: MagicSquareGridView
    ) -> None:
        for cell in view.input_cells:
            assert str(cell.cget("state")) == "normal", (
                f"입력 셀이 비활성화 상태: {cell.cget('state')!r}"
            )


class TestResultPanelContainsSixCells:
    """REQ-U3 — 결과 영역이 6 셀을 포함한다."""

    def test_GV_03_result_panel_contains_six_cells(
        self, view: MagicSquareGridView
    ) -> None:
        assert len(view.result_cells) == EXPECTED_RESULT_CELLS

    def test_GV_04_result_cells_are_visible_after_solve(
        self, root: "tk.Tk", view: MagicSquareGridView
    ) -> None:
        view.invoke_solve()
        root.update_idletasks()
        rendered = [str(cell.cget("text")) for cell in view.result_cells]
        assert rendered == ["1", "1", "16", "4", "4", "1"]


class TestErrorBannerIsVisible:
    """REQ-U4 — 잘못된 입력 시 에러 배너가 보인다 + 메시지 동결."""

    def test_GV_05_error_banner_is_hidden_initially(
        self, view: MagicSquareGridView
    ) -> None:
        assert view.error_banner.winfo_manager() == "", (
            "초기 상태에서 에러 배너가 이미 보임 → REQ-U4 위반"
        )

    def test_GV_06_error_banner_is_visible_after_invalid_input(
        self, root: "tk.Tk"
    ) -> None:
        view = MagicSquareGridView(
            root, solver=_failing_solver(ErrorCode.SHAPE_001)
        )
        view.invoke_solve()
        root.update_idletasks()
        assert view.error_banner.winfo_manager() != "", (
            "유효하지 않은 입력에 대해 에러 배너가 보이지 않음"
        )

    def test_GV_07_error_banner_message_is_byte_for_byte_frozen(
        self, root: "tk.Tk"
    ) -> None:
        code = ErrorCode.BLANK_001
        view = MagicSquareGridView(root, solver=_failing_solver(code))
        view.invoke_solve()
        root.update_idletasks()
        assert view.error_message == ERROR_MESSAGES[code]
