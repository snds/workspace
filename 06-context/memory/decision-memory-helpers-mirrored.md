---
type: decision
description: Memory helpers (claude-mem and the like) may run on every surface, as long as what they capture is mirrored into the workspace and marked as also stored by the helper (2026-10-24); the workspace repo goes private, so employer project memories and context may live in it; employer repo-specific content stays in its repo; customer and critical data never enter the workspace.
created: 2026-10-24
confidence: high
relations:
  refutes: ["[[decision-externalize-everything-to-workspace]]"]
  builds-on: ["[[decision-claude-employer-surface]]", "[[decision-remote-sessions-both-contexts]]", "[[decision-public-residual-detail]]"]
  relates-to: ["[[decision-memory-tiers]]", "[[00-context-profiles]]"]
---

## For future agent
- **TL;DR:** A memory helper may keep its own copy of what it learns, on any surface. The
  workspace must hold the same content, marked "also stored by <helper>". `09-tools/memory-mirror.py`
  does this for claude-mem. Employer project memories and context may live in the workspace once the
  repo is private. Employer code, files, deep links and paths stay in the employer repo. Customer
  and critical data never enter the workspace.
- **As of:** 2026-10 · **Status:** current. GitHub reports the repo private (2026-10-24), and Sean
  confirmed the employer allows its context there (2026-10-24).

## Context — what forced a choice

Two rules got in each other's way.

- [[decision-externalize-everything-to-workspace]] said nothing durable may live in an agent's
  private memory. claude-mem keeps exactly that kind of store, so read literally the rule banned it.
  In practice it ran anyway, and its notes (about 8,800 observations and 580 session summaries by
  2026-10-24) existed only on one Mac.
- [[decision-claude-employer-surface]] and [[decision-remote-sessions-both-contexts]] kept every
  employer memory out of the workspace, because the repo was public. So the context from employer
  work was lost between sessions, or stranded in one tool.

Sean said (2026-10-24): there should be no limit on where work is done or where memories are kept.
The memories and context matter in both personal and employer work. The one limit: employer
repo-specific content stays in its own repo, and customer or critical data stays out of the
workspace.

## Decision — what we chose

1. **Memory helpers are allowed on every surface.** claude-mem, a tool's built-in memory, or any
   later helper may keep its own store.
2. **The workspace still holds everything durable.** What a helper captures is mirrored into the
   workspace. Each mirrored record says which helper also stores it. The helper's store is a second
   copy, never the only one.
3. **What gets mirrored: summaries and saved notes.** For claude-mem these are session summaries and
   notes saved on purpose (`save_memory`, marked "Manual memory"). The automatic per-tool
   observations are not mirrored.
   - **The workspace runs it, not any one tool.** The helpers are declared in
     `02-shared-references/memory-helpers.json`; `09-tools/memory-mirror.py` reads that table and
     runs in the nightly fold phase on every device and surface. A device without a helper's store
     skips it. They are many and small, and the summaries already carry what
   they found.
4. **Where it goes:** `06-context/agent-memory/<helper>/<project>/YYYY-MM.md`, one file per project
   per month, with a generated `README.md` index. This is long-term memory in
   [[decision-memory-tiers]] terms: queried on demand, never loaded at session start.
5. **The workspace repo becomes private.** `snds/workspace` changes visibility on GitHub (Sean's
   step). The workspace's context profile then reads `visibility: private`, and
   [[decision-public-residual-detail]] stops applying to it.
6. **Employer project memories and context may live in the workspace.** That includes what was
   learned, what was decided and why, and what is next. The mirror writes nothing, personal or
   employer, until GitHub confirms the repo is private: summaries can carry machine detail that
   [[decision-public-residual-detail]] keeps out of a public repo.
7. **Employer repo-specific content stays in its repo.** Code, files, deep links (PR, issue, file)
   and file paths inside an employer repo do not move into the workspace. The mirror masks them with
   the same rules the employer-substance check (H25) uses, so H25 keeps guarding the vault unchanged.
8. **Customer and critical data never enter the workspace.** The mirror drops any record that
   matches the machine-local held term list (`~/.config/snds-workspace/held/memory-mirror-deny.txt`), drops claude-mem records typed as security alerts or sensitive,
   and masks email addresses, phone numbers and anything shaped like a secret.
9. **Unchanged walls:** no personal-workspace content goes into an employer repo; workspace content
   is not pasted into employer surfaces; `centric-engineering` conduct, identity and one credential
   per repo stay as they were.

## Rationale — why, and what we rejected

- **Mirror, not ban.** Banning helpers was already failing in practice, and the helpers are useful
  for recall. Mirroring keeps the workspace as the source of truth and loses nothing.
- **Summaries and saved notes, not every observation.** Thousands of small files would break the
  workspace's token-frugality rule and bury the useful part.
- **Private repo, not a split store.** Splitting employer memories into a held folder or a second
  repo would scatter one thread of context across places. A private repo keeps one store. Rejected
  alternative: keep the repo public and hold employer memories locally. That loses them on other
  devices.
- **Mask, don't trust.** Helpers write whatever they see. A scrubber at the mirror boundary is the
  only place this rule can be enforced for every helper.

## Consequences — what this commits us to

- Sean confirmed (2026-10-24) that the employer allows its context in this private repo on his
  personal GitHub account.
- Anything pushed while the repo was public may already be copied. Going private only protects what
  comes after.
- A new memory helper needs a row in `memory-helpers.json` and a reader in `memory-mirror.py` before
  it counts as mirrored.
- The held term list is machine-local and never tracked. It must be kept on each device that runs
  the mirror; an empty list filters nothing by name.
- GitHub's free plan limits Actions minutes on private repos, and the workspace runs seven workflows.
