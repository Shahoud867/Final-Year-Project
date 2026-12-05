"""GSM8K problems and the Math Crew's source of truth: the reference answer of each problem, and safe arithmetic.

The Calculator *tool* and the checks both evaluate expressions with :func:`evaluate`, but the checks compare against
the reference answer, which the workflow never sees. That separation is what lets a wrong plan be detected.
"""

from __future__ import annotations

import ast
import json
import operator
import os
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import Any

from granite_core.dsl import MissingFieldError

SNAPSHOT = "gsm8k_v1"
_OPS: dict[type[ast.AST], Callable[[float, float], float]] = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
}
MAX_EXPRESSION = 200


class ExpressionError(ValueError):
    """The expression is not plain arithmetic on numbers."""


def evaluate(expression: str) -> float:
    """Evaluate ``+ - * / // %`` on numbers and brackets; anything else raises :class:`ExpressionError`."""
    text = str(expression).replace("×", "*").replace("÷", "/").replace("^", "**").strip()
    if not text or len(text) > MAX_EXPRESSION:
        raise ExpressionError("the expression is empty or too long")
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError:
        raise ExpressionError(f"not an arithmetic expression: {text!r}") from None

    def walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float) and not isinstance(node.value, bool):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub | ast.UAdd):
            v = walk(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            try:
                return _OPS[type(node.op)](walk(node.left), walk(node.right))
            except ZeroDivisionError:
                raise ExpressionError("division by zero") from None
        raise ExpressionError(f"only numbers, + - * / and brackets are allowed (got {type(node).__name__})")

    return round(walk(tree), 6)


def find_seed_dir() -> Path:
    """GRANITE_SEED_DIR, else the nearest ``data/seed`` that holds the snapshot."""
    env = os.environ.get("GRANITE_SEED_DIR")
    if env:
        return Path(env)
    for start in (Path(__file__).resolve(), Path.cwd().resolve()):
        for parent in [start, *start.parents]:
            if (parent / "data" / "seed" / SNAPSHOT).is_dir():
                return parent / "data" / "seed"
    raise FileNotFoundError(f"cannot find data/seed/{SNAPSHOT}; run scripts/build_gsm8k_snapshot.py")


class ProblemStore:
    """The pinned problems, and the truth functions checks may call."""

    def __init__(self, problems: list[dict[str, Any]], version: str = SNAPSHOT) -> None:
        self.problems = {p["id"]: p for p in problems}
        self.version = version

    @classmethod
    def load(cls, seed_dir: Path | None = None) -> ProblemStore:
        """Load the snapshot."""
        path = (seed_dir or find_seed_dir()) / SNAPSHOT / "problems.json"
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def answer(self, problem_id: str) -> float:
        """The reference answer of a problem (source of truth)."""
        if problem_id not in self.problems:
            raise MissingFieldError(f"problem '{problem_id}' is not in the snapshot")
        return float(self.problems[problem_id]["answer"])

    def value_of(self, expression: str) -> float:
        """What an expression evaluates to; an expression that is not arithmetic is a missing value."""
        try:
            return evaluate(expression)
        except ExpressionError as exc:
            raise MissingFieldError(str(exc)) from None

    def truth_functions(self) -> dict[str, Callable[..., Any]]:
        """Functions check expressions may call as ``truth.<name>``."""
        return {"answer": self.answer, "value_of": self.value_of}

    def example_tasks(self, limit: int = 12) -> list[dict[str, Any]]:
        """Ready-to-run tasks: the first problems of the snapshot."""
        out = []
        for p in list(self.problems.values())[:limit]:
            short = p["question"] if len(p["question"]) <= 70 else p["question"][:67].rsplit(" ", 1)[0] + "..."
            out.append({"problem_id": p["id"], "question": p["question"], "label": f"{p['id']}: {short}"})
        return out


@lru_cache(maxsize=1)
def default_store() -> ProblemStore:
    """The snapshot, loaded once."""
    return ProblemStore.load()
