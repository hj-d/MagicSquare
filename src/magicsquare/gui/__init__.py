"""Screen 레이어 — PyQt6 기반 4x4 Magic Square GUI.

`domain` / `application` 을 import 하지 않는다. 상위 composition root 가
`MagicSquareApp.solve` 를 ``solver`` 콜러블로 주입한다 (DT-01).
"""
from __future__ import annotations

from magicsquare.gui.main_window import MagicSquareMainWindow

__all__ = ["MagicSquareMainWindow"]
