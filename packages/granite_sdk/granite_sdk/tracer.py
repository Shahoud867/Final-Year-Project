"""Record a Granite Trace v1 from your own agents, and send it to a Granite server (F13).

    tracer = Tracer("my_agents", {"question": q})
    with tracer.step("plan", agent="Planner", kind="llm", reads=["task.question"]) as st:
        st.outputs = {"plan": planner(q)}                       # inputs are filled in from ``reads``
    with tracer.step("answer", agent="Writer", reads=["plan.plan"]) as st:
        st.outputs = {"text": writer(st.inputs["plan.plan"])}
    send(tracer.trace(), "http://127.0.0.1:8000", checks=[...])   # Granite checks it and ranks suspects

Declaring ``reads`` is what gives Granite the data flow that attribution walks; a step that declares none is still
recorded but cannot be linked to the steps before it. An exception inside a step is recorded as the step's error, the
run is marked errored and the exception is raised again, so tracing never hides a failure.
"""

from __future__ import annotations

import copy
import json
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from granite_core.trace import TASK, RunInfo, Step, StepKind, TraceV1, split_read


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass
class StepRecorder:
    """What the code inside ``with tracer.step(...)`` fills in."""

    inputs: dict[str, Any] = field(default_factory=dict)
    outputs: dict[str, Any] = field(default_factory=dict)
    model: str | None = None
    params: dict[str, Any] | None = None


class Tracer:
    """Collects steps in the order they run and builds a validated :class:`TraceV1`."""

    def __init__(self, workflow: str, task_input: dict[str, Any], runtime: str = "granite-sdk",
                 external_id: str | None = None) -> None:
        self.workflow, self.task_input = workflow, dict(task_input)
        self.runtime, self.external_id = runtime, external_id
        self.steps: list[Step] = []
        self.started = _now()
        self.failed = False

    def _resolve(self, reads: list[str]) -> dict[str, Any]:
        outputs = {s.step_id: s.outputs for s in self.steps}
        resolved: dict[str, Any] = {}
        for ref in reads:
            src, fld = split_read(ref)
            pool = self.task_input if src == TASK else outputs.get(src, {})
            if fld in pool:
                resolved[ref] = copy.deepcopy(pool[fld])
        return resolved

    @contextmanager
    def step(self, step_id: str, agent: str, kind: StepKind = "llm", reads: list[str] | tuple[str, ...] = (),
             name: str = "") -> Iterator[StepRecorder]:
        """Record one step; its inputs default to the values its ``reads`` point at."""
        rec = StepRecorder(inputs=self._resolve(list(reads)))
        started, error = _now(), None
        try:
            yield rec
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            self.failed = True
            raise
        finally:
            self.steps.append(Step(step_id=step_id, agent=agent, kind=kind, name=name, inputs=rec.inputs,
                                   outputs=rec.outputs if error is None else {}, reads=list(reads), model=rec.model,
                                   params=rec.params, error=error, started_at=started, ended_at=_now()))

    def trace(self) -> TraceV1:
        """The run so far as Granite Trace v1 (raises if the declared reads do not form a valid lineage)."""
        last = self.steps[-1].outputs if self.steps else {}
        return TraceV1(run=RunInfo(external_id=self.external_id, workflow=self.workflow, runtime=self.runtime,
                                   status="errored" if self.failed else "completed", task_input=self.task_input,
                                   final_output={} if self.failed else last, started_at=self.started,
                                   ended_at=_now()), steps=self.steps)


def send(trace: TraceV1, base_url: str, checks: list[dict[str, Any]] | None = None, token: str | None = None,
         timeout: float = 60.0) -> dict[str, Any]:
    """Import a trace into a Granite server (``POST /api/imports``); returns the run id and findings it opened."""
    body = json.dumps({"format": "granite", "document": trace.model_dump(mode="json"), "checks": checks or []})
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})}
    url = base_url.rstrip("/") + "/api/imports"
    if not url.startswith(("http://", "https://")):
        raise ValueError("base_url must start with http:// or https://")
    req = urllib.request.Request(url, data=body.encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310  # nosec B310 - scheme checked above
        result: dict[str, Any] = json.loads(resp.read())
    return result


__all__ = ["StepRecorder", "Tracer", "send"]
