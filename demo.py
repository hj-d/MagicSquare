"""Live demo — runs the full pipeline on real inputs and prints results."""
from __future__ import annotations

from magicsquare.boundary.exceptions import BoundaryException
from magicsquare.composition import MagicSquareApp
from magicsquare.data.in_memory_matrix_repository import InMemoryMatrixRepository


DURER = [
    [16, 3, 2, 13],
    [5, 10, 11, 8],
    [9, 6, 7, 12],
    [4, 15, 14, 1],
]


def _print_matrix(label: str, matrix: list[list[int]]) -> None:
    print(f"  {label}:")
    for row in matrix:
        print("    " + "  ".join(f"{v:>2}" for v in row))


def _format_result(result: list[int]) -> str:
    r1, c1, n1, r2, c2, n2 = result
    return (
        f"int[6] = {result}\n"
        f"    -> ({r1},{c1}) <- {n1}, ({r2},{c2}) <- {n2}  "
        f"(coords are 1-indexed)"
    )


def case(title: str, matrix: list[list[int]]) -> None:
    print(f"\n[{title}]")
    _print_matrix("Input", matrix)
    app = MagicSquareApp(repository=InMemoryMatrixRepository())
    try:
        result = app.solve(matrix)
        print(f"  Output: {_format_result(result)}")
    except BoundaryException as exc:
        print(f"  Error : {exc.code.value} - {exc.message}")


def main() -> None:
    print("=" * 70)
    print("  4x4 Magic Square - End-to-End Demo")
    print("=" * 70)

    matrix = [row[:] for row in DURER]
    matrix[0][2] = 0
    matrix[0][3] = 0
    case("CASE 1: blanks at (0,2) and (0,3)  -> Try1 wins (small first)", matrix)

    matrix = [row[:] for row in DURER]
    matrix[0][0] = 0
    matrix[0][1] = 0
    case("CASE 2: blanks at (0,0) and (0,1)  -> Try2 wins (large first)", matrix)

    matrix = [row[:] for row in DURER]
    matrix[0][0] = 0
    matrix[3][3] = 0
    case("CASE 3: blanks at corners (0,0) and (3,3)", matrix)

    case(
        "CASE 4: invalid shape (3x4) -> E-SHAPE-001",
        [[0, 0, 0, 0]] * 3,
    )

    case(
        "CASE 5: only one blank -> E-BLANK-001",
        [[0, 3, 2, 13], [5, 10, 11, 8], [9, 6, 7, 12], [4, 15, 14, 1]],
    )

    case(
        "CASE 6: duplicate nonzero -> E-DUP-001",
        [[0, 3, 5, 13], [5, 10, 11, 8], [9, 6, 7, 12], [4, 15, 14, 0]],
    )

    case(
        "CASE 7: corrupted (no placement works) -> E-UNSOLVABLE-001",
        [[0, 3, 11, 13], [5, 0, 2, 8], [9, 6, 7, 12], [4, 15, 14, 1]],
    )

    print("\n" + "=" * 70)
    print("  Repository swap demo (InMemory vs File adapter)")
    print("=" * 70)

    from pathlib import Path
    import tempfile

    from magicsquare.data.file_matrix_repository import FileMatrixRepository

    matrix = [row[:] for row in DURER]
    matrix[0][0] = 0
    matrix[3][3] = 0

    inmem = MagicSquareApp(repository=InMemoryMatrixRepository())
    r1 = inmem.solve_and_persist("durer-corners", matrix)
    r2 = inmem.solve_from_storage("durer-corners")
    print(f"  InMemory : save -> load -> solve = {r1}")
    print(f"  InMemory : load -> solve         = {r2}")

    with tempfile.TemporaryDirectory() as tmp:
        file_app = MagicSquareApp(repository=FileMatrixRepository(Path(tmp)))
        r3 = file_app.solve_and_persist("durer-corners", matrix)
        r4 = file_app.solve_from_storage("durer-corners")
        print(f"  File     : save -> load -> solve = {r3}")
        print(f"  File     : load -> solve         = {r4}")
        print(
            f"  All four results identical? "
            f"{r1 == r2 == r3 == r4}"
        )


if __name__ == "__main__":
    main()
