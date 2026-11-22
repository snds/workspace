---
doc_pack: "1.0"
kind: tool
flags: [ai]
phase_pattern: "^(S\d+)\s*·\s*(.*)$"
roles:
  trd: TRD.md
  app_flow: n/a (CLI only)
  plan: STAGE.md
  testing: TESTING.md
  decisions: DECISIONS.md
  asks: ASKS.md
  threats: THREATS.md
---

# Doc pack

Regression fixture for the Synapse stage format: exit-test table, item tables with dependencies,
a decision log, asks, and a threat review. Expected: S1 done, S2 active, S3 planned.
