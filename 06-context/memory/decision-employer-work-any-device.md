---
type: decision
description: Employer work may run on every declared device (2026-10-24) — P40 is retired; the Personal MBP and the enterprise PC meet the same centric-engineering conduct as the Work MBP; an employer repo commits as Centric on every device; only an unknown device stays refused.
created: 2026-10-24
confidence: high
relations:
  refutes: ["[[decision-claude-employer-surface]]"]
  builds-on: ["[[decision-remote-sessions-both-contexts]]", "[[decision-memory-helpers-mirrored]]"]
  relates-to: ["[[feedback-credential-scoping]]"]
---

## For future agent
- **TL;DR:** Employer work is no longer tied to the Work MBP. On every declared device (Work MBP,
  Personal MBP, enterprise PC) and in a cloud session, an employer repo gets the same rules: feature
  branch → PR → human review, merge is human-only, no commit or push on the default branch. An
  employer repo commits as Centric on every device. An unknown device is still refused.
- **As of:** 2026-10 · **Status:** current

## Context — what forced a choice

P40 (Sean, 2026-09-23) denied every agent employer edits, commits, pushes and merges on the Personal
MBP. The wall guard and the Claude permission template also refused employer vault folders, employer
MCP channels and employer browser hosts off the Work MBP. [[decision-remote-sessions-both-contexts]]
had already opened cloud sessions. Sean said (2026-10-24) there should be no limit on where work is
done; the repo's owner decides the rules, not the machine.

## Decision — what we chose

1. **P40 is retired.** P10 and P29–P32 list every declared device (`work-mbp`, `personal-mbp`,
   `enterprise-pc`). The cloud keeps P37–P39.
2. **Same conduct everywhere.** `centric-engineering` binds every agent in an employer repo on every
   device: branch → PR → human review; merge is human-only (P29's vetted merge after Sean's review
   included; since 2026-11-24 Claude runs that merge in any employer repo on Sean's explicit OK,
   see [[decision-claude-employer-surface]]); no commit or push on the default branch.
3. **Identity follows the repo on every device.** IR7 (Personal MBP) and IR8 (enterprise PC) make an
   employer repo commit as Centric. I1 still blocks a personal identity on any employer commit.
4. **"Work device" now means "declared device".** The wall guard's R1 checks for employer vault
   folders, employer MCP channels and employer browser hosts, and the Claude permission template's
   employer denies, apply only on an unknown device.
5. **Unchanged:** an undeclared owner under `projects_root` gets centric-engineering conduct on the
   Work MBP only (P34–P36); credentials stay scoped per repo; the content walls in
   [[decision-memory-helpers-mirrored]] hold.

## Rationale — why, and what we rejected

- **The repo decides, not the machine.** The same rule already holds in the cloud. A device wall
  added friction without adding protection the branch → PR → review flow does not already give.
- **Keep the unknown-device refusal.** A machine the tables do not declare has no known identity or
  credential setup, so the most restrictive rules still apply there.
- Rejected: lifting P40 for Claude only. The rule is the workspace's, and every surface meets it.

## Consequences — what this commits us to

- The Personal MBP needs a credential that reaches Centric's org for push and PR work; until it has
  one, pushes fail at the remote, not at the guard.
- The Claude permission template renders no employer denies on any declared device, so the
  installed Claude settings on the Personal MBP lose those deny rows at the next install.
- Tests that used the fixture personal device (`dev-b`) to prove a refusal now use an unknown device;
  new cases prove the conduct on `dev-b`.
