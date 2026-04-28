"""Architecture Test (DT-04) — Decision Filter for the To-Do board.

PRD §11.5.4 states:
    "DT-04: 위 동사들로 끝나지 않는 To-Do 는 테스트로 변환하지 않는다.
     판단(Decision) 을 포함한 항목만 변환 대상."

This test enforces DT-04 *statically* against ``docs/TODO.md`` so that any
Task added to the board must end with a verb from PRD §11.5.3
(Vocabulary Discipline). Items that fail the filter are not Tasks — they
should be moved to a checkpoint section or rephrased.

Pure-Python: no third-party Markdown parsing.

Rules:
  DT-04-1: Every line in §3 (Task 보드) that introduces a Task
           ``- [ ] **TASK-NNN** · ...`` exposes a *bold title* as the last
           ``**...**`` segment of the line.
  DT-04-2: The bold title MUST end with one of the permitted verbs
           (UX Contract or Logic Rule, active or PRD §11.5.5 passive form).

Tasks that *intentionally* fall outside the verb discipline (DOC, REFACTOR
of pure organization, CI plumbing) may opt out by adding the marker
``[no-decision-filter]`` anywhere on the line. This is reserved for tasks
that produce no test artifact.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
TODO_PATH = ROOT / "docs" / "TODO.md"

TASK_BOARD_HEADING_PREFIX = "## 3."
NEXT_TOP_HEADING_PREFIX = "## "

TASK_LINE_PATTERN = re.compile(
    r"^\s*-\s*\[[ x]\]\s*\*\*TASK-\d{3}\*\*"
)
BOLD_SEGMENT_PATTERN = re.compile(r"\*\*([^*]+?)\*\*")
OPT_OUT_MARKER = "[no-decision-filter]"

UX_CONTRACT_VERBS = (
    "보인다",
    "안 보인다",
    "가능하다",
    "불가능하다",
    "활성화",
    "활성화된다",
    "비활성화",
    "비활성화된다",
    "포함한다",
    "포함하지 않는다",
    "포함된다",
    "포함되지 않는다",
)
LOGIC_RULE_VERBS_ACTIVE = (
    "허용한다",
    "거부한다",
    "유지한다",
    "중단한다",
    "반환한다",
    "차단한다",
    "계산한다",
    "저장한다",
)
LOGIC_RULE_VERBS_PASSIVE = (
    "허용된다",
    "거부된다",
    "유지된다",
    "중단된다",
    "반환된다",
    "차단된다",
    "계산된다",
    "저장된다",
)
PERMITTED_VERBS: tuple[str, ...] = (
    UX_CONTRACT_VERBS + LOGIC_RULE_VERBS_ACTIVE + LOGIC_RULE_VERBS_PASSIVE
)

pytestmark = pytest.mark.architecture


@dataclass(frozen=True)
class TaskItem:
    line_no: int
    raw_line: str
    title: str
    opted_out: bool


def _read_task_board_lines() -> list[tuple[int, str]]:
    text = TODO_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    try:
        start = next(
            i
            for i, line in enumerate(lines)
            if line.startswith(TASK_BOARD_HEADING_PREFIX)
        )
    except StopIteration:  # pragma: no cover
        pytest.fail(f"§3 Task 보드 heading not found in {TODO_PATH}")
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith(NEXT_TOP_HEADING_PREFIX):
            end = i
            break
    return [(idx + 1, lines[idx]) for idx in range(start, end)]


def _extract_title(line: str) -> str | None:
    segments = BOLD_SEGMENT_PATTERN.findall(line)
    if not segments:
        return None
    title = segments[-1].strip()
    title = title.rstrip(" *_`")
    return title or None


def _collect_tasks() -> list[TaskItem]:
    items: list[TaskItem] = []
    for line_no, raw in _read_task_board_lines():
        if not TASK_LINE_PATTERN.match(raw):
            continue
        title = _extract_title(raw)
        if title is None:
            items.append(
                TaskItem(line_no=line_no, raw_line=raw, title="", opted_out=False)
            )
            continue
        items.append(
            TaskItem(
                line_no=line_no,
                raw_line=raw,
                title=title,
                opted_out=OPT_OUT_MARKER in raw,
            )
        )
    return items


def _ends_with_permitted_verb(title: str) -> bool:
    return any(title.endswith(v) for v in PERMITTED_VERBS)


@pytest.fixture(scope="module")
def tasks() -> list[TaskItem]:
    return _collect_tasks()


class TestDecisionFilter:
    def test_DT_04_task_board_has_at_least_one_task(
        self, tasks: list[TaskItem]
    ) -> None:
        assert tasks, (
            "TODO.md §3 Task 보드에서 Task 라인을 한 개도 찾지 못함. "
            "패턴 `- [ ] **TASK-NNN** · ...` 가 유지되는지 확인."
        )

    def test_DT_04_every_task_exposes_a_bold_title(
        self, tasks: list[TaskItem]
    ) -> None:
        missing = [t for t in tasks if not t.title]
        assert not missing, (
            "다음 Task 라인에 굵은 제목(**제목**) 이 없음:\n"
            + "\n".join(f"  L{t.line_no}: {t.raw_line}" for t in missing)
        )

    def test_DT_04_every_task_title_ends_with_permitted_verb(
        self, tasks: list[TaskItem]
    ) -> None:
        offenders = [
            t
            for t in tasks
            if t.title and not t.opted_out and not _ends_with_permitted_verb(t.title)
        ]
        assert not offenders, (
            "다음 Task 가 PRD §11.5.3 의 허용 동사로 끝나지 않음 (DT-04 위반):\n"
            + "\n".join(
                f"  L{t.line_no}: {t.title!r}\n      → {t.raw_line.strip()}"
                for t in offenders
            )
            + f"\n\n허용 동사: {sorted(PERMITTED_VERBS)}\n"
            "Decision 필터를 통과하지 않는 항목은 *Task* 가 아니라 *체크포인트* 로 옮기거나, "
            "끝맺음을 허용 동사로 다시 작성해야 한다. "
            f"테스트 산출물이 없는 의도적 예외라면 라인에 `{OPT_OUT_MARKER}` 마커를 추가."
        )
