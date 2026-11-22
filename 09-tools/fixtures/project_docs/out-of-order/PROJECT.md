---
lifecycle: operate
---

## Project intent

### Problem & audience

Fixture for project-docs-check.py: a tiny sign-in service that should reach G4.

### Knowns & unknowns

| claim | label | tier | evidence | decision rule |
|---|---|---|---|---|
| The checker reaches G4 on this tree | known | T1 | test-validators run | if it stops reaching G4, the checker regressed |

### Out of scope & later

Everything that is not a gate test.
