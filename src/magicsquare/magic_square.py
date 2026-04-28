"""Top-level facade — `MagicSquareApp` 의 단일 진입점.

학습용 / 외부 사용자 편의를 위해 composition root 의 ``MagicSquareApp``
을 그대로 재export 한다::

    from magicsquare.magic_square import MagicSquareApp

`composition.py` 가 *유일한* wiring 지점이며, 본 모듈은 추가 로직 없이
그 클래스를 노출만 한다.
"""
from __future__ import annotations

from magicsquare.composition import MagicSquareApp

__all__ = ["MagicSquareApp"]
