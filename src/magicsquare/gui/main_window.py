"""PyQt6 메인 윈도우 — 4x4 입력 그리드 + Solve 버튼 + 결과/에러 패널.

Screen 레이어 설계 원칙
-----------------------
- ``magicsquare.domain`` / ``magicsquare.application`` 을 직접 import 하지 않는다 (DT-01).
- 비즈니스 규칙은 외부에서 주입된 ``solver`` 콜러블이 책임진다.
- 매직 넘버는 모두 모듈 상수로 노출 (PRD §11.5.5 어휘 규율과 호환).
- `MATRIX_SIZE` 는 단일 진실원천. Screen·Boundary·Domain 이 동일 정수를 공유한다.

solver 계약
-----------
``solver(matrix: list[list[int]]) -> list[int]`` —
유효 입력에 대해 길이 6 의 정수 리스트 ``[r1, c1, n1, r2, c2, n2]`` 를 반환한다.
잘못된 입력은 :class:`magicsquare.boundary.exceptions.BoundaryException` 을 발생시킨다.
"""
from __future__ import annotations

from typing import Callable, Final

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from magicsquare.boundary.exceptions import BoundaryException


MATRIX_SIZE: Final[int] = 4
INPUT_CELL_COUNT: Final[int] = MATRIX_SIZE * MATRIX_SIZE
RESULT_LENGTH: Final[int] = 6
MIN_CELL_VALUE: Final[int] = 0
MAX_CELL_VALUE: Final[int] = 16
WINDOW_TITLE: Final[str] = "Magic Square 4x4 Solver"
SOLVE_BUTTON_TEXT: Final[str] = "풀기"
RESULT_LABEL_PREFIX: Final[str] = "결과: "
RESULT_LABEL_EMPTY: Final[str] = RESULT_LABEL_PREFIX + "—"
ERROR_DIALOG_TITLE: Final[str] = "입력 오류"


SolverFn = Callable[[list[list[int]]], list[int]]


class MagicSquareMainWindow(QMainWindow):
    """4x4 입력 그리드 + Solve + 결과 라벨 + 에러 다이얼로그."""

    def __init__(self, solver: SolverFn) -> None:
        super().__init__()
        self._solver = solver

        self.setWindowTitle(WINDOW_TITLE)

        central = QWidget(self)
        outer = QVBoxLayout(central)

        grid_widget = QWidget(central)
        grid = QGridLayout(grid_widget)
        grid.setContentsMargins(0, 0, 0, 0)
        self._cells: list[QSpinBox] = []
        for index in range(INPUT_CELL_COUNT):
            row, col = divmod(index, MATRIX_SIZE)
            spin = QSpinBox(grid_widget)
            spin.setRange(MIN_CELL_VALUE, MAX_CELL_VALUE)
            spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
            spin.setMinimumWidth(48)
            grid.addWidget(spin, row, col)
            self._cells.append(spin)
        outer.addWidget(grid_widget)

        controls = QHBoxLayout()
        self._solve_button = QPushButton(SOLVE_BUTTON_TEXT, central)
        self._solve_button.clicked.connect(self.on_solve)
        controls.addStretch(1)
        controls.addWidget(self._solve_button)
        controls.addStretch(1)
        outer.addLayout(controls)

        self._result_label = QLabel(RESULT_LABEL_EMPTY, central)
        self._result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._result_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        outer.addWidget(self._result_label)

        self.setCentralWidget(central)

    @property
    def cells(self) -> list[QSpinBox]:
        """입력 셀 16 개를 행 우선 순서로 반환 (테스트/외부 보조)."""
        return list(self._cells)

    def set_matrix(self, matrix: list[list[int]]) -> None:
        """프로그램적 보조용: 외부에서 행렬을 채울 때 사용."""
        for index, cell in enumerate(self._cells):
            row, col = divmod(index, MATRIX_SIZE)
            cell.setValue(int(matrix[row][col]))

    def read_matrix(self) -> list[list[int]]:
        matrix: list[list[int]] = [
            [0] * MATRIX_SIZE for _ in range(MATRIX_SIZE)
        ]
        for index, cell in enumerate(self._cells):
            row, col = divmod(index, MATRIX_SIZE)
            matrix[row][col] = int(cell.value())
        return matrix

    def on_solve(self) -> None:
        try:
            placement = self._solver(self.read_matrix())
        except BoundaryException as exc:
            self._show_error(exc.message)
            return
        self._show_result(placement)

    def _show_result(self, placement: list[int]) -> None:
        rendered = ", ".join(str(value) for value in placement)
        self._result_label.setText(f"{RESULT_LABEL_PREFIX}[{rendered}]")

    def _show_error(self, message: str) -> None:
        self._result_label.setText(RESULT_LABEL_EMPTY)
        QMessageBox.warning(self, ERROR_DIALOG_TITLE, message)
