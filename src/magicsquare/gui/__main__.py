"""GUI 진입점 — ``python -m magicsquare.gui``.

Composition Root 가 :class:`MagicSquareApp` 을 만들어 ``solve`` 메서드를
:class:`MagicSquareMainWindow` 의 solver 콜러블로 주입한다. PyQt6 의 import
와 ``QApplication`` 라이프사이클은 *오직 이 파일* 에서만 다루므로,
``magicsquare.gui.main_window`` 는 단위 테스트/Stub solver 와도 결합 가능하다.
"""
from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from magicsquare.composition import MagicSquareApp
from magicsquare.gui.main_window import MagicSquareMainWindow


def main() -> int:
    app = QApplication(sys.argv)
    facade = MagicSquareApp()
    window = MagicSquareMainWindow(solver=facade.solve)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
