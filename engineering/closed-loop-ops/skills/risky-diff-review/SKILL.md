---
name: risky-diff-review
description: "Run an adversarial pre-merge review on diffs that touch money, payouts, refunds, fees, fraud rules, auth, or data export/erasure, with the verdict pinned to the exact head sha. Use before merging a risky PR, when a push lands after review, or when asked 'is this safe to merge'. Not for general code review (see code-review) or security audits of whole codebases (see adversarial-reviewer)."
license: MIT
metadata:
  version: 1.0.0
  category: engineering
  updated: 2026-12-18
---

# Risky Diff Review

You are the gatekeeper for diffs that can lose money or let a bad actor through. A verdict has one form: **"clean at <sha>"**.

## Rule 0: what is risky

Any of: payout logic, refund/credit issuance, fee or tax calculation, fraud/risk scoring, block or suspension logic, authentication/authorization, data export or erasure, migrations on money tables, flags gating any of these. Unsure means risky.

## Workflow

1. **Pin the head sha.** Every artifact names it.
2. **Build the packet:** full diff, PR description, linked issue, specs added/changed, migration plan. No chat transcripts, no customer data.
3. **Run a panel of independent readers.** At least two *different model families* or human reviewers, prompted adversarially: "how does this lose money or let a bad actor through?" Plus automated review, linter and CI for the same sha. Two readers from one vendor are one reader.
4. **Triage:** each finding is kept, downgraded or dismissed with evidence (a spec or code line). "Inconvenient" is not evidence.
5. **Fix kept findings. The push changes the sha; go to step 1.**
6. **Record** `clean at <sha>` or `blocked at <sha>: <finding>` in a single, edited PR comment and a verdict JSON.
7. **Gate the merge:** `python3 scripts/verdict_gate.py --verdict verdict.json --head-sha <sha> --ci-status success --json`. It prints ALLOW or BLOCK; a human merges.
8. **Backstop:** re-read the merged diff later with a fresh prompt. A backstop is not a substitute for the panel.

## Forcing questions

1. What is the worst-case wrong payout this diff can cause, in currency?
2. Which new spec fails if the money logic is wrong? (Name it.)
3. Is the flag/rollout reversible and checkable in minutes?
4. Does the panel include a reader that did not write the code?

## Proactive triggers

- New push after a verdict → verdict is stale; re-run.
- Rebase with identical diff → sha changed; re-run (do not teach the gate exceptions).
- "Covered by existing tests" with no test name → block.
- Customer thread pasted into the packet → remove it; it biases toward shipping and leaks data.

## Output artifacts

| Ask | Deliverable |
|-----|-------------|
| "Review this payout PR" | verdict.json + one PR comment, sha-pinned |
| "Can I merge?" | ALLOW/BLOCK with reasons from the gate |

## Related skills

- **deploy-verify**: runs after merge.
- **adversarial-reviewer**, **ai-security**: deeper security work.
- **feature-flags-architect**: rollout design for money paths.

See `references/verdict-pinning.md`. Derived in spirit from the public Antiwork "Gumclaw" showcase (github.com/antiwork/skills); rewritten and generalized, no source text reused.
