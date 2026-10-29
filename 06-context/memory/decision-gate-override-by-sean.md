---
type: decision
description: An agent may override a workspace gate (H25, the pre-push hold) only when Sean types `override <gate>` himself and then clicks Allow in the app's prompt; every override is a signed, append-only ledger line CI verifies, and the History place in Synapse shows it with his words (2026-10-29).
created: 2026-10-29
confidence: high
relations:
  builds-on: ["[[decision-memory-helpers-mirrored]]", "[[decision-claude-employer-surface]]"]
  relates-to: ["[[00-context-profiles]]"]
---

## For future agent
- **TL;DR:** Sean can say "override H25 for this file" in chat. His typed message mints a 30-minute,
  single-use grant (a prompt hook; tool output never reaches it). The agent stages the files (or, for
  files already committed, passes each with `--path` on a branch) and runs
  `$HOME/.config/snds-workspace/bin/ws-hook override apply --gate H25` with the sandbox off. Sean
  confirms: the app's Allow prompt in the default mode, or, in Auto and other modes, by typing
  `confirm <code>` from the refusal. The apply writes one signed line to
  `02-shared-references/gate-overrides.jsonl` and stages it; then commit and push as usual.
- **As of:** 2026-10 · **Status:** current once the doctor install has run on a device (hooks and
  the signing key). Tool: `09-tools/gate_override.py`.

## Context — what forced a choice

Gates refused agents outright. H25 (the employer-substance scan) blocked a comparison of Unicron with
the employer's design system that Sean wanted committed. `WS_GATE_BYPASS` counts only with no agent
in the process tree, and CI's H25 baseline may only shrink. So "override it" in chat did nothing, and
Sean had to drop to a terminal (2026-10-29).

## Decision

1. **Two human acts.** Intent: Sean's typed `override <gate>` (pasted blocks, quoted lines, code and
   messages framed as coming from another session never count). Confirmation, agent-neutral by
   default: the typed code. The guard refuses the apply command and gives a 4-character code; Sean
   types `confirm <code>` in chat (through the same prompt channel every hooked surface has), and only
   then does the command go through. The one exception is a host that reports a mode in which a person
   answers its own approval prompt: there the guard hands the decision to that prompt instead. Today
   only Claude reports one (`permission_mode: default`, which the desktop app labels **Manual**).
   There is no reliable cross-agent mode signal: modes are host-specific, Auto answers the prompt
   itself (the first real use, 2026-10-29), and an unknown or missing mode means the code. The
   app's own notes around his typing never count for either act. Without either hook, Sean runs
   `ws-hook override grant --gate G --reason "..."` in a plain terminal (human-only).
2. **The record.** One line per override: gate, files with the rule and count above what was allowed,
   Sean's words (employer references masked), device, surface, session, time, and how he confirmed
   it (`confirm`: `code`, `host-prompt` or `terminal`; `mode` only when the host reported one). That
   field is the agent-neutral signal: it records what actually happened, not what the host claims.
   Commit and PR come from git history. Refusals and uses also go to the local `receipts.jsonl`;
   Synapse shows the ledger only, each item with its own where and how.
3. **Signed.** Each line is signed with a device key in `control/` (agents may not read or write
   there). Public keys are in `02-shared-references/override-signers`, added by
   `ws-hook override keygen`, which Sean runs once per device in a plain terminal.
4. **CI.** The H25 check allows the baseline plus verified ledger counts. The baseline file never
   grows. An unsigned or forged line allows nothing. `gate_override.py check` verifies every line,
   keeps the ledger append-only, and refuses a range that both changes the signers and adds lines.
5. **History.** Synapse's History place reads the ledger (`gate_override.py list --json`) and shows
   each override with Sean's words, its commit and whether it is signed.
6. **Scope.** v1 covers H25 and the pre-push hold. Grants carry a gate id, so other gates opt in one
   at a time. The employer-repo checks (I1, I3) are not overridable; nothing is written into an
   employer repo.

## Residual

An agent that deliberately turns the sandbox off, reads `control/` and disguises the apply command
can still sign a line. The same class is declared for the existing lanes (H15 R6, CI). The prompt
hook cannot tell a message another session sent from Sean's typing; the Allow click covers that.
