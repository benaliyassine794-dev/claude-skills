#!/usr/bin/env python3
"""Period-close checker for a double-entry ledger.

Input: CSV with columns  source,ledger_total,external_total,timing_items
(amounts in minor units or plain decimals; timing_items = sum of known in-flight
items, e.g. payouts settling tomorrow). Optional flags check daily markers and the
'needs classification' balance. Stdlib only. No LLM calls.

Each source is TIES, TIMING (gap fully explained by listed timing items) or MISS.
Overall: CLOSED-CANDIDATE only if every source ties/times, markers complete and the
suspense account is zero. It never plugs a gap and never closes the books itself:
a named human owner signs the close.

Exit codes: 0 CLOSED-CANDIDATE, 1 OPEN, 2 usage error.
"""
import argparse
import csv
import io
import json
import sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

SAMPLE_CSV = """source,ledger_total,external_total,timing_items
processor-a,10450.00,10450.00,0
processor-b,8200.00,8450.00,250.00
bank-operating,31200.10,31180.10,0
"""


def d(x):
    try:
        return Decimal(str(x).strip() or "0")
    except InvalidOperation:
        raise SystemExit(f"error: not a number: {x!r}")


def check_sources(rows, tolerance):
    out = []
    for r in rows:
        ledger, ext, timing = d(r["ledger_total"]), d(r["external_total"]), d(r.get("timing_items", 0))
        gap = ext - ledger
        if abs(gap) <= tolerance:
            status = "TIES"
        elif abs(gap - timing) <= tolerance:
            status = "TIMING"
        else:
            status = "MISS"
        out.append({"source": r["source"], "ledger": str(ledger), "external": str(ext),
                    "gap": str(gap), "timing_explained": str(timing), "status": status})
    return out


def missing_markers(markers, start, end):
    have = set(markers)
    cur, miss = start, []
    while cur <= end:
        if cur.isoformat() not in have:
            miss.append(cur.isoformat())
        cur += timedelta(days=1)
    return miss


def main():
    p = argparse.ArgumentParser(description="Check a period close: reconciliations, daily markers, suspense balance.")
    p.add_argument("--csv", help="Reconciliation CSV (source,ledger_total,external_total,timing_items)")
    p.add_argument("--tolerance", default="0.00", help="Absolute tolerance per source (default 0.00)")
    p.add_argument("--suspense", default="0", help="Balance of the 'needs classification' account (must be 0 at month end)")
    p.add_argument("--markers", help="Comma-separated YYYY-MM-DD daily markers that exist")
    p.add_argument("--period", help="YYYY-MM-DD:YYYY-MM-DD range that markers must cover")
    p.add_argument("--json", action="store_true")
    p.add_argument("--sample", action="store_true", help="Run on built-in sample data")
    a = p.parse_args()
    if a.sample:
        text, suspense, markers, period = SAMPLE_CSV, "0", "2026-01-01,2026-01-02,2026-01-04", "2026-01-01:2026-01-04"
    else:
        if not a.csv:
            p.error("--csv is required (or use --sample)")
        text, suspense, markers, period = open(a.csv).read(), a.suspense, a.markers, a.period
    sources = check_sources(csv.DictReader(io.StringIO(text)), d(a.tolerance))
    findings = [f"{s['source']}: gap {s['gap']} not explained by timing ({s['timing_explained']}); find the missing or duplicated transaction, do not plug" for s in sources if s["status"] == "MISS"]
    if d(suspense) != 0:
        findings.append(f"needs-classification balance is {suspense}, must be 0")
    if period:
        s, e = (date.fromisoformat(x) for x in period.split(":"))
        miss = missing_markers([m.strip() for m in (markers or "").split(",") if m.strip()], s, e)
        if miss:
            findings.append("missing daily markers: " + ", ".join(miss))
    status = "OPEN" if findings else "CLOSED-CANDIDATE"
    if a.json:
        print(json.dumps({"status": status, "sources": sources, "findings": findings, "owner_signoff_required": True}, indent=2))
    else:
        for s in sources:
            print(f"{s['status']:7} {s['source']}: ledger {s['ledger']} vs external {s['external']} (gap {s['gap']})")
        for f in findings:
            print(f"  ! {f}")
        print(f"{status} (a named human owner signs the close)")
    return 0 if status == "CLOSED-CANDIDATE" else 1


if __name__ == "__main__":
    sys.exit(main())
