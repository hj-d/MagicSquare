"""RED phase fixtures (Track A — UI / Track B — Logic).

Tests under ``tests/red/`` exercise the *function-style* contract specified
in the practice prompt:

    magicsquare.solver.solution(matrix)            -> int[6]
    magicsquare.solver.find_blank_coords(grid)     -> list[(r,c)]
    magicsquare.solver.find_not_exist_nums(grid)   -> list[int]
    magicsquare.solver.is_magic_square(grid)       -> bool

This module is *intentionally absent* during the RED phase. To produce
**15 distinct FAILED results** (one per test) instead of a single collection
error, this conftest imports the module lazily and exposes a ``solver``
fixture that fails fast with a clear message when the module is missing.
"""
from __future__ import annotations

import importlib
from copy import deepcopy

import pytest

try:
    SOLVER = importlib.import_module("magicsquare.solver")
except ModuleNotFoundError:
    SOLVER = None


# ---------------------------------------------------------------------------
# Reference grids
# ---------------------------------------------------------------------------

DURER: list[list[int]] = [
    [16, 3, 2, 13],
    [5, 10, 11, 8],
    [9, 6, 7, 12],
    [4, 15, 14, 1],
]


def _with_blanks(matrix: list[list[int]], *positions: tuple[int, int]) -> list[list[int]]:
    out = deepcopy(matrix)
    for r, c in positions:
        out[r][c] = 0
    return out


def _swap(
    matrix: list[list[int]],
    a: tuple[int, int],
    b: tuple[int, int],
) -> list[list[int]]:
    out = deepcopy(matrix)
    out[a[0]][a[1]], out[b[0]][b[1]] = out[b[0]][b[1]], out[a[0]][a[1]]
    return out


# ---------------------------------------------------------------------------
# RED guard
# ---------------------------------------------------------------------------

_RED_MESSAGE = (
    "RED phase: magicsquare.solver module is not implemented yet. "
    "This failure is the expected RED state. GREEN phase must add "
    "`src/magicsquare/solver.py` exposing solution / find_blank_coords / "
    "find_not_exist_nums / is_magic_square."
)


class _RedStub:
    """Sentinel returned by the ``solver`` fixture during RED phase.

    Any attribute access calls ``pytest.fail`` from *within the test body*
    so pytest classifies the result as FAILED (not ERROR).
    """

    def __getattr__(self, name: str):  # noqa: D401 — sentinel
        pytest.fail(_RED_MESSAGE, pytrace=False)


@pytest.fixture
def solver():
    """Return the magicsquare.solver module, or a RED sentinel during RED phase."""
    if SOLVER is None:
        return _RedStub()
    return SOLVER


# ---------------------------------------------------------------------------
# Track A — UI / Boundary fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def grid_3x4() -> list[list[int]]:
    """SHAPE violation: 3 rows of length 4."""
    return [[0, 0, 0, 0]] * 3


@pytest.fixture
def grid_5x5() -> list[list[int]]:
    """SHAPE violation: 5 rows of length 5."""
    return [[0] * 5 for _ in range(5)]


@pytest.fixture
def grid_zero_blanks() -> list[list[int]]:
    """BLANK violation: 0 blanks (full magic square)."""
    return deepcopy(DURER)


@pytest.fixture
def grid_three_blanks() -> list[list[int]]:
    """BLANK violation: 3 blanks."""
    return _with_blanks(DURER, (0, 0), (1, 1), (2, 2))


@pytest.fixture
def grid_value_seventeen() -> list[list[int]]:
    """VALUE violation: a cell holds 17."""
    g = _with_blanks(DURER, (0, 0), (3, 3))
    g[1][1] = 17
    return g


@pytest.fixture
def grid_value_negative() -> list[list[int]]:
    """VALUE violation: a cell holds -1."""
    g = _with_blanks(DURER, (0, 0), (3, 3))
    g[1][1] = -1
    return g


@pytest.fixture
def grid_duplicate_seven() -> list[list[int]]:
    """DUP violation: value 7 appears twice. Two blanks preserved."""
    g = _with_blanks(DURER, (1, 0), (2, 3))
    g[2][2] = 7
    g[3][1] = 7
    return g


@pytest.fixture
def grid_corners_blank() -> list[list[int]]:
    """Valid input: blanks at (0,0)=16 and (3,3)=1.

    Used to assert (a) length-6 output and (b) 1-index coordinates land on
    the corners as ``r1==1, c1==1, r2==4, c2==4``.
    """
    return _with_blanks(DURER, (0, 0), (3, 3))


# ---------------------------------------------------------------------------
# Track B — Logic fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def grid_blanks_at_1_2_and_3_0() -> list[list[int]]:
    """Two blanks where row-major scan hits (1,2) before (3,0)."""
    return _with_blanks(DURER, (1, 2), (3, 0))


@pytest.fixture
def grid_missing_5_and_12() -> list[list[int]]:
    """DURER with blanks at (1,0)=5 and (2,3)=12 → missing pair {5, 12}."""
    return _with_blanks(DURER, (1, 0), (2, 3))


@pytest.fixture
def magic_durer() -> list[list[int]]:
    """A *true* magic square (Durer 1514). All 6 sums == 34."""
    return deepcopy(DURER)


@pytest.fixture
def grid_unequal_row_sums() -> list[list[int]]:
    """row 0 sum = 23, row 1 sum = 45 (cross-row swap)."""
    return _swap(DURER, (0, 0), (1, 0))


@pytest.fixture
def grid_unequal_col_sums() -> list[list[int]]:
    """col 0 sum = 21, col 1 sum = 47 (intra-row swap)."""
    return _swap(DURER, (0, 0), (0, 1))


@pytest.fixture
def grid_unequal_diagonals() -> list[list[int]]:
    """All rows & cols sum to 10, but main-diag=6 and anti-diag=14.

    Demonstrates that ``is_magic_square`` must reject a grid even when row
    and column sums are equal, if the two diagonal sums differ.
    """
    return [
        [1, 4, 2, 3],
        [3, 2, 4, 1],
        [2, 3, 1, 4],
        [4, 1, 3, 2],
    ]


@pytest.fixture
def grid_uniform_sum_not_34() -> list[list[int]]:
    """All cells = 1 → every sum equals 4, not 34."""
    return [[1, 1, 1, 1] for _ in range(4)]


@pytest.fixture
def grid_small_to_first_blank() -> list[list[int]]:
    """DURER blanks at (0,1)=3 and (0,3)=13 → missing {3, 13}.

    Sorted ascending [3, 13] and row-major first blank = (0,1).
    "small → first" mapping (3 → (0,1), 13 → (0,3)) reproduces DURER, so
    the *first* attempt of solution() must succeed.
    """
    return _with_blanks(DURER, (0, 1), (0, 3))


@pytest.fixture
def grid_reverse_mapping() -> list[list[int]]:
    """DURER blanks at (0,0)=16 and (0,2)=2 → missing {2, 16}.

    Sorted ascending [2, 16] and row-major first blank = (0,0).
    "small → first" (2 → (0,0)) yields a non-magic grid → solution() must
    fall back to the *reverse* mapping (16 → (0,0), 2 → (0,2)).
    """
    return _with_blanks(DURER, (0, 0), (0, 2))
