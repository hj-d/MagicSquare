"""Boundary — tkinter 기반 4x4 입력 그리드 + 결과/에러 영역.

UX Contract 책임 (PRD §11.5.3, REQ-U1 ~ REQ-U4):
  - 16 개 입력 셀이 **보인다**.
  - 모든 입력 셀이 **활성화**되어 사용자가 숫자를 입력할 수 있다.
  - 결과 영역이 정확히 6 셀을 **포함한다** (`[r1, c1, n1, r2, c2, n2]`).
  - 잘못된 입력 시 에러 배너가 **보인다** + 메시지는 ``ERROR_MESSAGES`` 와 동일.

DT-01 (UI 트랙 독립성):
  본 모듈은 ``magicsquare.domain`` / ``magicsquare.application`` 을
  *직접* import 하지 않는다. 검증·해결 로직은 외부에서 주입되는 ``solver``
  콜러블이 담당한다 (composition root 가 wiring).
"""
from __future__ import annotations

import tkinter as tk
from typing import Callable, Final

from magicsquare.boundary.exceptions import BoundaryException


GRID_SIZE: Final[int] = 4
INPUT_CELL_COUNT: Final[int] = GRID_SIZE * GRID_SIZE
RESULT_CELL_COUNT: Final[int] = 6
INPUT_CELL_WIDTH: Final[int] = 4
RESULT_CELL_WIDTH: Final[int] = 4
BLANK_TEXT: Final[str] = ""
ERROR_FOREGROUND: Final[str] = "red"
SOLVE_BUTTON_TEXT: Final[str] = "Solve"


SolverFn = Callable[[list[list[int]]], list[int]]


class MagicSquareGridView:
    """4x4 입력 그리드 + 결과 패널 + 에러 배너를 제공하는 tkinter 뷰.

    Args:
        master: 부모 위젯 (보통 `tk.Tk` 또는 `tk.Frame`).
        solver: ``list[list[int]]`` 행렬을 받아 길이 6 의 ``list[int]`` 를
            반환하는 콜러블. 잘못된 입력에 대해서는
            :class:`BoundaryException` 을 발생시킬 수 있다.
    """

    def __init__(self, master: tk.Misc, solver: SolverFn) -> None:
        self._master = master
        self._solver = solver

        self._input_frame = tk.Frame(master)
        self._input_frame.grid(row=0, column=0, padx=4, pady=4)
        self._input_cells: list[tk.Entry] = []
        for index in range(INPUT_CELL_COUNT):
            row, col = divmod(index, GRID_SIZE)
            entry = tk.Entry(
                self._input_frame,
                width=INPUT_CELL_WIDTH,
                justify="center",
            )
            entry.grid(row=row, column=col, padx=2, pady=2)
            self._input_cells.append(entry)

        self._solve_button = tk.Button(
            master, text=SOLVE_BUTTON_TEXT, command=self.invoke_solve
        )
        self._solve_button.grid(row=1, column=0, pady=(2, 4))

        self._result_frame = tk.Frame(master)
        self._result_frame.grid(row=2, column=0, padx=4, pady=4)
        self._result_cells: list[tk.Label] = []
        for index in range(RESULT_CELL_COUNT):
            label = tk.Label(
                self._result_frame,
                width=RESULT_CELL_WIDTH,
                relief="ridge",
                text=BLANK_TEXT,
            )
            label.grid(row=0, column=index, padx=2)
            self._result_cells.append(label)

        self._error_text = tk.StringVar(master=master, value=BLANK_TEXT)
        self._error_banner = tk.Label(
            master,
            textvariable=self._error_text,
            fg=ERROR_FOREGROUND,
        )
        self._error_banner.grid(row=3, column=0, pady=(2, 4))
        self._error_banner.grid_remove()

    @property
    def input_cells(self) -> list[tk.Entry]:
        """4x4 입력 그리드의 16 개 ``tk.Entry`` 를 행 우선 순서로 반환."""
        return list(self._input_cells)

    @property
    def result_cells(self) -> list[tk.Label]:
        """결과 영역의 6 개 ``tk.Label`` 을 좌→우 순서로 반환."""
        return list(self._result_cells)

    @property
    def error_banner(self) -> tk.Label:
        """에러 메시지 배너 위젯."""
        return self._error_banner

    @property
    def error_message(self) -> str:
        """현재 배너에 표시 중인 메시지 (보이지 않는 상태일 땐 빈 문자열)."""
        return self._error_text.get()

    def set_input(self, matrix: list[list[int]]) -> None:
        """입력 그리드를 주어진 행렬로 채운다 (테스트/데모 보조 용도)."""
        for index, entry in enumerate(self._input_cells):
            row, col = divmod(index, GRID_SIZE)
            entry.delete(0, tk.END)
            entry.insert(0, str(matrix[row][col]))

    def invoke_solve(self) -> None:
        """Solve 버튼이 눌렸을 때와 동일한 동작을 수행한다."""
        try:
            placement = self._solver(self._read_matrix())
        except BoundaryException as exc:
            self._show_error(exc.message)
            return
        self._show_result(placement)

    def _read_matrix(self) -> list[list[int]]:
        matrix: list[list[int]] = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        for index, entry in enumerate(self._input_cells):
            row, col = divmod(index, GRID_SIZE)
            text = entry.get().strip()
            matrix[row][col] = int(text) if text else 0
        return matrix

    def _show_result(self, placement: list[int]) -> None:
        self._error_text.set(BLANK_TEXT)
        self._error_banner.grid_remove()
        for cell, value in zip(self._result_cells, placement):
            cell.config(text=str(value))

    def _show_error(self, message: str) -> None:
        for cell in self._result_cells:
            cell.config(text=BLANK_TEXT)
        self._error_text.set(message)
        self._error_banner.grid()
