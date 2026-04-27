"""Architecture Test (DEP-1..DEP-4) — verifies the layered dependency direction.

Pure-Python AST inspection: no third-party dependency.

Rules:
  DEP-1: domain.* MUST NOT import boundary, application, data.
  DEP-2: application.* MUST NOT import boundary or any data.<adapter>;
         it may import data.matrix_repository (the Port) and data.exceptions.
  DEP-3: boundary.* MUST NOT import data.*.
  DEP-4: no import cycles among packages.
"""
from __future__ import annotations

import ast
from collections import defaultdict, deque
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "src"
PKG_ROOT = SRC / "magicsquare"


pytestmark = pytest.mark.architecture


def _module_name(path: Path) -> str:
    rel = path.relative_to(SRC).with_suffix("")
    return ".".join(rel.parts)


def _collect_imports() -> dict[str, set[str]]:
    edges: dict[str, set[str]] = defaultdict(set)
    for py in PKG_ROOT.rglob("*.py"):
        mod = _module_name(py)
        try:
            tree = ast.parse(py.read_text(encoding="utf-8"))
        except SyntaxError:  # pragma: no cover
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    edges[mod].add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module is None or node.level != 0:
                    continue
                edges[mod].add(node.module)
    return edges


def _layer_of(module: str) -> str | None:
    if module.startswith("magicsquare.domain"):
        return "domain"
    if module.startswith("magicsquare.application"):
        return "application"
    if module.startswith("magicsquare.boundary"):
        return "boundary"
    if module.startswith("magicsquare.data"):
        return "data"
    if module == "magicsquare" or module == "magicsquare.composition":
        return "root"
    return None


@pytest.fixture(scope="module")
def edges() -> dict[str, set[str]]:
    return _collect_imports()


class TestLayerIsolation:
    def test_DEP_1_domain_imports_no_outer_layer(self, edges: dict[str, set[str]]) -> None:
        forbidden_prefixes = (
            "magicsquare.application",
            "magicsquare.boundary",
            "magicsquare.data",
        )
        for module, deps in edges.items():
            if not module.startswith("magicsquare.domain"):
                continue
            offenders = [d for d in deps if d.startswith(forbidden_prefixes)]
            assert not offenders, f"{module} imports forbidden: {offenders}"

    def test_DEP_2_application_only_imports_data_port_not_adapters(
        self, edges: dict[str, set[str]]
    ) -> None:
        forbidden_prefixes = ("magicsquare.boundary",)
        allowed_data = {
            "magicsquare.data.matrix_repository",
            "magicsquare.data.exceptions",
        }
        for module, deps in edges.items():
            if not module.startswith("magicsquare.application"):
                continue
            for d in deps:
                if d.startswith(forbidden_prefixes):
                    pytest.fail(f"{module} imports forbidden boundary dep: {d}")
                if d.startswith("magicsquare.data") and d not in allowed_data:
                    pytest.fail(
                        f"{module} imports data adapter (only Port allowed): {d}"
                    )

    def test_DEP_3_boundary_does_not_import_data(self, edges: dict[str, set[str]]) -> None:
        for module, deps in edges.items():
            if not module.startswith("magicsquare.boundary"):
                continue
            offenders = [d for d in deps if d.startswith("magicsquare.data")]
            assert not offenders, f"{module} imports data: {offenders}"

    def test_DEP_4_no_cycles_among_layers(self, edges: dict[str, set[str]]) -> None:
        # Build layer-level graph (collapse modules to layers).
        layer_graph: dict[str, set[str]] = defaultdict(set)
        for module, deps in edges.items():
            src_layer = _layer_of(module)
            if src_layer is None or src_layer == "root":
                continue
            for d in deps:
                dst_layer = _layer_of(d)
                if dst_layer is None or dst_layer == src_layer:
                    continue
                layer_graph[src_layer].add(dst_layer)

        # Topological sort -> if it succeeds, no cycle.
        indeg: dict[str, int] = defaultdict(int)
        nodes = set(layer_graph.keys()) | {n for ns in layer_graph.values() for n in ns}
        for v in layer_graph.values():
            for n in v:
                indeg[n] += 1
        for node in nodes:
            indeg.setdefault(node, 0)

        queue = deque([n for n in nodes if indeg[n] == 0])
        visited = 0
        while queue:
            n = queue.popleft()
            visited += 1
            for m in layer_graph.get(n, ()):
                indeg[m] -= 1
                if indeg[m] == 0:
                    queue.append(m)
        assert visited == len(nodes), (
            f"Cycle detected in layer graph: {dict(layer_graph)}"
        )
