# Live vs. Merged: sources and rationale

## The failure
A PR merges, someone says "fixed", and production serves the old build for an hour, or the deploy failed.

## Why a revision marker
Exposing the build's commit in a response header or `/version` endpoint turns "did it land?" into a string comparison. Without one, you can only infer from behavior.

## Pitfalls
- CDN or cache layers can show the new revision on one path and old code on another.
- A rollback moves the revision backwards; earlier closes become wrong.
- CI green tests the branch, not production.
- Fixed sleeps over/under-wait; poll for the specific sha.

## Sources
1. Forsgren, Humble, Kim, *Accelerate* (2018): change failure rate and deploy verification.
2. Google SRE Book, ch. 8 "Release Engineering".
3. Google SRE Workbook, "Canarying Releases".
4. Humble & Farley, *Continuous Delivery* (2010): deployment pipeline, smoke tests.
5. DORA research program, dora.dev (deployment frequency, change failure rate, time to restore).
6. Fowler, "Blue Green Deployment" and "Feature Toggles", martinfowler.com.
