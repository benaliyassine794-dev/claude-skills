#!/usr/bin/env python3
"""Refund eligibility gate. Decides a *recommendation*; a human/operator executes.

Rule 0: refund only for billing-error, fraud, duplicate-charge, or seller-unresponsive,
grounded in the purchase record. Never refund a valid charge for a delivered product.
A duplicate-charge refund targets the SECOND charge only. Stdlib only. No LLM calls.

Outcomes: ELIGIBLE (refund target named) | NOT-ELIGIBLE (offer the real path) |
ESCALATE (named human decides). It never executes a refund.

Exit codes: 0 ELIGIBLE, 1 NOT-ELIGIBLE, 3 ESCALATE, 2 usage error.
"""
import argparse
import json
import sys

REASONS = ("billing-error", "fraud", "duplicate-charge", "seller-unresponsive", "changed-mind", "not-as-described", "other")
ALLOWED = {"billing-error", "fraud", "duplicate-charge", "seller-unresponsive"}
ALT_PATH = {
    "changed-mind": "Valid charge for a delivered product: point to the seller's own refund policy.",
    "not-as-described": "Route to the seller first; if unresponsive, re-open as seller-unresponsive.",
    "other": "Ask for the concrete problem; no refund without a real, record-backed reason.",
}


def decide(case):
    reason = case["reason"]
    if case.get("already_refunded"):
        return "NOT-ELIGIBLE", "A refund already exists on this charge; read it back, do not issue another.", None
    if case.get("charge_state") not in ("succeeded", "settled"):
        return "ESCALATE", f"Charge state is '{case.get('charge_state')}', not settled; a person must check the record.", None
    if reason not in ALLOWED:
        return "NOT-ELIGIBLE", ALT_PATH.get(reason, ALT_PATH["other"]), None
    if reason == "duplicate-charge":
        if case.get("charge_count", 0) < 2:
            return "NOT-ELIGIBLE", "Only one charge in the record; no duplicate exists.", None
        return "ELIGIBLE", "Duplicate charge confirmed in the record.", "second charge only (never the legitimate first)"
    if reason in ("billing-error", "fraud"):
        if not case.get("evidence_in_record"):
            return "ESCALATE", f"'{reason}' claimed but not grounded in the purchase record; a person decides.", None
        extra = " Insufficient balance: forced path is allowed only because this is a genuine billing-error/fraud case." if case.get("insufficient_balance") else ""
        return "ELIGIBLE", f"{reason} grounded in the record.{extra}", "disputed charge"
    if reason == "seller-unresponsive":
        if case.get("seller_contacted_days", 0) < case.get("min_days", 7):
            return "NOT-ELIGIBLE", f"Seller not yet given {case.get('min_days', 7)} days; ask the buyer to wait or re-contact.", None
        return "ELIGIBLE", "Seller unresponsive past the window.", "disputed charge"
    return "ESCALATE", "Unclassified.", None


SAMPLES = [
    {"name": "duplicate", "reason": "duplicate-charge", "charge_state": "succeeded", "charge_count": 2},
    {"name": "changed-mind", "reason": "changed-mind", "charge_state": "succeeded", "charge_count": 1},
    {"name": "fraud-no-evidence", "reason": "fraud", "charge_state": "succeeded", "evidence_in_record": False},
    {"name": "already-refunded", "reason": "billing-error", "charge_state": "succeeded", "already_refunded": True},
]


def main():
    p = argparse.ArgumentParser(description="Recommend refund eligibility under Rule 0 (never executes a refund).")
    p.add_argument("--reason", choices=REASONS)
    p.add_argument("--charge-state", default="succeeded", help="succeeded|settled|pending|failed|disputed")
    p.add_argument("--charge-count", type=int, default=1, help="Charges for the same item in the record")
    p.add_argument("--already-refunded", action="store_true")
    p.add_argument("--evidence-in-record", action="store_true", help="Claim is visible in the purchase/ledger record")
    p.add_argument("--insufficient-balance", action="store_true")
    p.add_argument("--seller-contacted-days", type=int, default=0)
    p.add_argument("--min-days", type=int, default=7)
    p.add_argument("--json", action="store_true")
    p.add_argument("--sample", action="store_true")
    a = p.parse_args()
    if a.sample:
        cases = SAMPLES
    else:
        if not a.reason:
            p.error("--reason is required (or use --sample)")
        cases = [{"name": "case", "reason": a.reason, "charge_state": a.charge_state, "charge_count": a.charge_count,
                  "already_refunded": a.already_refunded, "evidence_in_record": a.evidence_in_record,
                  "insufficient_balance": a.insufficient_balance, "seller_contacted_days": a.seller_contacted_days, "min_days": a.min_days}]
    results = []
    for c in cases:
        verdict, why, target = decide(c)
        results.append({"case": c["name"], "verdict": verdict, "why": why, "refund_target": target})
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{r['verdict']:12} [{r['case']}] {r['why']}" + (f" -> {r['refund_target']}" if r["refund_target"] else ""))
    code = {"ELIGIBLE": 0, "NOT-ELIGIBLE": 1, "ESCALATE": 3}
    return code[results[0]["verdict"]] if not a.sample else 0


if __name__ == "__main__":
    sys.exit(main())
