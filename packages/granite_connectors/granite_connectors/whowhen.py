"""Who&When converter: a failure log of the Who&When benchmark (ICML 2025, MIT licence) -> Granite Trace v1 (F10).

Each message of a log becomes one step, named after its position (``m0``, ``m1``, ...) so the benchmark's
``mistake_step`` maps to a step id without arithmetic. A message reads the one before it: Who&When records a
conversation, not data flow, so the chain is the only lineage the log supports.

The human labels (which agent and step caused the failure, and why) are returned *separately* as a
:class:`WhoWhenLabel`. Like an injected fault's ground truth, they are stored for scoring and never given to
detection or attribution.

What a converted log can and cannot support (the FYP-2 boundary study, E3): the dataset says every run's final
answer is wrong, so one outcome check opens a finding, and attribution can rank suspects along the chain. There are
no step checks and no way to re-run these agents, so nothing can be replayed or confirmed.
"""

from __future__ import annotations

import re
from typing import Any

from granite_core.checks import CheckDef
from granite_core.trace import RunInfo, Step, StepKind, TraceV1
from pydantic import BaseModel

WORKFLOW = "whowhen"
MAX_CONTENT = 20_000  # characters kept per message; the longest web-page dumps in the dataset are cut
_ARROW = re.compile(r"\s*\((?:->|thought|termination condition).*\)\s*$")


class WhoWhenLabel(BaseModel):
    """The benchmark's answer: the step and agent annotators blamed, and their reason."""

    step_id: str
    agent: str
    reason: str
    source: str  # Hand-Crafted or Algorithm-Generated


class WhoWhenCase(BaseModel):
    """One converted log: the trace, the outcome check that applies to it, and the label kept apart."""

    trace: TraceV1
    checks: list[CheckDef]
    label: WhoWhenLabel


def agent_of(message: dict[str, Any]) -> str:
    """The speaking agent: ``name`` in the algorithm-generated split, ``role`` in the hand-crafted one."""
    name = str(message.get("name") or "").strip()
    role = str(message.get("role") or "").strip()
    who = name if name and role in ("user", "assistant", "") else role or name or "unknown"
    return _ARROW.sub("", who)[:120] or "unknown"


def _kind(agent: str, content: str) -> StepKind:
    if agent.lower() in ("computer_terminal", "computer terminal") or content.startswith("exitcode:"):
        return "tool"
    return "llm"


def convert(record: dict[str, Any], source: str = "Who&When") -> WhoWhenCase:
    """Convert one Who&When JSON record. Raises ValueError for a record without a history or labels."""
    history = record.get("history")
    if not isinstance(history, list) or not history:
        raise ValueError("a Who&When record needs a non-empty 'history' list")
    for key in ("question", "mistake_agent", "mistake_step"):
        if key not in record:
            raise ValueError(f"a Who&When record needs '{key}'")
    steps: list[Step] = []
    for i, msg in enumerate(history):
        if not isinstance(msg, dict):
            raise ValueError(f"history[{i}] is not an object")
        content = str(msg.get("content") or "")[:MAX_CONTENT]
        agent = agent_of(msg)
        reads = ["task.question"] if i == 0 else [f"m{i - 1}.content"]
        prev = str(record["question"]) if i == 0 else steps[-1].outputs["content"]
        steps.append(Step(
            step_id=f"m{i}", agent=agent, kind=_kind(agent, content),
            name=str(msg.get("role") or "")[:120], inputs={reads[0]: prev}, outputs={"content": content}, reads=reads,
        ))
    last = steps[-1].step_id
    correct = bool(record.get("is_correct", False))
    trace = TraceV1(
        run=RunInfo(
            external_id=str(record.get("question_ID") or "")[:200] or None, workflow=WORKFLOW,
            runtime=f"whowhen/{source}", status="completed",
            task_input={"question": str(record["question"]), "ground_truth": str(record.get("ground_truth", "")),
                        "judged_correct": correct, "level": str(record.get("level", ""))},
            final_output={"answer": steps[-1].outputs["content"]},
        ),
        steps=steps,
    )
    check = CheckDef(
        id="CHK-WW-OUTCOME", name="The final answer was judged correct by the benchmark", type="truth",
        scope="outcome", step=last, expression="task.judged_correct == True", severity="high",
        description="Who&When records the expected answer and marks each run's answer; every run in it is a failure.",
    )
    step_no = int(str(record["mistake_step"]).strip())
    if not 0 <= step_no < len(steps):
        raise ValueError(f"mistake_step {step_no} is outside the history (0..{len(steps) - 1})")
    label = WhoWhenLabel(step_id=f"m{step_no}", agent=str(record["mistake_agent"]),
                         reason=str(record.get("mistake_reason", "")), source=source)
    return WhoWhenCase(trace=trace, checks=[check], label=label)


__all__ = ["WORKFLOW", "WhoWhenCase", "WhoWhenLabel", "agent_of", "convert"]
