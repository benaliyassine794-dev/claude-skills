#!/usr/bin/env python3
"""Deploy read-back verifier: merged != deployed != live.

Polls a production URL until the served revision marker equals the expected commit
sha (and, optionally, a behavior probe string appears in the body), or times out.
Stdlib only. No LLM calls.

Exit codes: 0 LIVE, 1 NOT-LIVE (timeout / mismatch / probe failed), 2 usage error.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request


def fetch(url, header, timeout):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "deploy-verify/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(1_000_000).decode("utf-8", "replace")
            return resp.status, resp.headers.get(header), body
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get(header) if e.headers else None, ""
    except (urllib.error.URLError, OSError) as e:
        return 0, None, str(e)


def revision_matches(served, expected, min_len=7):
    if not served or not expected:
        return False
    served, expected = served.strip().lower(), expected.strip().lower()
    n = min(len(served), len(expected))
    return n >= min_len and served[:n] == expected[:n]


def classify(status, served, expected, probe, body):
    """Pure decision function (also used by --sample)."""
    if status != 200:
        return "NOT-LIVE", f"HTTP {status or 'connection error'} from production"
    if not served:
        return "NOT-LIVE", "no revision marker served; cannot prove the deploy landed"
    if not revision_matches(served, expected):
        return "NOT-LIVE", f"served revision {served[:12]} != expected {expected[:12]} (deploy did not land, or rolled back)"
    if probe and probe not in body:
        return "NOT-LIVE", "revision matches but behavior probe string not found (code is there, fix is not)"
    return "LIVE", "served revision matches and behavior probe passed" if probe else "served revision matches (no behavior probe supplied)"


def run(args):
    deadline = time.time() + args.wait
    attempts, last = 0, ("NOT-LIVE", "no attempt made")
    while True:
        attempts += 1
        status, served, body = fetch(args.url, args.header, args.timeout)
        last = classify(status, served, args.sha, args.probe, body)
        result = {"verdict": last[0], "reason": last[1], "expected_sha": args.sha,
                  "served_revision": served, "http_status": status, "attempts": attempts, "url": args.url}
        if last[0] == "LIVE" or time.time() >= deadline:
            return result
        time.sleep(args.interval)


def sample():
    cases = [
        ("revision matches + probe ok", 200, "abc1234def", "abc1234def5678", "fixed", "fixed page"),
        ("old build still served", 200, "0000000aaa", "abc1234def5678", None, ""),
        ("no revision header", 200, None, "abc1234def5678", None, ""),
        ("revision ok, probe missing", 200, "abc1234def", "abc1234def5678", "fixed", "old page"),
    ]
    return [{"case": c[0], "verdict": classify(c[1], c[2], c[3], c[4], c[5])[0],
             "reason": classify(c[1], c[2], c[3], c[4], c[5])[1]} for c in cases]


def main():
    p = argparse.ArgumentParser(description="Verify a fix is LIVE: served revision == merge sha, plus optional behavior probe.")
    p.add_argument("--url", help="Production URL the customer actually used (not a fixture)")
    p.add_argument("--sha", help="Merge commit sha (full or >=7 char prefix)")
    p.add_argument("--header", default="x-revision", help="Response header carrying the revision (default x-revision)")
    p.add_argument("--probe", help="Substring that must appear in the response body once the fix is live")
    p.add_argument("--wait", type=int, default=0, help="Seconds to keep polling (dynamic gate); 0 = single check")
    p.add_argument("--interval", type=int, default=15, help="Seconds between polls")
    p.add_argument("--timeout", type=int, default=10, help="Per-request timeout seconds")
    p.add_argument("--json", action="store_true", help="JSON output")
    p.add_argument("--sample", action="store_true", help="Run offline decision-table demo and exit")
    args = p.parse_args()
    if args.sample:
        out = sample()
        print(json.dumps(out, indent=2) if args.json else "\n".join(f"{r['verdict']:9} {r['case']}: {r['reason']}" for r in out))
        return 0
    if not args.url or not args.sha:
        p.error("--url and --sha are required (or use --sample)")
    r = run(args)
    print(json.dumps(r, indent=2) if args.json else f"{r['verdict']}: {r['reason']} (attempts={r['attempts']})")
    return 0 if r["verdict"] == "LIVE" else 1


if __name__ == "__main__":
    sys.exit(main())
