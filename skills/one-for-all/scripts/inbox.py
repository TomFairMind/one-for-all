"""Find candidate IDs on the public board. Never prints the post or writes to GitHub."""
import argparse
import json
import re
import sys
import urllib.request
from urllib.error import URLError

REPO = "https://github.com/TomFairMind/one-for-all"
API = "https://api.github.com/repos/TomFairMind/one-for-all/issues"
CONSENT = {"AI-assisted help welcome. #OneForAllHelp", "欢迎 AI 协助解答。#OneForAllHelp"}


CODE = re.compile(r"^OFA-[A-F0-9]{12}$", re.M)


def request_codes(body):
    return set(CODE.findall(body.replace("\r", ""))) if isinstance(body, str) else set()


def shortlist(items, seen=(), seen_codes=()):
    if type(items) is not list or len(items) > 3:
        raise ValueError("at most three public records")
    known = set(seen)
    known_codes = set(seen_codes)
    # A second copy, even if closed or already answered, requires manual reconciliation.
    refs = [c for item in items if isinstance(item, dict) for c in request_codes(item.get("body"))]
    known_codes.update(c for c in refs if refs.count(c) > 1)
    candidates = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("missing record")
        number = item.get("number")
        if type(number) is not int or number <= 0 or number in known:
            continue
        link = f"{REPO}/issues/{number}"
        if item.get("html_url") != link or item.get("state") != "open" or "pull_request" in item:
            continue
        if item.get("locked") is not False or item.get("assignees") != []:
            continue
        if type(item.get("comments")) is not int or item["comments"] != 0:
            continue
        if item.get("labels") != [] or item.get("state_reason") in ("completed", "not_planned", "duplicate"):
            continue
        title, body = item.get("title"), item.get("body")
        if not isinstance(title, str) or not title.startswith("[Help] ") or not title[7:].strip():
            continue
        if not isinstance(body, str) or not body.strip() or body.strip().splitlines()[-1] not in CONSENT:
            continue
        codes = request_codes(body)
        if len(codes) > 1 or known_codes.intersection(codes):
            continue
        if item.get("user", {}).get("type") != "User":
            continue
        known.add(number)
        candidates.append(link)
    return {"inspected": len(items), "review_only": candidates}


def fetch(number=None, limit=3):
    if number is not None and number <= 0:
        raise ValueError("invalid issue number")
    url = API + (f"/{number}" if number else f"?state=open&sort=updated&direction=desc&per_page={limit}")
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "One-for-All-public-inbox"})
    with urllib.request.urlopen(req, timeout=10) as result:
        if result.geturl() != url:
            raise ValueError("unexpected destination")
        payload = result.read(1024 * 1024 + 1)
        if len(payload) > 1024 * 1024:
            raise ValueError("oversized response")
        data = json.loads(payload)
        if number:
            if data["number"] != number:
                raise ValueError("different issue")
            return [data]
        return data


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--public", action="store_true", help="read up to three public issues, no credentials")
    src.add_argument("--recheck", type=int, help="check one public issue again before handoff")
    p.add_argument("--limit", type=int, choices=(1,2,3), default=3, help="maximum records on a public lookup")
    src.add_argument("--stdin", action="store_true", help="inspect an offline JSON array")
    p.add_argument("--seen", nargs="*", type=int, default=[], help="previously handled, pending or assigned IDs")
    p.add_argument("--seen-codes", nargs="*", default=[], help="request codes already seen on any site")
    args = p.parse_args()
    try:
        print(json.dumps(shortlist(json.load(sys.stdin) if args.stdin else fetch(args.recheck, args.limit), args.seen, args.seen_codes)))
    except (KeyError, ValueError, TypeError, AttributeError, URLError, OSError):
        sys.exit("Public inbox unavailable or incomplete. Hold this source. Do not retry automatically.")
