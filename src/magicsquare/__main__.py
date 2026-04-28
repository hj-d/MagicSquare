"""패키지 진입점 — ``python -m magicsquare``.

실제 GUI 로직은 :mod:`magicsquare.gui.__main__` 가 담당한다. 본 모듈은
별칭 진입점을 제공하기 위해서만 존재한다.
"""
from __future__ import annotations

from magicsquare.gui.__main__ import main


if __name__ == "__main__":
    raise SystemExit(main())
