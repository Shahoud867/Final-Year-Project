"""PII redaction before anything is stored (FR-SEC-01, NFR-08, defect D-07). Idempotent.

Replaces e-mail addresses, Pakistani CNIC numbers, card-like digit runs and phone numbers with
stable tokens such as ``<EMAIL_1>``. Identical values get identical tokens, so equality between
redacted values is preserved (a check that compares two e-mails still works on the stored copy).

A :class:`Redactor` keeps the token -> original mapping it created (its *vault*). The API stores the
redacted trace for display and the vault separately, and :func:`restore` puts the originals back
only where they are needed: replays, whose recorded model answers are keyed by the exact prompt,
and re-checking against the source of truth. Values on the allow-list (order ids, payment-method
ids, Granite's own record ids) are never taken for personal data.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from typing import Any

_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("CNIC", re.compile(r"\b\d{5}-\d{7}-\d\b")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){13,19}\b")),
    (
        "PHONE",
        re.compile(r"(?<!\w)(?:\+\d{1,3}[ -]?)?(?:\(\d{2,4}\)[ -]?)?\d{3,4}[ -]\d{3,4}(?:[ -]\d{2,4})?(?!\w)"),
    ),
]
#: Identifiers that look like numbers but are not personal data: order ids (#W1234567), payment-method ids
#: (credit_card_9513926) and Granite's own record ids (run_0123456789ab).
ALLOW: tuple[re.Pattern[str], ...] = (
    re.compile(r"#W\d{3,12}"),
    re.compile(r"\b(?:credit_card|gift_card|paypal|debit_card)_\d+\b"),
    re.compile(r"\b(?:run|fnd|hyp|exp|ev|inv|bat|con)_[0-9a-f]{12}\b"),
)
TOKEN = re.compile(r"<(EMAIL|CNIC|CARD|PHONE)_(\d+)>")


class Redactor:
    """Replaces personal data with stable tokens and remembers what each token stands for."""

    def __init__(self, vault: Mapping[str, str] | None = None) -> None:
        self._seen: dict[tuple[str, str], str] = {}
        self._count: dict[str, int] = {}
        for token, original in (vault or {}).items():
            m = TOKEN.fullmatch(token)
            if m:
                self._seen[(m.group(1), original)] = token
                self._count[m.group(1)] = max(self._count.get(m.group(1), 0), int(m.group(2)))

    @property
    def vault(self) -> dict[str, str]:
        """Token -> original value, for every token this redactor produced or was given."""
        return {token: original for (_kind, original), token in self._seen.items()}

    def _token(self, kind: str, value: str) -> str:
        key = (kind, value)
        if key not in self._seen:
            self._count[kind] = self._count.get(kind, 0) + 1
            self._seen[key] = f"<{kind}_{self._count[kind]}>"
        return self._seen[key]

    def _replacer(self, kind: str) -> Callable[[re.Match[str]], str]:
        return lambda m: self._token(kind, m.group(0))

    def text(self, s: str) -> str:
        """Redact one string; the same value always becomes the same token, allow-listed identifiers stay."""
        kept: list[str] = []

        def hide(m: re.Match[str]) -> str:
            kept.append(m.group(0))
            return f"\x00{len(kept) - 1}\x00"

        for pat in ALLOW:
            s = pat.sub(hide, s)
        for kind, pat in _PATTERNS:
            s = pat.sub(self._replacer(kind), s)
        return re.sub("\x00(\\d+)\x00", lambda m: kept[int(m.group(1))], s)

    def value(self, v: Any) -> Any:
        """Redact every string inside a nested structure of lists and dictionaries (keys included)."""
        if isinstance(v, str):
            return self.text(v)
        if isinstance(v, list):
            return [self.value(x) for x in v]
        if isinstance(v, tuple):
            return tuple(self.value(x) for x in v)
        if isinstance(v, dict):
            return {self.text(k) if isinstance(k, str) else k: self.value(x) for k, x in v.items()}
        return v


def redact(value: Any) -> Any:
    """Redact strings anywhere inside ``value`` (new object; the input is not modified)."""
    return Redactor().value(value)


def restore(value: Any, vault: Mapping[str, str]) -> Any:
    """Put the original values back for every token in ``vault`` (the inverse of :meth:`Redactor.value`)."""
    if not vault:
        return value
    if isinstance(value, str):
        return TOKEN.sub(lambda m: vault.get(m.group(0), m.group(0)), value)
    if isinstance(value, list):
        return [restore(x, vault) for x in value]
    if isinstance(value, tuple):
        return tuple(restore(x, vault) for x in value)
    if isinstance(value, dict):
        return {restore(k, vault) if isinstance(k, str) else k: restore(x, vault) for k, x in value.items()}
    return value
