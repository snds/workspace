### 2026-11-10 — H25 false alarm in a cloud session: a signed override the machine could not verify

SessionID: 2026-11-10-cloud-h25-unverified-override
--- SESSION BLOCK ---
Date: 2026-11-10
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain), 29-unicron (read only)
Summary:
- **Asked:** the employer-substance baseline check (H25) failed on `main` at `6f1a9e0` in a cloud
  session. The task was to rewrite four flagged spots in the 29-unicron DSA comparison report.
- **Found:** `main` was not broken, and the report was not edited. Sean's signed override of
  2026-10-29 (`ovr-20261029-d6e759`) names exactly those four hits. The container had no
  `ssh-keygen`, so no ledger line could be verified, so the override allowed nothing. The check then
  said "Remove the employer content", which was the wrong instruction.
- **Proof:** after `apt-get update && apt-get install -y openssh-client`, unchanged `main` passed
  `gate_override.py check`, the baseline check, `validate-integrity.py` and `validate-links.py`.
- **Decided (Sean, 2026-11-10):** keep the report and fix the message. The gate still fails closed.
- **Did:** `gate_override.unverifiable()` lists the counts a line names when `ssh-keygen` is missing.
  `check-secrets.py --baseline-check` marks those counts, says the signature could not be checked
  here, and says to install OpenSSH before removing anything. Exit code stays 1. New content, a
  count above what a line names, and a line with no signature keep the old message. The live-tree
  test in `test-validators.py` names the same cause when it fails.
- **Still true on a cloud container:** the harness cannot go green there. Without `ssh-keygen`,
  H25 and `gate_override.py --self-test` fail by design. With git older than 2.54, `git_lanes.py`,
  `profile_resolve.py` and `test_stub_ancestor_chain` do not run to the end. Same result on `main`.
- **Next (Sean's call):** add OpenSSH to the cloud environment's setup script, so cloud sessions
  can verify overrides. Both changed tools are pinned, so each device picks them up at its next pin.
--- END BLOCK ---
