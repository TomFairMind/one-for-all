# How to check capacity

Run from this skill's directory on Python 3.10+ with its standard library. Never ask for credentials or upload usage logs. Use the same account, subscription, model family and machine as the actual work. Never start paid or API-backed work. If the required tools or readouts are missing, hold.

## Standalone

1. Verify that normal work has priority, previous runs have finished, no other job is using the same allowance, and the intended model is subscription-only with no additional spending enabled. Check the host's account settings using approved read-only tools. The flags below are **your attestations**. The script cannot discover other conversations, settings or invoices.
2. Use the matching command, replacing 30 with the user's floor. For setup a read-only probe is available as `python3 -IB scripts/read_quota.py codex` or `python3 -IB scripts/read_quota.py agy`. A probe alone never authorizes a draft.

```sh
python3 -IB scripts/check.py standalone --provider codex --reserve 30 --idle --subscription-only
python3 -IB scripts/check.py standalone --provider agy --reserve 30 --idle --subscription-only
python3 -IB scripts/check.py standalone --provider claude --reserve 30 --idle --subscription-only --snapshot
```

3. The Codex CLI reader uses the local app server's ChatGPT login mode and account/rateLimits/read. It selects the Codex pool and checks durations of 300 or 10,080 minutes. Accept a single weekly window only if the account actually has only that window. Antigravity uses `agy usage --json` and needs both Gemini Models buckets. Verify Use AI Credits is off. Never substitute Gemini app figures.
4. Any host can instead pass a fresh normalized snapshot through standard input with `--snapshot`. Use 100 minus used percent and actual zoned reset times. For Claude, use an authorized current usage view or an existing trusted status line with a known measurement time. Check that extra usage is off. Supply the exact normalized data below with any relevant specialist cap. For ordinary Claude without a separate cap, the second shape is also supported. Never pass the entire status line or a session transcript. Unknown age, cached or rounded reset times that cannot be resolved, wrong identity or a missing applicable limit mean hold. Do not launch test prompts to refresh usage.

Synthetic formats only, never reuse the timestamps.

```json
{"provider":"claude","observed_at":"2030-05-03T09:00:00Z","windows":{"short":{"remaining_pct":54,"reset_at":"2030-05-03T11:00:00Z"},"weekly":{"remaining_pct":65,"reset_at":"2030-05-05T09:00:00Z"},"specialist":{"remaining_pct":38,"reset_at":"2030-05-05T09:00:00Z"}}}
```

```json
{"observed_at":"2030-05-03T09:00:00Z","rate_limits":{"five_hour":{"used_percentage":46,"resets_at":1904036400},"seven_day":{"used_percentage":35,"resets_at":1904202000}}}
```

5. Protect expected normal work until reset. When available, use recent observations over the same reset period and known upcoming work, counting each only once. Raise `--weekly-cost` and `--short-cost` to cover that work plus one small draft. If the cost cannot be bounded or the task is too large, skip. Defaults allow at least 2 weekly and 5 short percentage points for a small job, plus 2 points for any specialist pool. They are estimates. Decline a specialist job if more is needed than that margin can cover. Never treat spare percentages as a token count.

A decision of `draft_one` with exit 0 permits one small draft only. Anything else, including `hold` (exit 2), means stop. A reading older than 15 minutes, from the future, at or within five minutes of a reset, or below the reserve after estimated use blocks the draft. Use the stricter limit in every case. At reset, obtain fresh readings at the next wake. Never extrapolate a refill. Stop before another costly step if conditions change.

## AwakeMesh

The existing scheduler is the only owner. Give it the user's requested reserve in addition to its normal rules. Use its current input, output and assignment deadline as the three fields `snapshot`, `plan`, `until` of one JSON object on stdin. Use actual job and route IDs, for example:

```sh
python3 -IB scripts/check.py mesh --job help --route worker --reserve 30
```

A match must be current, unique, subscription-only and within each assigned pool's budget, including other simultaneous allocations. The stricter floor wins. Keep the original time, pending usage and cost estimates. Never subtract an assigned job from the planner's leftover budget a second time. Missing or rejected assignments do not trigger local scheduling or another provider.

When an existing coordinator issues a human-readable assignment, it must have checked the same constraints, including current limits, protected work, active jobs, exact owner, time limit, reserve and one approved draft. Confirm those details in its existing receipts. Do not invent a JSON packet or claim the script ran. The gate is stateless. The owner must check identity, prior work and completion before every action.
