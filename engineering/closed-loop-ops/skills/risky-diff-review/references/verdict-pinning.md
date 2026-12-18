# Verdict pinning and independent review

## Why pin to a sha
A review is evidence about specific bytes. Any push, rebase or force-push changes the bytes; the old verdict is history.

## Why independent readers
Correlated reviewers share blind spots. Different model families or humans who did not author the change give independent signal; agreement between copies of one reader is not evidence.

## Rollout of money paths
Prefer a replayable check and fast ramp-down over slow staircases that only delay discovery.

## Sources
1. Fagan, "Design and Code Inspections to Reduce Errors in Program Development", IBM Systems Journal, 1976.
2. Google Engineering Practices, "Code Review Developer Guide", google.github.io/eng-practices.
3. OWASP Code Review Guide, owasp.org.
4. Kim, Humble, Debois, Willis, *The DevOps Handbook* (2016), peer review chapters.
5. Beyer et al., *Building Secure and Reliable Systems* (Google, 2020).
6. NIST SP 800-218, Secure Software Development Framework.
