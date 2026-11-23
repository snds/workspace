# Asks — Synapse
<!-- sy:asks decisions="checkout:docs/plan/decisions.md" -->

_Open questions waiting on a person ([plan 14](https://github.com/snds/synapse/blob/main/docs/plan/14-open-decisions.md)). Moved from the baton's Open decisions field on 2026-10-28, on Sean's confirmation; the field as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-28-the-open-decisions-field-as-it-stood). `since` is the date the question was first raised where the baton or plan records it, else 2026-10-28. `decide_by` is the date a question should be settled by; asks over 14 days old got 2026-12-05 on 2026-11-21 (doc-pack adoption)._

- [ ] Create the Linear "Warpcore" OAuth app (client credentials on) and run `sy-access signin linear-app --linear-app <client id>` ([L8.11](https://github.com/snds/synapse/blob/main/docs/stage-l/linear-app-token.md)) <a name="a-linear-app"></a>
  <!-- sy:ask id=a-linear-app kind=do who=sean since=2026-11-22 decide_by=2026-12-05 -->
- [x] Obsidian Copilot's agent can write files on its own, which skips review: turn off its write tools, or keep it? ([L8.14](https://github.com/snds/synapse/blob/main/docs/stage-l/obsidian-side-by-side.md)) <a name="a-copilot-agent"></a>
  <!-- sy:ask id=a-copilot-agent kind=decide who=sean since=2026-11-22 decide_by=2026-12-05 answered=2026-11-23
       answer="turned off its write tools (writeFile, editFile, updateMemory); obsidian.agent-runner's Medium finding cleared, saved memory (Low) left on" by=sean via=session
       options="turn off its write tools | turn off the agent | keep it as it is"
       rec="turn off its write tools and start coding agents from Warpcore, so changes go through review and sessions are visible" -->
- [x] K4 · Synapse.app's screens: fold the brain screens into Warpcore ("What the project knows" and Settings), keep Synapse.app until Warpcore matches them, and retire its Coordination and Devices places? Depends on Warpcore's [K1](https://github.com/snds/warpcore/blob/claude/warpcore-agent-chat-analysis-1219f8/ASKS.md#k1) (decide by 2026-11-28) (written as [D277](https://github.com/snds/synapse/blob/docs/doc-pack-adopt/docs/plan/decisions.md#d277)) <a name="a-k4-synapse-app-screens"></a>
  <!-- sy:ask id=a-k4-synapse-app-screens kind=decide who=sean since=2026-11-21 answered=2026-11-21
       answer="Synapse.app stays as the brain's management app and tray service; only its Coordination and Devices places move to Warpcore" by=sean via=session
       options="fold into Warpcore, keep Synapse.app until parity, then retire its coordination places | keep Synapse.app as a full manager beside Warpcore | retire Synapse.app now"
       rec="fold into Warpcore, keep Synapse.app until parity: one app for the person, and no gap while Warpcore catches up. Keeping both means two places showing the same notes and settings; retiring now loses the brain screens until Warpcore builds them"
       decide_by=2026-11-28 refs="https://github.com/snds/warpcore/blob/claude/warpcore-agent-chat-analysis-1219f8/docs/research/2026-11-21-agent-surfaces/synapse-integration.md" -->
- Warpcore owns K1–K3 (the coordinator/brain split, flipping its D1, and context claims): [Warpcore ASKS.md](https://github.com/snds/warpcore/blob/claude/warpcore-agent-chat-analysis-1219f8/ASKS.md#k1). Synapse's new work waits on them.
- [x] Approve plan 13's proposals P1–P12, to be written into decisions.md as D156 and up (written as D165–D176) <a name="a-plan13-proposals"></a>
  <!-- sy:ask id=a-plan13-proposals kind=answer who=sean since=2026-10-27
       rec="approve as written; §16 records your answers that shaped them" answered=2026-11-02
       answer="P1–P12 approved" by=sean via=session -->
- [ ] Research supply on T1c: use the compiled fill (plan 10)? <a name="a-t1c-research-fill"></a>
  <!-- sy:ask id=a-t1c-research-fill kind=decide who=sean since=2026-10-22 decide_by=2026-12-05
       options="use the compiled fill | keep the current supply" -->
- [x] Confirm or change D101–D105 (work proceeds on them) <a name="a-d101-d105"></a>
  <!-- sy:ask id=a-d101-d105 kind=answer who=sean since=2026-10-18 answered=2026-11-02
       answer="D101–D105 confirmed" by=sean via=session -->
- [ ] Archive project 18 once every wsx promise is met (C12)? <a name="a-archive-project-18"></a>
  <!-- sy:ask id=a-archive-project-18 kind=answer who=sean since=2026-10-18 decide_by=2026-12-05 -->
- [ ] Delete the second roadmap page published by mistake (https://claude.ai/artifact/WtUJxDS3VVRYff15S53K5c)? <a name="a-delete-roadmap-page"></a>
  <!-- sy:ask id=a-delete-roadmap-page kind=answer who=sean since=2026-10-18 decide_by=2026-12-05 -->
- [ ] Where are updates published? The repo is private, so its releases can't serve the updater <a name="a-updates-published"></a>
  <!-- sy:ask id=a-updates-published kind=decide who=sean since=2026-10-18 decide_by=2026-12-05
       options="a public releases repo | a Cloudflare bucket | a Pages site" -->
- [ ] The public name (the trademark check isn't done) <a name="a-public-name"></a>
  <!-- sy:ask id=a-public-name kind=decide who=sean since=2026-10-28 decide_by=2026-12-05 -->
- [x] Generator engine (settled by [D101](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d101)) <a name="a-generator-engine"></a>
  <!-- sy:ask id=a-generator-engine kind=decide who=sean since=2026-10-28 answered=2026-11-02
       answer="generator engine: settled by D101" by=sean via=session -->
- [ ] Plugin runtime <a name="a-plugin-runtime"></a>
  <!-- sy:ask id=a-plugin-runtime kind=decide who=sean since=2026-10-28 decide_by=2026-12-05 -->
- [ ] python-cross-platform-gui: a spoke or a project skill? <a name="a-python-gui-home"></a>
  <!-- sy:ask id=a-python-gui-home kind=decide who=sean since=2026-10-28 decide_by=2026-12-05
       options="a spoke | a project skill" -->
- [ ] Fix the SessionStart hook's fallback card: .claude/hooks/dispatcher.py still parses only "## Session history" (hooks are write-protected from agents) <a name="a-hook-fallback-card"></a>
  <!-- sy:ask id=a-hook-fallback-card kind=do who=sean since=2026-10-28 decide_by=2026-12-05 -->
- [ ] Try resuming to the cloud (claude --cloud) once; it's built but untried, because a test starts a real cloud session <a name="a-try-cloud-resume"></a>
  <!-- sy:ask id=a-try-cloud-resume kind=do who=sean since=2026-10-24 decide_by=2026-12-05 -->
- [ ] Apple Developer Program: Sean emailed Apple support <a name="a-apple-developer"></a>
  <!-- sy:ask id=a-apple-developer kind=wait who=apple since=2026-10-28 decide_by=2026-12-05 -->
- [ ] The six contract requests sent to the externals session (D108): bind the apply to the reviewed pin, structured plan entries with the tracked change, a spec version, a write lock, self-test as JSON, a tool manifest <a name="a-externals-contract"></a>
  <!-- sy:ask id=a-externals-contract kind=wait who=externals-session since=2026-10-19 decide_by=2026-12-05 -->
- [x] Approve, change or decline the checkpoints proposal for plan 13 (C1–C4): [checkpoints-proposal_2026-11-12](notes/checkpoints-proposal_2026-11-12.md) (written as D212–D215) <a name="a-checkpoints-proposal"></a>
  <!-- sy:ask id=a-checkpoints-proposal kind=answer who=sean since=2026-11-12
       rec="approve C1–C4; the facts half can start in W1" answered=2026-11-12
       answer="Approve C1–C4" by=sean via=session -->
- [ ] Spacedrive is parked as the shared file layer: look again when its five conditions are met ([the review](notes/spacebot-spacedrive-review_2026-11-12.md#spacedrive-githubcomspacedriveappspacedrive)). Its first beta was planned for 2026-11-15, so a first re-check is due <a name="a-spacedrive-recheck"></a>
  <!-- sy:ask id=a-spacedrive-recheck kind=wait who=spacedrive since=2026-11-12 -->
- [ ] Run Spacebot on Unraid as a test only, to watch its compactor and status block before building ours? <a name="a-spacebot-pilot"></a>
  <!-- sy:ask id=a-spacebot-pilot kind=decide who=sean since=2026-11-12
       options="skip it | run the pilot behind Cloudflare Access" rec="skip it; the designs are already written down" -->
- [ ] Take over nightly upkeep from the workspace timer: schedule `nightly` (fold, rebuild) and the harness on each Mac, add a commit and fast-forward push step, add a stale-baton check to project checks, and run manifest `drift` runs. Then the workspace retires `09-tools/upkeep.py` ([the recipe](../../02-shared-references/nightly-maintenance-recipe.md#the-upkeep-timer-2026-11-22)) <a name="a-upkeep-handover"></a>
  <!-- sy:ask id=a-upkeep-handover kind=do who=synapse since=2026-11-22 decide_by=2027-01-31 -->
