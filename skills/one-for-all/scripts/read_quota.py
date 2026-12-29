#!/usr/bin/env python3
"""Read quota windows from an already signed-in CLI. No model requests."""

import argparse
import asyncio
import json
import subprocess
import sys
from datetime import datetime, timezone

UTC = timezone.utc
TIMEOUT = 15


def number(value, maximum):
    if type(value) not in (int, float) or not 0 <= value <= maximum:
        raise ValueError("invalid quota value")
    return value


def add(windows, kind, left, reset):
    if kind in windows or reset.utcoffset() is None:
        raise ValueError("duplicate window or missing time zone")
    windows[kind] = {"remaining_pct": round(left, 8),
                     "reset_at": reset.astimezone(UTC).isoformat()}


def codex(raw):
    """Extract only the main Codex pool, never a model-specific allowance."""
    record = raw["rateLimitsByLimitId"]["codex"]
    if (raw.get("ordinaryUsageAllowed", True) is not True
            or record.get("limitId", "codex") != "codex"
            or record.get("disabled", False) is not False
            or record.get("spendControlReached") is True
            or record.get("rateLimitReachedType") is not None):
        raise ValueError("unavailable Codex pool")
    windows = {}
    for field in ("primary", "secondary"):
        item = record.get(field)
        if item is None:
            continue
        if item.get("disabled", False) is not False:
            raise ValueError("disabled window")
        kind = {300: "short", 10080: "weekly"}[item["windowDurationMins"]]
        reset = datetime.fromtimestamp(number(item["resetsAt"], 253402300799), UTC)
        add(windows, kind, 100 - number(item["usedPercent"], 100), reset)
    if "weekly" not in windows:
        raise ValueError("missing weekly window")
    return windows


def agy(raw):
    """Read both shared Gemini Models windows from Antigravity usage."""
    if raw.get("status", "SUCCESS") != "SUCCESS":
        raise ValueError("unsuccessful usage read")
    groups = raw["command"]["data"]["groups"]
    group, = (g for g in groups if g.get("name") == "Gemini Models")
    if group.get("disabled", False) is not False:
        raise ValueError("disabled group")
    windows = {}
    for item in group["buckets"]:
        if item.get("disabled", False) is not False:
            raise ValueError("disabled window")
        kind = {"5h": "short", "weekly": "weekly"}[item["window"]]
        reset = datetime.fromisoformat(item["reset_time"].replace("Z", "+00:00"))
        add(windows, kind, 100 * number(item["remaining_fraction"], 1), reset)
    if set(windows) != {"weekly", "short"}:
        raise ValueError("incomplete Gemini windows")
    return windows


def claude_status(data):
    """Convert only a host-supplied rate_limits fragment with a known sample time."""
    windows = {}
    for key, item in data["rate_limits"].items():
        kind = {"five_hour": "short", "seven_day": "weekly"}[key]
        reset = datetime.fromtimestamp(number(item["resets_at"], 253402300799), UTC)
        add(windows, kind, 100 - number(item["used_percentage"], 100), reset)
    if set(windows) != {"weekly", "short"}:
        raise ValueError("missing Claude limit")
    return {"provider": "claude", "observed_at": data["observed_at"], "windows": windows}


async def read_codex():
    # Keep stdin open until both replies arrive, ignoring unrelated notifications.
    pipe = asyncio.subprocess.PIPE
    proc = await asyncio.create_subprocess_exec(
        "codex", "app-server", "--forced-login-method", "chatgpt",
        stdin=pipe, stdout=pipe, stderr=asyncio.subprocess.DEVNULL)

    async def request(index, method, params=None):
        msg = {"id": index, "method": method, "params": params}
        proc.stdin.write(json.dumps(msg).encode() + b"\n")
        await proc.stdin.drain()
        while line := await proc.stdout.readline():
            reply = json.loads(line)
            if reply.get("id") == index and "method" not in reply:
                return reply["result"]
        raise ValueError("no app-server response")

    try:
        await request(1, "initialize", {"clientInfo": {"name": "one_for_all", "version": "1"}})
        proc.stdin.write(b'{"method":"initialized"}\n')
        return await request(2, "account/rateLimits/read")
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), 1)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()


def live(provider):
    if provider == "codex":
        windows = codex(asyncio.run(asyncio.wait_for(read_codex(), TIMEOUT)))
    elif provider == "agy":
        result = subprocess.run(["agy", "usage", "--json"], check=True, timeout=TIMEOUT,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        windows = agy(json.loads(result.stdout))
    else:
        raise ValueError("unknown CLI")
    return {"provider": provider, "observed_at": datetime.now(UTC).isoformat(), "windows": windows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=("codex", "agy"))
    provider = parser.parse_args().provider
    try:
        print(json.dumps(live(provider)))
    except FileNotFoundError:
        sys.exit(f"{provider} CLI not found on PATH")
    except (asyncio.TimeoutError, subprocess.TimeoutExpired):
        sys.exit(f"{provider} quota read timed out")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError,
            AttributeError, OverflowError):
        sys.exit(f"{provider} quota unavailable. Check CLI version, login and supported windows.")


if __name__ == "__main__":
    main()
