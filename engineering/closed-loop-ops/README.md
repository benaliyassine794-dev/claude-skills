# closed-loop-ops

Four verify-before-done skills: **deploy-verify**, **risky-diff-review**, **ledger-close**, **refund-triage**. Each ships one stdlib Python gate (`--help`, `--sample`, `--json`) that prints a verdict and never acts on its own. A named human merges, signs off the close and authorizes refunds.

Inspired by the public "Gumclaw" architecture showcase (https://github.com/antiwork/skills, no license file published). The skills here are original, generalized rewrites; no source text or redacted commands were copied.

| Skill | Gate | Verdicts |
|-------|------|----------|
| deploy-verify | `deploy_verify.py` | LIVE / NOT-LIVE |
| risky-diff-review | `verdict_gate.py` | ALLOW / BLOCK |
| ledger-close | `close_checker.py` | CLOSED-CANDIDATE / OPEN |
| refund-triage | `refund_gate.py` | ELIGIBLE / NOT-ELIGIBLE / ESCALATE |
