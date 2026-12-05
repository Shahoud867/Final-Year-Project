"""The four Math Crew steps. Each takes a :class:`StepContext` and returns the step's outputs.

    s1 Reader     (LLM)  question -> quantities
    s2 Planner    (LLM)  question + quantities -> one arithmetic expression
    s3 Calculator (tool) expression -> value
    s4 Writer     (LLM)  question + value -> answer sentence
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from functools import lru_cache
from importlib import resources
from typing import Any

from granite_core.llm import LLMRequest
from granite_core.runner import StepContext, StepFailed

from .store import ExpressionError, evaluate

PROMPT_VERSION = "v1"
StepFn = Callable[[StepContext], dict[str, Any]]


@lru_cache(maxsize=8)
def prompt(name: str) -> str:
    """Load a versioned prompt file from the package."""
    path = resources.files("math_crew") / "prompts" / f"{name}_{PROMPT_VERSION}.md"
    return path.read_text(encoding="utf-8").strip()


def parse_json(text: str) -> dict[str, Any]:
    """The first JSON object in a model answer, or the step fails."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            raise StepFailed("the model did not return JSON") from None
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError:
            raise StepFailed("the model returned malformed JSON") from None
    if not isinstance(data, dict):
        raise StepFailed("the model returned JSON that is not an object")
    return data


def reader(model: str) -> StepFn:
    """Step s1: list the quantities the problem gives."""
    def run(ctx: StepContext) -> dict[str, Any]:
        out = ctx.ask(LLMRequest(
            messages=[{"role": "system", "content": prompt("reader")},
                      {"role": "user", "content": str(ctx.inputs["task.question"])}],
            model=model, temperature=0.0, max_tokens=200, json_mode=True,
        ))
        raw = parse_json(out.text).get("quantities")
        if not isinstance(raw, list) or not raw:
            raise StepFailed("the model did not return a list of quantities")
        quantities = []
        for q in raw[:12]:
            value = q.get("value") if isinstance(q, dict) else None
            if isinstance(value, bool) or not isinstance(value, int | float):
                continue
            quantities.append({"name": str(q.get("name", ""))[:80], "value": float(value)})
        if not quantities:
            raise StepFailed("the model returned no numeric quantity")
        return {"quantities": quantities}

    return run


def planner(model: str) -> StepFn:
    """Step s2: write one arithmetic expression for the answer."""
    def run(ctx: StepContext) -> dict[str, Any]:
        listed = "\n".join(f"- {q['name']}: {q['value']:g}" for q in ctx.inputs["s1.quantities"])
        out = ctx.ask(LLMRequest(
            messages=[{"role": "system", "content": prompt("planner")},
                      {"role": "user", "content": f"Problem: {ctx.inputs['task.question']}\n\nQuantities:\n{listed}"}],
            model=model, temperature=0.2, max_tokens=120, json_mode=True,
        ))
        expression = str(parse_json(out.text).get("expression", "")).strip()
        if not expression:
            raise StepFailed("the model did not return an expression")
        return {"expression": expression[:200]}

    return run


def calculator() -> StepFn:
    """Step s3: evaluate the expression (a tool, no model)."""
    def run(ctx: StepContext) -> dict[str, Any]:
        try:
            return {"value": evaluate(str(ctx.inputs["s2.expression"]))}
        except ExpressionError as exc:
            raise StepFailed(f"the calculator could not evaluate the plan: {exc}") from None

    return run


def writer(model: str) -> StepFn:
    """Step s4: state the result in one sentence."""
    def run(ctx: StepContext) -> dict[str, Any]:
        value = float(ctx.inputs["s3.value"])
        shown = f"{value:g}" if value != int(value) else str(int(value))
        out = ctx.ask(LLMRequest(
            messages=[{"role": "system", "content": prompt("writer")},
                      {"role": "user", "content": f"Problem: {ctx.inputs['task.question']}\n\nResult: {shown}"}],
            model=model, temperature=0.2, max_tokens=80,
        ))
        answer = out.text.strip()
        if not answer:
            raise StepFailed("the model returned an empty answer")
        return {"answer": answer[:400]}

    return run
