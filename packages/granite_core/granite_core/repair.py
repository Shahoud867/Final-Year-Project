"""Fix suggestion (F15): a language model proposes a correction for a suspect step; VR-1 decides whether it works.

Used only when nothing else says what the step's output should be: no failed check names the value (ADR-011) and no
repair rule applies. The model sees the step's inputs, its outputs and the checks that failed, and must answer with
**one** output field and a new value (an atomic patch, Spike 8 lesson). The suggestion is never trusted: it becomes an
:class:`Intervention` with ``source="suggestion"`` and goes through exactly the same controlled replay as every other
correction. Detection, ranking and the verdict still call no model; only this optional proposal does.
"""

from __future__ import annotations

import json
import re
from typing import Any

from pydantic import BaseModel

from .checks import CheckResult, CheckStatus
from .llm import LLMProvider, LLMRequest
from .trace import TraceV1
from .verification import Intervention

PROMPT = """You fix one step of a multi-agent workflow that produced a wrong final answer.
You get the step's inputs, its outputs and the checks that failed. Propose ONE change: the name of one output field
of this step and the value it should have had. Keep the value's type. Do not change anything else.
Answer with JSON only: {"field": "<one output field>", "value": <new value>, "reason": "<one sentence>"}"""
MAX_CHARS = 6000  # what the model is shown of the inputs and outputs


class Suggestion(BaseModel):
    """What the model proposed, before any replay."""

    step_id: str
    field: str
    value: Any
    reason: str
    model: str


def _clip(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, default=str)
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + " ...(cut)"


def _parse(text: str) -> dict[str, Any] | None:
    for candidate in (text, *re.findall(r"\{.*\}", text, re.S)):
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict):
            return data
    return None


def _same_type(old: Any, new: Any) -> bool:
    if isinstance(old, bool) or isinstance(new, bool):
        return isinstance(old, bool) and isinstance(new, bool)
    if isinstance(old, int | float) and isinstance(new, int | float):
        return True
    return type(old) is type(new)


def suggest_fix(
    llm: LLMProvider, trace: TraceV1, step_id: str, results: list[CheckResult], model: str, seed: int = 7
) -> Suggestion | None:
    """Ask the model for one corrected output field of ``step_id``; ``None`` if the answer is unusable.

    Unusable means: not JSON, a field the step does not output, a value of another type, or no change at all. The
    caller reports that no suggestion could be made instead of replaying something malformed.
    """
    step = trace.step(step_id)
    if step is None or not step.outputs:
        return None
    failed = [{"check": r.check_id, "step": r.step, "message": r.message, "observed": r.observed,
               "expected": r.expected} for r in results if r.status is CheckStatus.FAIL]
    user = (f"Step {step.step_id} ({step.agent}, {step.kind}).\nInputs: {_clip(step.inputs)}\n"
            f"Outputs: {_clip(step.outputs)}\nFailed checks: {_clip(failed)}")
    out = llm.complete(LLMRequest(messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
                                  model=model, temperature=0.0, max_tokens=300, seed=seed, json_mode=True))
    data = _parse(out.text)
    if data is None:
        return None
    field, value = str(data.get("field", "")), data.get("value")
    if field not in step.outputs or not _same_type(step.outputs[field], value) or step.outputs[field] == value:
        return None
    return Suggestion(step_id=step_id, field=field, value=value, reason=str(data.get("reason", ""))[:300],
                      model=out.model)


def as_intervention(s: Suggestion) -> Intervention:
    """The suggestion as an intervention, so VR-1 tests it like any other correction."""
    return Intervention(step_id=s.step_id, patches={s.field: s.value}, source="suggestion",
                        description=f"Set {s.field} to the value {s.model} suggested: {s.reason}")


__all__ = ["Suggestion", "as_intervention", "suggest_fix"]
