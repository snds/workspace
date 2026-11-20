# Asks — Synapse
<!-- sy:asks decisions="checkout:docs/plan/decisions.md" -->

_Open questions waiting on a person ([plan 14](https://github.com/snds/synapse/blob/main/docs/plan/14-open-decisions.md)). Moved from the baton's Open decisions field on 2026-10-28, on Sean's confirmation; the field as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-28-the-open-decisions-field-as-it-stood). `since` is the date the question was first raised where the baton or plan records it, else 2026-10-28._

- [x] Approve plan 13's proposals P1–P12, to be written into decisions.md as D156 and up (written as D165–D176) <a name="a-plan13-proposals"></a>
  <!-- sy:ask id=a-plan13-proposals kind=answer who=sean since=2026-10-27
       rec="approve as written; §16 records your answers that shaped them" answered=2026-11-02
       answer="P1–P12 approved" by=sean via=session -->
- [ ] Research supply on T1c: use the compiled fill (plan 10)? <a name="a-t1c-research-fill"></a>
  <!-- sy:ask id=a-t1c-research-fill kind=decide who=sean since=2026-10-22
       options="use the compiled fill | keep the current supply" -->
- [x] Confirm or change D101–D105 (work proceeds on them) <a name="a-d101-d105"></a>
  <!-- sy:ask id=a-d101-d105 kind=answer who=sean since=2026-10-18 answered=2026-11-02
       answer="D101–D105 confirmed" by=sean via=session -->
- [ ] Archive project 18 once every wsx promise is met (C12)? <a name="a-archive-project-18"></a>
  <!-- sy:ask id=a-archive-project-18 kind=answer who=sean since=2026-10-18 -->
- [ ] Delete the second roadmap page published by mistake (https://claude.ai/artifact/WtUJxDS3VVRYff15S53K5c)? <a name="a-delete-roadmap-page"></a>
  <!-- sy:ask id=a-delete-roadmap-page kind=answer who=sean since=2026-10-18 -->
- [ ] Where are updates published? The repo is private, so its releases can't serve the updater <a name="a-updates-published"></a>
  <!-- sy:ask id=a-updates-published kind=decide who=sean since=2026-10-18
       options="a public releases repo | a Cloudflare bucket | a Pages site" -->
- [ ] The public name (the trademark check isn't done) <a name="a-public-name"></a>
  <!-- sy:ask id=a-public-name kind=decide who=sean since=2026-10-28 -->
- [x] Generator engine (settled by [D101](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d101)) <a name="a-generator-engine"></a>
  <!-- sy:ask id=a-generator-engine kind=decide who=sean since=2026-10-28 answered=2026-11-02
       answer="generator engine: settled by D101" by=sean via=session -->
- [ ] Plugin runtime <a name="a-plugin-runtime"></a>
  <!-- sy:ask id=a-plugin-runtime kind=decide who=sean since=2026-10-28 -->
- [ ] python-cross-platform-gui: a spoke or a project skill? <a name="a-python-gui-home"></a>
  <!-- sy:ask id=a-python-gui-home kind=decide who=sean since=2026-10-28
       options="a spoke | a project skill" -->
- [ ] Fix the SessionStart hook's fallback card: .claude/hooks/dispatcher.py still parses only "## Session history" (hooks are write-protected from agents) <a name="a-hook-fallback-card"></a>
  <!-- sy:ask id=a-hook-fallback-card kind=do who=sean since=2026-10-28 -->
- [ ] Try resuming to the cloud (claude --cloud) once; it's built but untried, because a test starts a real cloud session <a name="a-try-cloud-resume"></a>
  <!-- sy:ask id=a-try-cloud-resume kind=do who=sean since=2026-10-24 -->
- [ ] Apple Developer Program: Sean emailed Apple support <a name="a-apple-developer"></a>
  <!-- sy:ask id=a-apple-developer kind=wait who=apple since=2026-10-28 -->
- [ ] The six contract requests sent to the externals session (D108): bind the apply to the reviewed pin, structured plan entries with the tracked change, a spec version, a write lock, self-test as JSON, a tool manifest <a name="a-externals-contract"></a>
  <!-- sy:ask id=a-externals-contract kind=wait who=externals-session since=2026-10-19 -->
- [x] Approve, change or decline the checkpoints proposal for plan 13 (C1–C4): [checkpoints-proposal_2026-11-12](notes/checkpoints-proposal_2026-11-12.md) (written as D212–D215) <a name="a-checkpoints-proposal"></a>
  <!-- sy:ask id=a-checkpoints-proposal kind=answer who=sean since=2026-11-12
       rec="approve C1–C4; the facts half can start in W1" answered=2026-11-12
       answer="Approve C1–C4" by=sean via=session -->
- [ ] Spacedrive is parked as the shared file layer: look again when its five conditions are met ([the review](notes/spacebot-spacedrive-review_2026-11-12.md#spacedrive-githubcomspacedriveappspacedrive)). Its first beta was planned for 2026-11-15, so a first re-check is due <a name="a-spacedrive-recheck"></a>
  <!-- sy:ask id=a-spacedrive-recheck kind=wait who=spacedrive since=2026-11-12 -->
- [ ] Run Spacebot on Unraid as a test only, to watch its compactor and status block before building ours? <a name="a-spacebot-pilot"></a>
  <!-- sy:ask id=a-spacebot-pilot kind=decide who=sean since=2026-11-12
       options="skip it | run the pilot behind Cloudflare Access" rec="skip it; the designs are already written down" -->
