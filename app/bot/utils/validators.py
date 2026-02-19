from __future__ import annotations

import re

from app.exceptions.domain import ValidationError

_PHONE_RE = re.compile(r"^\+?[0-9]{10,15}$")


def normalize_phone(value: str) -> str:
    v = value.strip().replace(" ", "").replace("-", "")
    if v.startswith("8") and len(v) == 11:
        v = "+7" + v[1:]
    if v.startswith("7") and len(v) == 11:
        v = "+" + v
    if not v.startswith("+"):
        v = "+" + v
    if not _PHONE_RE.match(v):
        raise ValidationError("Invalid phone")
    return v
