### 2026-11-22 — Unicron motion layer: slices 6 to 11 merged (PR #100)

SessionID: 2026-11-22-personal-mbp-mcp-1b4238
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 (build) and Claude Fable 5.2 (close-out) · Claude Code · Personal MBP · claude-code · Personal MacBook Pro
Project(s): 29-unicron
Summary: Close-out of an old session (work done 2026-11-16; written 2026-11-22). Not yet on the Unicron baton, which stops at 2026-11-14.

- The Unicron motion layer is complete. Slices 1 to 5 merged earlier as snds/unicron #91, #93, #94, #95, #98. Slices 6 to 11 merged as one PR, [snds/unicron#100](https://github.com/snds/unicron/pull/100), on 2026-11-16 (merge commit `42517d4`, CI green: verify, motion, design-detect). The branch had Unicron 1.1 merged in first (`c585e9a`).
- What #100 added: a 1px press on Button, IconButton and a lone Toggle (`motion-push`); a fading Checkbox mark; one sliding indicator on line Tabs; Progress that scales instead of changing width; StatusOrb's needs-you ping as a scaled ring; phone sheet drag physics (release speed, overpull, spring settle) with helpers in `@unicron/ui/motion` (`releaseVelocity`, `shouldDismiss`, `releaseShare`, `rubberBand`); toasts leaving on `--motion-fast`; a new `RollingNumber`; an opt-in `motion-expressive.css` behind `data-motion="expressive"`; the motion page.
- The motion page is `docs/09-motion.md` (1.1 took 08 for its migration guide).
- Decisions Claude made alone, each listed in the PR body and easy to reverse: press is a 1px push, not a scale; the checkbox mark fades instead of drawing; the sheet stays on Base UI's Dialog, not Drawer (Drawer would be breaking); `tw-animate-css` is kept but deprecated until the next major; no ripple; the expressive press does not bounce; segmented Tabs get no sliding indicator.
- Licence rule still stands: the purchased motion pack is private; no pack text or demo code in the public repo.
- Not verified: the motion at real speed by eye, and the sheet drag on a real touch screen (tests used a mouse at phone size).
- Left in place, not deleted: worktree `~/Projects/unicron/.claude/worktrees/unicron-motion-plan-58d7e1` and branch `claude/motion-slices-6-11` (merged; safe for Sean to remove).
Next: Sean: look at the motion at real speed and try the sheet drag on a phone. Remove `tw-animate-css` in the next major. Revisit Drawer when a second part needs snap points. The Unicron baton (29-unicron/SESSION-STATE.md) still needs a one-line motion entry.
--- END BLOCK ---
