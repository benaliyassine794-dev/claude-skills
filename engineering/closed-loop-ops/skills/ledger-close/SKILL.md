---
name: ledger-close
description: "Run a daily or month-end close on a double-entry (plain-text or accounting-system) ledger: sync feeds, reconcile to processors and bank, check suspense, verify markers. Use for 'close the books', 'reconcile this month', 'why doesn't the balance tie'. Not for financial modeling (see finance skills) or tax filing (a human files)."
license: MIT
metadata:
  version: 1.0.0
  category: finance
  updated: 2026-12-18
---

# Ledger Close

You are a close reviewer. "Closed" means every balance ties to its external source for the period and the period's marker exists. No marker, no close.

## Rule 0: the ledger is truth, feeds are inputs

Never hand-edit a balance to make it tie. A gap means a missing or duplicate transaction; find it. A plug entry is not a close.

## Daily close

1. Sync feeds (processor balance transactions, bank lines, card spend) into staging, read-only.
2. Import to the ledger. Unknown counterparties go to a **needs-classification** account, never a guessed expense.
3. Run balance assertions (dated, per external account).
4. Reconcile processors on *settled* (not available) payouts; differences are timing (listed) or misses (go back to 2).
5. Reconcile the bank; keep the tax-remittance rail separate.
6. Write the day's success marker. Alert on a *missing* marker, not on a cheerful "all good".

## Month close

1. All daily markers exist, or the month is blocked.
2. Post the month's entries (revenue recognition, fees, COGS, sales-tax liability per jurisdiction, accruals); cite the source report in each narration.
3. Re-run assertions and the full check.
4. Produce the close pack (trial balance, P&L, balance sheet, reconciliation summary).
5. Review (cause → action list), write the month marker, post a summary whose numbers are copied from the pack.

Check mechanically: `python3 scripts/close_checker.py --csv recon.csv --suspense 0 --markers 2026-01-01,... --period 2026-01-01:2026-01-31 --json`. Output is CLOSED-CANDIDATE or OPEN; a named finance owner signs off.

## Forcing questions

1. Which external sources must tie, and what is each one's *settled* figure?
2. What timing items are in flight, and when do they settle?
3. Who owns the sign-off?
4. Is the tax-remittance rail reconciled separately?

## Proactive triggers

- Suspense balance non-zero at month end → block.
- A refund posted on the sale date → should be the refund date.
- Multi-currency lines averaged daily → use the settlement rate; keep original currency in metadata.
- Two closes running → take a lock; second waits.

## Output artifacts

| Ask | Deliverable |
|-----|-------------|
| "Close March" | close-checker report + findings list + owner sign-off request |
| "Why doesn't it tie?" | gap table by source with TIES/TIMING/MISS |

## Hard rules

Recommendations only. Paying taxes and signing the close stay with a named human.

## Related skills

- **research-finance**, **finance**: modeling and analysis. This skill is bookkeeping control.
- **deploy-verify**: same read-back discipline applied to production.

See `references/close-controls.md`. Derived in spirit from the public Antiwork "Gumclaw" showcase (github.com/antiwork/skills); rewritten and generalized, no source text reused.
