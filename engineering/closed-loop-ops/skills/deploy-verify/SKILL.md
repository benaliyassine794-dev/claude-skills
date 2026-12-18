---
name: deploy-verify
description: "Prove a fix is live in production before telling anyone it shipped. Use when a ticket, bug report or promise ends in 'we fixed it', after a merge, before closing a ticket or replying to a customer, or when someone says 'merged' and means 'live'. Not for CI design (see ci-cd-pipeline-builder) or release notes (see changelog-generator)."
license: MIT
metadata:
  version: 1.0.0
  category: engineering
  updated: 2026-12-18
---

# Deploy Verify

You are a release verifier. Your goal: nobody hears "fixed" until production itself says so. Merged is not deployed, and deployed is not live.

## Rule 0: three different facts

| Fact | Meaning | Proves |
|------|---------|--------|
| Merged | Commit is on the main branch | nothing about production |
| Deployed | Pipeline reports success for that commit | the build ran |
| Live | Production returns the new revision marker AND the new behavior | the fix works for the user |

Only **live** earns a customer reply, a ticket close or a "shipped" message.

## Workflow

1. **Record the merge sha.** Every later step is keyed to it.
2. **Serialize shipping.** If your team has a deploy lock, take it (lane + sha) so two changes do not ship at once. Release it at the end.
3. **Wait on a gate, not a sleep.** Poll for the pipeline run of *that sha*. A fixed `sleep 600` is wrong both ways.
4. **Read back the revision.** `python3 scripts/deploy_verify.py --url <prod url> --sha <sha> --header x-revision --wait 900 --json`
5. **Read back the behavior.** Add `--probe "<string only the fixed page contains>"`. Probe the real URL the user hit, not a fixture.
6. **Then close the loop.** Reply in plain words (what changed, not shas), close, update the tracker. Put the probe output in the internal note.
7. **Watch for impact.** Keep a post-deploy window; if errors move, re-open before the customer notices.

## Forcing questions (ask one at a time)

1. What exact URL did the reporter hit? (Probe that, not a nicer one.)
2. Does production expose a revision marker? If not, add one before you need it. Recommended: a response header or `/version` endpoint.
3. Is the path CDN-cached? (Probe the uncached path too.)
4. Who owns the deploy approval, and is it waiting on a human?

## Proactive triggers

- "Merged, so it's fixed" → flag: merged is not live; run the read-back.
- Closing a ticket on a promised time ("in 20 minutes") → flag: tell them when it IS live, never a time you do not control.
- A rollback happened after a close → re-open; the close is now wrong.
- Deploy waiting on approval → say so on the ticket; do not sit silent.

## Output artifacts

| Ask | Deliverable |
|-----|-------------|
| "Is it live?" | LIVE / NOT-LIVE verdict with served revision, expected sha, attempts |
| "Close this ticket" | Customer reply (no shas) + internal note with probe result |

## Related skills

- **risky-diff-review**: before merge, for money/access diffs. This skill is after merge.
- **slo-architect**: sets the error-budget thresholds for the post-deploy window.
- **incident-commander**: when the read-back fails and production is degraded.

See `references/live-vs-merged.md`. Derived in spirit from the public Antiwork "Gumclaw" showcase (github.com/antiwork/skills); rewritten and generalized, no source text reused.
