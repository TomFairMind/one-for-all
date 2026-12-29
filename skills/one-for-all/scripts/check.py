#!/usr/bin/env python3
"""Decide whether a host may start ONE small draft. Never run a model or post."""
import argparse
import asyncio
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_quota import claude_status, live, number

UTC = timezone.utc
# Initial planning estimates in percentage points, not a billing guarantee.
MARGIN = {"weekly": 2, "short": 5, "specialist": 2}


def instant(value):
    at = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if at.utcoffset() is None:
        raise ValueError("time zone required")
    return at


def hold(reason):
    return {"action": "hold", "reason": reason}


def check_window(item, now, reserve, cost, pending=0):
    reset = instant(item["reset_at"])
    if not timedelta(0) <= now - instant(item["observed_at"]) <= timedelta(minutes=15):
        return "reading is stale or from the future"
    if reset <= now + timedelta(minutes=5):
        return "refresh after reset"
    if number(cost, 100) <= 0:
        return "missing estimate"
    if number(item["remaining_pct"], 100) - number(pending, 100) - cost < number(reserve, 100):
        return "reserve would be at risk"


def standalone(data, provider, reserve, now, margins=None):
    if data["provider"] != provider:
        return hold("wrong provider")
    windows = data["windows"]
    if "weekly" not in windows or not set(windows) <= set(MARGIN):
        return hold("missing or unsupported limit")
    if provider != "codex" and "short" not in windows:
        return hold("need both short and weekly readings")
    for kind, window in windows.items():
        cost = max(MARGIN[kind], number((margins or {}).get(kind, 0), 100))
        reason = check_window(dict(window, observed_at=data["observed_at"]), now, reserve, cost)
        if reason:
            return hold(kind + ": " + reason)
    return {"action": "draft_one", "mode": "standalone"}


def mesh(packet, job_id, route, reserve, now):
    """Use the existing AwakeMesh input and returned plan, never allocate again."""
    data, plan = packet["snapshot"], packet["plan"]
    if instant(packet["until"]) <= now:
        return hold("assignment expired")
    if len({a["job"] for a in plan["assignments"]}) != len(plan["assignments"]):
        return hold("duplicate assignment")
    assigned = [a for a in plan["assignments"] if a["job"] == job_id]
    if len(assigned) != 1 or assigned[0]["route"] != route:
        return hold("no matching assignment")
    job, = [j for j in data["jobs"] if j["id"] == job_id]
    costs = job["costs"][route]
    pools = data["routes"][route]
    if job["state"] != "ready" or set(costs) != set(pools) or len(pools) != len(set(pools)):
        return hold("check original job and limits")
    if not any(data["pools"][k]["kind"] == "weekly" for k in pools):
        return hold("no weekly budget")
    for key in pools:
        item, allowance = data["pools"][key], plan["pools"][key]
        if item["subscription_only"] is not True or "blocked" in allowance:
            return hold("billing or limit unavailable")
        if item["kind"] not in ("weekly", "short"):
            return hold("unsupported limit")
        # The plan already charged the assigned jobs. Do not consume unassigned_pct again.
        total = 0
        for allocation in plan["assignments"]:
            row, = [j for j in data["jobs"] if j["id"] == allocation["job"]]
            total += number(row["costs"][allocation["route"]].get(key, 0), 100)
        floor = max(reserve, number(allowance["reserve_pct"], 100))
        if number(costs[key], 100) <= 0 or total > number(allowance["budget_pct"], 100) + 1e-6:
            return hold("outside allocated budget")
        reason = check_window(item, now, floor, total, item["pending_pct"])
        if reason:
            return hold(reason)
    return {"action": "draft_one", "mode": "mesh"}


def fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate field")
    return dict(pairs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("standalone", "mesh"))
    p.add_argument("--reserve", type=float, required=True, help="minimum remaining percent, 0–100")
    p.add_argument("--provider", choices=("codex", "agy", "claude"))
    p.add_argument("--snapshot", action="store_true", help="read the host's fresh, minimal JSON on stdin")
    p.add_argument("--subscription-only", action="store_true", help="host has verified no extra spending")
    p.add_argument("--idle", action="store_true", help="host has verified no competing work")
    p.add_argument("--weekly-cost", type=float, default=2)
    p.add_argument("--short-cost", type=float, default=5)
    p.add_argument("--job")
    p.add_argument("--route")
    args = p.parse_args()
    result = hold("invalid or unavailable reading or assignment")
    try:
        number(args.reserve, 100)
        if args.mode == "mesh":
            if args.job and args.route and not args.provider and not args.snapshot:
                packet = json.load(sys.stdin, object_pairs_hook=fields)
                result = mesh(packet, args.job, args.route, args.reserve, datetime.now(UTC))
        elif not (args.idle and args.subscription_only):
            result = hold("confirm idle capacity and subscription-only billing")
        elif args.provider and not args.job and not args.route:
            data = json.load(sys.stdin, object_pairs_hook=fields) if args.snapshot else live(args.provider)
            if args.provider == "claude" and set(data) == {"observed_at", "rate_limits"}:
                data = claude_status(data)
            result = standalone(data, args.provider, args.reserve, datetime.now(UTC),
                                {"weekly": args.weekly_cost, "short": args.short_cost})
            result["windows"] = {k: {"remaining_pct": number(w["remaining_pct"], 100),
                                     "reset_at": instant(w["reset_at"]).isoformat()}
                                 for k, w in data["windows"].items() if k in MARGIN}
    except (KeyError, TypeError, AttributeError, ValueError, OSError, OverflowError,
            asyncio.TimeoutError, subprocess.SubprocessError):
        result = hold("invalid or unavailable reading or assignment")
    print(json.dumps(result))
    return 0 if result["action"] == "draft_one" else 2


if __name__ == "__main__":
    sys.exit(main())
