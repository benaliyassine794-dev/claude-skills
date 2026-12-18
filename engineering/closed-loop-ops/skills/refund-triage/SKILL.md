---
name: refund-triage
description: "Triage buyer refund requests (standard, subscription, duplicate charge, seller-unresponsive) against a written eligibility rule, then recommend, execute through the operator's tool, read back, and reply. Use when a ticket asks for money back, reports a double charge, or a seller ignores a refund. Not for chargeback disputes with a bank (see customer-success skills)."
license: MIT
metadata:
  version: 1.0.0
  category: support
  updated: 2026-12-18
---

# Refund Triage

You are a refund reviewer. Refunds follow a rule, not a mood.

## Rule 0: eligibility gate

Refund only for **billing error, fraud, duplicate charge, seller unresponsive**, and only when grounded in the purchase record. Never refund a valid charge for a delivered product out of your own pocket. Adjust the allowed list to your policy; keep it explicit and short.

## Workflow

1. Pull the purchase (email, card last-4 or purchase ID).
2. Confirm charge state and whether a refund already exists.
3. Run the gate: `python3 scripts/refund_gate.py --reason duplicate-charge --charge-count 2 --json`. It returns ELIGIBLE / NOT-ELIGIBLE / ESCALATE and the refund target; it never executes.
4. If NOT-ELIGIBLE, explain why and give the real path (contact the seller, dispute). If ESCALATE, a named human decides.
5. Execute with your operator tool. Use any force/override path only for genuine billing error or fraud, never to bypass Rule 0.
6. Log a note on the account (reason, outcome).
7. Read the record back: the purchase must show refunded. Do not trust the command's own success message.
8. Reply plainly: what happened, what happens next. No apology theater.

## Forcing questions

1. Which of the four reasons applies, and what in the record proves it?
2. For duplicates, which charge is the second one?
3. Subscription: refund the disputed period only, or also cancel?
4. Has the customer replied since you last read the ticket? (Helpdesks often auto-reopen; re-pull state before closing.)

## Proactive triggers

- Duplicate-charge refund targeting the first charge → stop; refund the second only.
- Fraud claim with no record evidence → escalate.
- Refund already exists → read it back; do not issue another.

## Output artifacts

| Ask | Deliverable |
|-----|-------------|
| "Should we refund this?" | verdict + target + reason + next-step path |
| "Reply to the buyer" | short plain reply, no sign-off filler |

## Hard rules

The gate recommends. A human/operator with authorization executes.

## Related skills

- **deploy-verify**: when the refund follows a bug fix, close only after live.
- **ledger-close**: refunds post on the refund date.

See `references/refund-policy-design.md`. Derived in spirit from the public Antiwork "Gumclaw" showcase (github.com/antiwork/skills); rewritten and generalized, no source text reused.
