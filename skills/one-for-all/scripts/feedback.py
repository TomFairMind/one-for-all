"""Plan one read-only follow-up from a verified answer. No I/O beyond stdin/stdout."""
import json
import sys
from datetime import datetime, timedelta, timezone

# A reviewer classifies the requester's actual words. Never infer them from likes.
CLOSED = {"solved", "withdrawn", "opt_out", "removed"}
OPEN = {"quiet", "thanks", "tried", "useful", "problem", "unknown"}


def instant(value):
    if not isinstance(value, str):
        raise ValueError("expected timestamp")
    t = datetime.fromisoformat(value.removesuffix("Z") + ("+00:00" if value.endswith("Z") else ""))
    if t.tzinfo is None:
        raise ValueError("missing timezone")
    return t.astimezone(timezone.utc)


def followup(answer_at, outcome, last_check=None, *, now=None):
    """Use the last check, not the scheduled time. A missed check never creates a backlog."""
    if outcome in CLOSED:
        return {"action": "closed"}
    if outcome not in OPEN:
        raise ValueError("unsupported outcome")
    posted = instant(answer_at)
    prev = instant(last_check) if last_check is not None else posted
    now = now or datetime.now(timezone.utc)
    if not posted <= prev <= now:
        raise ValueError("inconsistent timestamps")
    due = next((posted + timedelta(days=n) for n in (1, 3, 7)
                if posted + timedelta(days=n) > prev), prev + timedelta(days=7))
    return {"action": "review" if now >= due else "wait", "due": due.isoformat()}


if __name__ == "__main__":
    try:
        record = json.load(sys.stdin)
        if not isinstance(record, dict) or set(record) - {"answer_at", "last_check", "outcome"}:
            raise ValueError("unexpected input")
        print(json.dumps(followup(**record)))
    except (TypeError, ValueError, OverflowError):
        print('{"action": "hold"}')
        sys.exit(2)
