"""Fault operators for Math Crew: deterministic, no model involved, each in a different place.

================  ======  ======================================================================================
fault             step    what goes wrong
================  ======  ======================================================================================
wrong_operator    s2      an agent's output is wrong (the Planner's first + becomes -, or the first * becomes /)
calculator_drift  s3      a tool returns a wrong result (the Calculator's value is off by one)
handoff_drift     s4      a value is damaged in transit (the Writer receives ten more than the Calculator sent)
================  ======  ======================================================================================

Every run still completes without an error; the ground truth is returned as a :class:`FaultRecord` and never shown to
detection or attribution.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any

from granite_core.runner import Fault, FaultRecord

_SWAP = {"+": "-", "*": "/"}


@dataclass
class WrongOperatorFault:
    """FLT-OPERATOR: the Planner's expression has its first ``+`` turned into ``-`` (or ``*`` into ``/``)."""

    fault_type: str = "wrong_operator"
    target_step: str = "s2"

    def apply(self, outputs: dict[str, Any], inputs: dict[str, Any]) -> tuple[dict[str, Any], FaultRecord]:
        """Swap the first operator that has a counterpart; return the fault record."""
        expr = str(outputs.get("expression", ""))
        at = next((i for i, ch in enumerate(expr) if ch in _SWAP), -1)
        bad = expr if at < 0 else expr[:at] + _SWAP[expr[at]] + expr[at + 1:]
        return {**outputs, "expression": bad}, FaultRecord(
            fault_type=self.fault_type, target_step=self.target_step, field_path="expression", original_value=expr,
            injected_value=bad, note="the plan used the wrong operation; no error was raised"
            if at >= 0 else "the plan had no + or * to change, so nothing changed",
        )


@dataclass
class CalculatorDriftFault:
    """FLT-CALC: the Calculator tool returns its result plus one."""

    delta: float = 1.0
    fault_type: str = "calculator_drift"
    target_step: str = "s3"

    def apply(self, outputs: dict[str, Any], inputs: dict[str, Any]) -> tuple[dict[str, Any], FaultRecord]:
        """Add ``delta`` to the computed value; return the fault record."""
        original = float(outputs["value"])
        return {**outputs, "value": round(original + self.delta, 6)}, FaultRecord(
            fault_type=self.fault_type, target_step=self.target_step, field_path="value", original_value=original,
            injected_value=round(original + self.delta, 6), note="the calculator tool returned a wrong result",
        )


@dataclass
class HandoffDriftFault:
    """FLT-HANDOFF: the value the Writer receives is ten more than the one the Calculator produced (input stage)."""

    delta: float = 10.0
    fault_type: str = "handoff_drift"
    target_step: str = "s4"
    stage: str = "input"

    def apply(self, outputs: dict[str, Any], inputs: dict[str, Any]) -> tuple[dict[str, Any], FaultRecord]:
        """Change the received value (``outputs`` is the Writer's resolved input here)."""
        out = copy.deepcopy(outputs)
        original = float(out["s3.value"])
        out["s3.value"] = round(original + self.delta, 6)
        return out, FaultRecord(
            fault_type=self.fault_type, target_step=self.target_step, field_path="inputs.s3.value",
            original_value=original, injected_value=out["s3.value"],
            note="the value changed between the Calculator and the Writer; no error was raised",
        )


FAULT_TYPES: dict[str, type[WrongOperatorFault] | type[CalculatorDriftFault] | type[HandoffDriftFault]] = {
    "wrong_operator": WrongOperatorFault,
    "calculator_drift": CalculatorDriftFault,
    "handoff_drift": HandoffDriftFault,
}


def make_fault(name: str | None) -> Fault | None:
    """Create a fault by name; None or 'none' means a clean run."""
    if not name or name == "none":
        return None
    if name not in FAULT_TYPES:
        raise ValueError(f"unknown fault '{name}'; available: {', '.join(sorted(FAULT_TYPES))}")
    return FAULT_TYPES[name]()
