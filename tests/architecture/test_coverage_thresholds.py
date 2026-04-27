"""Coverage threshold gate (COV-1).

Runs coverage programmatically over the full test suite, then asserts per-layer
thresholds:
  Domain      >= 95%   line  &  >= 90%   branch
  Boundary    >= 85%   line
  Data        >= 80%   line
  Application >= 90%   line

Skipped automatically if invoked from inside an existing coverage run, to avoid
nested-coverage instability.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
COV_DATA = ROOT / ".coverage.gate"

pytestmark = pytest.mark.architecture


@pytest.fixture(scope="module")
def coverage_data() -> dict[str, dict[str, float]]:
    if "COVERAGE_RUN" in os.environ:
        pytest.skip("nested coverage run not supported; run this test standalone")
    if "COV_CORE_SOURCE" in os.environ:
        pytest.skip("nested pytest-cov run not supported; run this test standalone")
    env = os.environ.copy()
    env["COVERAGE_FILE"] = str(COV_DATA)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--branch",
            "--source=magicsquare",
            "-m",
            "pytest",
            "-q",
            "--ignore=tests/architecture/test_coverage_thresholds.py",
        ],
        cwd=ROOT,
        env=env,
        check=True,
        capture_output=True,
    )
    proc = subprocess.run(
        [sys.executable, "-m", "coverage", "json", "-o", "-"],
        cwd=ROOT,
        env=env,
        check=True,
        capture_output=True,
    )
    import json

    raw = json.loads(proc.stdout)
    files = raw["files"]
    layers: dict[str, dict[str, float]] = {
        "domain": {"covered": 0, "total": 0, "branch_covered": 0, "branch_total": 0},
        "application": {"covered": 0, "total": 0, "branch_covered": 0, "branch_total": 0},
        "boundary": {"covered": 0, "total": 0, "branch_covered": 0, "branch_total": 0},
        "data": {"covered": 0, "total": 0, "branch_covered": 0, "branch_total": 0},
    }
    for path, data in files.items():
        norm = path.replace("\\", "/")
        for layer in layers:
            if f"/magicsquare/{layer}/" in norm:
                summary = data["summary"]
                layers[layer]["covered"] += summary["covered_lines"]
                layers[layer]["total"] += summary["num_statements"]
                layers[layer]["branch_covered"] += summary.get("covered_branches", 0)
                layers[layer]["branch_total"] += summary.get("num_branches", 0)
                break
    return layers


def _pct(covered: float, total: float) -> float:
    return 100.0 if total == 0 else (covered / total) * 100.0


class TestCoverageThresholds:
    def test_domain_line_coverage_at_least_95(
        self, coverage_data: dict[str, dict[str, float]]
    ) -> None:
        d = coverage_data["domain"]
        assert _pct(d["covered"], d["total"]) >= 95.0, d

    def test_domain_branch_coverage_at_least_90(
        self, coverage_data: dict[str, dict[str, float]]
    ) -> None:
        d = coverage_data["domain"]
        assert _pct(d["branch_covered"], d["branch_total"]) >= 90.0, d

    def test_application_line_coverage_at_least_90(
        self, coverage_data: dict[str, dict[str, float]]
    ) -> None:
        a = coverage_data["application"]
        assert _pct(a["covered"], a["total"]) >= 90.0, a

    def test_boundary_line_coverage_at_least_85(
        self, coverage_data: dict[str, dict[str, float]]
    ) -> None:
        b = coverage_data["boundary"]
        assert _pct(b["covered"], b["total"]) >= 85.0, b

    def test_data_line_coverage_at_least_80(
        self, coverage_data: dict[str, dict[str, float]]
    ) -> None:
        d = coverage_data["data"]
        assert _pct(d["covered"], d["total"]) >= 80.0, d
