# Production readiness

<!-- Generated from 02-shared-references/production-readiness.json for kind=service flags=accounts,deployed. Mark each line [x] + '-- evidence:', [~] + '-- n/a: reason', or leave [ ] + '-- deferred: reason -- revisit: YYYY-MM-DD'. Blockers cannot be deferred. Regenerate after changing flags: init --readiness-only. -->

## Delivery

- [x] PR-DEL-01 Add CI/CD -- evidence: fixture
- [x] PR-DEL-02 Add unit tests -- evidence: fixture
- [x] PR-DEL-03 Add smoke tests -- evidence: fixture
- [x] PR-DEL-04 Add regression tests -- evidence: fixture
- [x] PR-DEL-05 Create a staging environment -- evidence: fixture
- [x] PR-DEL-06 Have a rollback plan for bad deploys (blocker) -- evidence: fixture

## Security

- [x] PR-SEC-01 Check auth on every endpoint (blocker) -- evidence: fixture
- [x] PR-SEC-02 Run a dependency audit -- evidence: fixture
- [x] PR-SEC-03 Keep secrets out of the repo (blocker) -- evidence: fixture
- [x] PR-SEC-04 Rotate any keys that leaked (blocker) -- evidence: fixture
- [x] PR-SEC-05 Add rate limiting -- evidence: fixture
- [x] PR-SEC-06 Validate input on the server (blocker) -- evidence: fixture
- [x] PR-SEC-07 User A cannot read or change User B's data (blocker) -- evidence: fixture

## Operations

- [x] PR-OPS-01 Add alerting -- evidence: fixture
- [x] PR-OPS-02 Include performance monitoring -- evidence: fixture
- [x] PR-OPS-03 Add error tracking -- evidence: fixture
- [x] PR-OPS-04 Add logging -- evidence: fixture
- [x] PR-OPS-05 Set up uptime monitoring -- evidence: fixture
- [x] PR-OPS-06 Create analytics -- evidence: fixture

## Data

- [x] PR-DAT-03 Set up caching -- evidence: fixture

## Cost

- [x] PR-CST-01 Set spend caps and billing alerts -- evidence: fixture

## Accounts

- [x] PR-ACC-01 Make sure password reset works (blocker) -- evidence: fixture
- [x] PR-ACC-03 Let users delete their account and data (blocker) -- evidence: fixture
- [x] PR-ACC-04 Add a privacy policy and terms -- evidence: fixture

## Docs

- [x] PR-DOC-01 Write a README so future you knows how it works -- evidence: fixture
- [x] PR-DOC-02 A fresh clone runs with the documented commands -- evidence: fixture

## Added 2026-11-21

- [x] PR-SEC-09 A threat review is written and current for this release (blocker) -- evidence: fixture
