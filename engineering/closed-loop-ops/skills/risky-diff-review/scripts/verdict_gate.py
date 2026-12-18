#!/usr/bin/env python3
"""Pre-merge gate: a review verdict is only valid for the exact head sha it names.

Reads a verdict JSON and compares it to the PR head sha and CI status for that sha.
Stdlib only. No LLM calls. Never auto-merges: it prints ALLOW or BLOCK with reasons.

Verdict file shape:
  {"sha": "<head sha reviewed>", "status": "clean|blocked",
   "readers": [{"name": "...", "family": "vendor-or-model-family"}],
   "findings": [{"id": 1, "disposition": "fixed|dismissed|open", "reason": "...", "evidence": "..."}],
   "new_specs": ["test name", ...]}

Exit codes: 0 ALLOW, 1 BLOCK, 2 usage error.
"""
import argparse
import json
import sys


def same_sha(a, b):
    a, b = (a or "").strip().lower(), (b or "").strip().lower()
    n = min(len(a), len(b))
    return n >= 7 and a[:n] == b[:n]


def evaluate(verdict, head_sha, ci_status, ci_sha=None, require_specs=True, min_families=2):
    reasons = []
    if not same_sha(verdict.get("sha"), head_sha):
        reasons.append(f"verdict sha {str(verdict.get('sha'))[:10]} != head sha {head_sha[:10]}: a new push needs a new verdict")
    if verdict.get("status") != "clean":
        reasons.append(f"verdict status is '{verdict.get('status')}', not 'clean'")
    if ci_sha and not same_sha(ci_sha, head_sha):
        reasons.append(f"CI result is for sha {ci_sha[:10]}, not head {head_sha[:10]}")
    if ci_status != "success":
        reasons.append(f"CI for the head sha is '{ci_status}', not 'success'")
    families = {(r.get("family") or r.get("name") or "").lower() for r in verdict.get("readers", []) if r}
    families.discard("")
    if len(families) < min_families:
        reasons.append(f"panel has {len(families)} independent reader family(ies); need >= {min_families} (one vendor = one reader)")
    for f in verdict.get("findings", []):
        d = f.get("disposition")
        if d == "open":
            reasons.append(f"finding {f.get('id')} is still open")
        elif d == "dismissed" and not (f.get("reason") and f.get("evidence")):
            reasons.append(f"finding {f.get('id')} dismissed without a reason + evidence (a spec or line of code)")
    if require_specs and not verdict.get("new_specs"):
        reasons.append("no new or changed spec named; 'covered by existing tests' needs the test name")
    return ("BLOCK" if reasons else "ALLOW"), reasons


SAMPLE = {
    "verdict": {"sha": "a1b2c3d4e5f6", "status": "clean",
                "readers": [{"name": "model-a", "family": "vendor-1"}, {"name": "model-b", "family": "vendor-2"}],
                "findings": [{"id": 1, "disposition": "fixed"},
                             {"id": 2, "disposition": "dismissed", "reason": "guarded upstream", "evidence": "spec: payout_guard_spec#L40"}],
                "new_specs": ["payout_rounding_spec"]},
    "head_sha": "ffff0000aaaa", "ci_status": "success",
}


def main():
    p = argparse.ArgumentParser(description="Gate a merge on a verdict pinned to the exact head sha.")
    p.add_argument("--verdict", help="Path to verdict JSON file")
    p.add_argument("--head-sha", help="Current PR head sha")
    p.add_argument("--ci-status", help="CI conclusion for the head sha (success|failure|pending|...)")
    p.add_argument("--ci-sha", help="Sha the CI result belongs to (optional, strict check)")
    p.add_argument("--no-require-specs", action="store_true", help="Do not require new_specs (non-code-path diffs)")
    p.add_argument("--min-families", type=int, default=2, help="Minimum independent reader families (default 2)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--sample", action="store_true", help="Run on built-in sample (stale verdict: BLOCK)")
    a = p.parse_args()
    if a.sample:
        v, head, ci, cisha = SAMPLE["verdict"], SAMPLE["head_sha"], SAMPLE["ci_status"], None
    else:
        if not (a.verdict and a.head_sha and a.ci_status):
            p.error("--verdict, --head-sha and --ci-status are required (or use --sample)")
        with open(a.verdict) as fh:
            v = json.load(fh)
        head, ci, cisha = a.head_sha, a.ci_status, a.ci_sha
    decision, reasons = evaluate(v, head, ci, cisha, not a.no_require_specs, a.min_families)
    if a.json:
        print(json.dumps({"decision": decision, "reasons": reasons, "head_sha": head}, indent=2))
    else:
        print(decision)
        for r in reasons:
            print(f"  - {r}")
    return 0 if decision == "ALLOW" else 1


if __name__ == "__main__":
    sys.exit(main())
