"""Read public URLs on stdin and return 1-based positions. No network or state."""
import json
import re
import sys
from urllib.parse import parse_qsl, urlsplit


def thread_key(url):
    if not isinstance(url, str) or any(c.isspace() for c in url):
        raise ValueError("Expected a public URL")
    page = urlsplit(url)
    if (page.scheme not in ("https", "http") or not page.hostname
            or page.username is not None or page.port not in (None, 80, 443)):
        raise ValueError("Use a plain HTTP(S) link")
    host, path = page.hostname, page.path.rstrip("/") or "/"
    if host in ("x.com", "www.x.com", "mobile.x.com", "twitter.com",
                "www.twitter.com", "mobile.twitter.com", "m.twitter.com"):
        # A status ID survives account renames, app share tags and media views.
        # A reply has its own ID. Only the actual thread can prove its parent.
        match = re.fullmatch(
            r"/(?:[a-z0-9_]{1,15}/status(?:es)?|i/web/status)/([1-9][0-9]{0,19})"
            r"(?:/(?:photo|video)/[1-9][0-9]*)?", path, re.I | re.ASCII)
        if match:
            return ("x", match[1])
    if host in ("github.com", "www.github.com"):
        match = re.fullmatch(r"/([\w.-]+/[\w.-]+)/(issues|discussions)/(\d+)(?:/comments/\d+)?", path, re.I)
        if match:
            repo, kind, number = match.groups()
            return ("github", repo.lower(), kind.lower(), number)
    if host in ("www.reddit.com", "reddit.com", "old.reddit.com", "new.reddit.com", "m.reddit.com"):
        match = re.match(r"^/(?:r/[^/]+/)?comments/([0-9a-z]+)(?:/|$)", path, re.I)
        if match:
            return ("reddit", match[1].lower())
    if host == "redd.it" and re.fullmatch("/[0-9a-z]+", path, re.I):
        return ("reddit", path[1:].lower())
    # Preserve identifiers such as ?topic=7 and client-side routes such as #/topic/7.
    params = tuple((k, v) for k, v in parse_qsl(page.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid"))
    fragment = page.fragment
    if re.fullmatch(r"(?:comment|reply|post)[-_]?\d+", fragment, re.I):
        fragment = ""
    return ("web", host, path, params, fragment)


def shortlist(packet):
    if not isinstance(packet, dict) or set(packet) != {"seen", "urls"}:
        raise ValueError("Provide seen and urls")
    if not all(isinstance(value, list) for value in packet.values()):
        raise ValueError("Both inputs must be lists")
    known = {thread_key(url) for url in packet["seen"]}
    result = {"inspect": [], "duplicate": []}
    for index, url in enumerate(packet["urls"], start=1):
        key = thread_key(url)
        result["duplicate" if key in known else "inspect"].append(index)
        known.add(key)
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(shortlist(json.load(sys.stdin))))
    except (ValueError, UnicodeError):
        sys.exit("Cannot compare this input. Check the original threads and receipts manually.")
