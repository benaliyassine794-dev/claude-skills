---
name: "cs-closed-loop"
description: "/cs:closed-loop <deploy|review|close|refund> — Route to the verify-before-done skill: deploy-verify, risky-diff-review, ledger-close or refund-triage."
argument-hint: "deploy | review | close | refund"
---

# /cs:closed-loop

Routes to one of four skills in `engineering/closed-loop-ops`, each with a stdlib gate script that prints a verdict and never acts on its own.

| Arg | Skill | Gate script |
|-----|-------|-------------|
| deploy | deploy-verify | `scripts/deploy_verify.py --url --sha [--probe] [--wait]` |
| review | risky-diff-review | `scripts/verdict_gate.py --verdict --head-sha --ci-status` |
| close | ledger-close | `scripts/close_checker.py --csv [--markers --period]` |
| refund | refund-triage | `scripts/refund_gate.py --reason` |

Every script supports `--help`, `--sample` and `--json`.
