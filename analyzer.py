"""محرّك مراجعة دفاعي محلي من SMART TIME."""

from collections import Counter

from datetime import datetime, timezone, timedelta

import ipaddress

import json

import re

def _constant(_):
    raise ValueError("قيم الأرقام غير المحدودة أو NaN غير مدعومة.")

def _object_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("أحد كائنات JSON يحوي مفتاحاً مكرراً.")
        out[key] = value
    return out

def _json(text):
    try:
        value = json.loads(text, parse_constant=_constant, object_pairs_hook=_object_pairs)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("المدخل ليس JSON صالحاً أو يتجاوز عمق التداخل المقبول.") from exc
    return _object(value)

def _object(value):
    if not isinstance(value, dict):
        raise ValueError("توقعت كائن JSON.")
    return value

def _list(value):
    if not isinstance(value, list):
        raise ValueError("توقعت مصفوفة JSON.")
    if len(value) > 10000:
        raise ValueError("المصفوفة تتجاوز 10,000 عنصر.")
    return value

def _object_list(value):
    return [_object(item) for item in _list(value)]

def _boolean(value):
    if type(value) is not bool:
        raise ValueError("أحد الحقول المطلوبة يجب أن يكون true أو false.")
    return value

def _bounded_int(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"أحد الحقول ليس عدداً صحيحاً بين {minimum} و{maximum}.")
    return value

def _timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})", value
    ):
        raise ValueError("التوقيت يجب أن يكون ISO 8601 مع T ومنطقة زمنية (مثال: 2026-07-01T00:00:00Z).")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise ValueError("توقيت غير صالح.") from exc

def _optional_timestamp(data, key):
    return None if data.get(key) is None else _timestamp(data[key])

def _check_nonfuture(t, now):
    if t is not None and t > now:
        raise ValueError("توقيت تاريخي مسجل بعد as_of.")

def _utc(t):
    return t.isoformat().replace("+00:00", "Z")

def _f(severity, message, fix):
    return {"severity": severity, "message": message, "fix": fix}

class _Review:
    """Keep full finding counts and prioritize severity when viewer output is bounded."""
    _LEVELS = {"info": 0, "low": 1, "medium": 2, "high": 3}
    def __init__(self):
        self.findings = []
        self.total = 0
        self.severity_counts = Counter()

    def flag(self, severity, message, fix):
        self.total += 1
        self.severity_counts[severity] += 1
        item = _f(severity, message, fix)
        if len(self.findings) < 60:
            self.findings.append(item)
        else:
            weakest = min(self._LEVELS[f["severity"]] for f in self.findings)
            if self._LEVELS[severity] > weakest:
                for i in range(len(self.findings) - 1, -1, -1):
                    if self._LEVELS[self.findings[i]["severity"]] == weakest:
                        self.findings.pop(i)
                        self.findings.append(item)
                        break

    def result(self, summary, **details):
        return {"summary": summary, "findings": self.findings,
                "details": {"total_findings": self.total, "shown_findings": len(self.findings),
                            "severity_counts": dict(self.severity_counts), **details}}

def _identity(text):
    d = _json(text)
    now = _timestamp(d.get("as_of"))
    limit = _bounded_int(d.get("dormant_days", 90), 1, 3650)
    accounts = _object_list(d.get("accounts"))
    r = _Review()
    enabled_count = 0
    for idx, a in enumerate(accounts, 1):
        enabled, privileged, mfa = (_boolean(a.get(k)) for k in ("enabled", "privileged", "mfa"))
        active = _optional_timestamp(a, "last_active")
        _check_nonfuture(active, now)
        if not enabled:
            continue
        enabled_count += 1
        if privileged and not mfa:
            r.flag("high", f"الحساب المفعّل رقم {idx} مميز وبلا MFA.",
                   "اشترط MFA للحسابات المميزة وراجع إجراءات حساب الطوارئ.")
        if active is None:
            r.flag("info", f"لا يوجد تاريخ نشاط للحساب المفعّل رقم {idx}.", "تحقق من اكتمال مصدر الجرد.")
        elif (now - active) >= timedelta(days=limit):
            r.flag("medium" if privileged else "low", f"الحساب المفعّل رقم {idx} تجاوز حد الخمول.",
                   "راجع حاجة المالك للحساب وعطله إذا تأكد عدم الحاجة.")
    return r.result("مراجعة جرد الحسابات اكتملت.", accounts=len(accounts),
                    enabled=enabled_count, dormant_days=limit, as_of=_utc(now))

def audit(text: str) -> dict:
    if not isinstance(text, str) or len(text) > 2_000_000:
        raise ValueError("النص المدخل غير صالح أو يتجاوز مليوني محرف.")
    return _identity(text)
