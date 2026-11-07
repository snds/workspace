# Checklist — Synapse

_Work items ([plan 13](https://github.com/snds/synapse/blob/main/docs/plan/13-session-handler.md) §4). The first four moved from the baton's Open decisions field on 2026-10-28, on Sean's confirmation._

## Goal: Stage 3 exit tests pass <!-- sy:goal id=g-stage3 -->

- [ ] Send the two wsx fix-backs: its conventions template's example links read as dangling; its registry's clock time <a name="i-wsx-fix-backs"></a> <!-- sy:item id=i-wsx-fix-backs goal=g-stage3 -->
- [ ] Snapshot and scan a source's git-ignored files when it isn't a git repository (U5's open item) <a name="i-u5-ignored-files"></a> <!-- sy:item id=i-u5-ignored-files goal=g-stage3 -->

## Goal: Workspace upkeep <!-- sy:goal id=g-upkeep -->

- [ ] Trim the five oversized batons, each in its own session: 18-bootstrap-generator 40 KB, 28-lockdown 21 KB, 25-fontface 18 KB, 19-workspace-brain 15 KB, 24-vale 12.4 KB <a name="i-trim-batons"></a> <!-- sy:item id=i-trim-batons goal=g-upkeep -->

## Goal: Stage 4 <!-- sy:goal id=g-stage4 -->

- [ ] Read Jira tickets, not just list them as links <a name="i-jira-read"></a> <!-- sy:item id=i-jira-read goal=g-stage4 needs=stage-4-credentials status=waiting -->

## Goal: App feedback, 2026-10-28 <!-- sy:goal id=g-feedback-1028 -->

_Sean's notes in full: [app-feedback-2026-10-28.md](app-feedback-2026-10-28.md)._

- [x] Bulk fixes: a short dialog that says the fixes will be made, committed and merged, with a "Fix [#]" button; "Draft [#]" only for one item or one category ([notes](app-feedback-2026-10-28.md#f-bulk-fix)) <a name="i-fb-bulk-fix"></a> · done in [snds/synapse#36](https://github.com/snds/synapse/pull/36), merged 2026-10-28 <!-- sy:item id=i-fb-bulk-fix goal=g-feedback-1028 -->
- [x] One item or category: say what changes in a plain sentence, with no reference notes like "model §7.1" ([notes](app-feedback-2026-10-28.md#f-plain-change)) <a name="i-fb-plain-change"></a> · done in [snds/synapse#36](https://github.com/snds/synapse/pull/36), merged 2026-10-28 <!-- sy:item id=i-fb-plain-change goal=g-feedback-1028 -->
- [x] Move cost limits to a min–max setting; before a run, a cost check dialog with agent-neutral token and dollar estimates and a link to that setting ([notes](app-feedback-2026-10-28.md#f-cost-settings)) <a name="i-fb-cost"></a> · done in [snds/synapse#36](https://github.com/snds/synapse/pull/36), merged 2026-10-28 <!-- sy:item id=i-fb-cost goal=g-feedback-1028 -->
- [x] A top control bar for search, the workspace picker and the brand, clear of the window controls ([notes](app-feedback-2026-10-28.md#f-top-bar)) <a name="i-fb-top-bar"></a> <!-- sy:item id=i-fb-top-bar goal=g-feedback-1028 -->
- [x] Page headers stay in the content area and gain a way back ([notes](app-feedback-2026-10-28.md#f-page-header)) <a name="i-fb-page-header"></a> <!-- sy:item id=i-fb-page-header goal=g-feedback-1028 -->
- [x] Open sheets and dialogs where you are, with a link to review the source item ([notes](app-feedback-2026-10-28.md#f-open-in-place)) <a name="i-fb-open-in-place"></a> <!-- sy:item id=i-fb-open-in-place goal=g-feedback-1028 -->
- [x] Health: one row component with an optional button; full-width hover; the button doesn't trigger the row ([notes](app-feedback-2026-10-28.md#f-health-row)) <a name="i-fb-health-row"></a> · done in [snds/synapse#36](https://github.com/snds/synapse/pull/36), merged 2026-10-28 <!-- sy:item id=i-fb-health-row goal=g-feedback-1028 -->
- [x] Graph: a fuller legend that can hide each type and fold into the toolbar; icon-only view toggle, flatten and filter ([notes](app-feedback-2026-10-28.md#f-graph)) <a name="i-fb-graph-controls"></a> · done in [snds/synapse#41](https://github.com/snds/synapse/pull/41), merged 2026-10-29 <!-- sy:item id=i-fb-graph-controls goal=g-feedback-1028 -->
- [x] Graph: type-ahead file search that highlights matches, with results in a sheet whose hover highlights each node ([notes](app-feedback-2026-10-28.md#f-graph-find)) <a name="i-fb-graph-find"></a> · done in [snds/synapse#41](https://github.com/snds/synapse/pull/41), merged 2026-10-29 <!-- sy:item id=i-fb-graph-find goal=g-feedback-1028 -->
- [x] Domains & skills: remove the request field at the top ([notes](app-feedback-2026-10-28.md#f-domains-field)) <a name="i-fb-domains-field"></a> <!-- sy:item id=i-fb-domains-field goal=g-feedback-1028 -->
- [x] Library: the outline always shows, with flyout controls in place of tabs and a wider content area ([notes](app-feedback-2026-10-28.md#f-library-panel)) <a name="i-fb-library-panel"></a> · done in [snds/synapse#40](https://github.com/snds/synapse/pull/40), stacked on the Unicron 0.16.0 bump; open, not merged; flyouts are Unicron sheets until Unicron has a popover <!-- sy:item id=i-fb-library-panel goal=g-feedback-1028 -->
- [x] Unicron: menu width apart from its trigger, wider dialogs, click outside to close by default, sticky footers ([notes](app-feedback-2026-10-28.md#f-unicron)) <a name="i-fb-unicron"></a> · done in [snds/unicron#60](https://github.com/snds/unicron/pull/60), released in `@unicron/ui` 0.16.0; the app moves onto 0.16.0 (tokens 0.10.0) and uses the new props in [snds/synapse#41](https://github.com/snds/synapse/pull/41), merged 2026-10-29 <!-- sy:item id=i-fb-unicron goal=g-feedback-1028 needs=unicron -->

## Goal: App feedback, 2026-11-07 <!-- sy:goal id=g-feedback-1107 -->

_Sean's notes in full: [app-feedback-2026-11-07.md](app-feedback-2026-11-07.md)._

- [ ] Side panels slide over the content instead of pushing it ([notes](app-feedback-2026-11-07.md#f-panel-overlay)) <a name="i-fb7-panel-overlay"></a> <!-- sy:item id=i-fb7-panel-overlay goal=g-feedback-1107 -->
- [ ] Remove the copy-link button from the Issues panel; a single issue keeps its link ([notes](app-feedback-2026-11-07.md#f-no-panel-link)) <a name="i-fb7-no-panel-link"></a> <!-- sy:item id=i-fb7-no-panel-link goal=g-feedback-1107 -->
- [ ] A way back from an issue to the Issues list ([notes](app-feedback-2026-11-07.md#f-issue-back)) <a name="i-fb7-issue-back"></a> <!-- sy:item id=i-fb7-issue-back goal=g-feedback-1107 -->
- [ ] The sidebar collapses to icons, with counts as circle badges on the icon ([notes](app-feedback-2026-11-07.md#f-sidebar-collapse)) <a name="i-fb7-sidebar"></a> <!-- sy:item id=i-fb7-sidebar goal=g-feedback-1107 -->
- [ ] Fix "Copy a link to this issues" and make a grammar pass over the app's words ([notes](app-feedback-2026-11-07.md#f-grammar)) <a name="i-fb7-grammar"></a> <!-- sy:item id=i-fb7-grammar goal=g-feedback-1107 -->
- [ ] Workspace menu label: "On this device", in the overline style ([notes](app-feedback-2026-11-07.md#f-menu-label)) <a name="i-fb7-menu-label"></a> <!-- sy:item id=i-fb7-menu-label goal=g-feedback-1107 -->
- [ ] Severity shown as an icon only, not a chip ([notes](app-feedback-2026-11-07.md#f-severity-icon)) <a name="i-fb7-severity-icon"></a> <!-- sy:item id=i-fb7-severity-icon goal=g-feedback-1107 -->
- [ ] A hovercard that shows cut-off text in full, wrapping between a min and max width ([notes](app-feedback-2026-11-07.md#f-hovercard)) <a name="i-fb7-hovercard"></a> <!-- sy:item id=i-fb7-hovercard goal=g-feedback-1107 -->
- [ ] Make a decision in the app, not only read about it ([notes](app-feedback-2026-11-07.md#f-give-decision)) <a name="i-fb7-give-decision"></a> <!-- sy:item id=i-fb7-give-decision goal=g-feedback-1107 -->
- [ ] Resolve workspace upkeep issues for the workspace instead of asking the user ([notes](app-feedback-2026-11-07.md#f-upkeep-not-user)) <a name="i-fb7-upkeep"></a> <!-- sy:item id=i-fb7-upkeep goal=g-feedback-1107 -->
- [ ] A copy icon on output blocks, with a short "Copied" mark ([notes](app-feedback-2026-11-07.md#f-copy-output)) <a name="i-fb7-copy"></a> <!-- sy:item id=i-fb7-copy goal=g-feedback-1107 -->
- [ ] Send an issue to a connected agent; Synapse checks the fix ([notes](app-feedback-2026-11-07.md#f-send-to-agent)) <a name="i-fb7-send-agent"></a> <!-- sy:item id=i-fb7-send-agent goal=g-feedback-1107 -->
- [ ] Graph: the view buttons as one toggle group ([notes](app-feedback-2026-11-07.md#f-graph-toggle-group)) <a name="i-fb7-graph-toggle"></a> <!-- sy:item id=i-fb7-graph-toggle goal=g-feedback-1107 -->
- [ ] Graph: legend collapsed, opened from a floating button by the keyboard hints ([notes](app-feedback-2026-11-07.md#f-graph-legend-fab)) <a name="i-fb7-graph-legend"></a> <!-- sy:item id=i-fb7-graph-legend goal=g-feedback-1107 -->
- [ ] Graph: groups as spheres in 3D, named on hover; the legend hides the spheres ([notes](app-feedback-2026-11-07.md#f-graph-spheres)) <a name="i-fb7-graph-spheres"></a> <!-- sy:item id=i-fb7-graph-spheres goal=g-feedback-1107 -->

## Goal: Visual QA findings and Sean's round notes, still open <!-- sy:goal id=g-vqa-open -->

_Checked against `main` at `7015bd1` on 2026-10-28, from the Harnesses runs U3, R4, V2 and 2026-10-28 (reports local at `~/Projects/vqa-trial/`) and Sean's round-2 and round-3 notes, which he unsealed on 2026-10-28 to act on. Already fixed and not listed: term hover help, focus on open, coverage wording, the header summary, version chips, the four tabs, the glossary list, row focus rings._

- [x] A run held because its harness changed still offers "It meets this / It doesn't", which can't count: skip those criteria in `waitingOnYou` and add a `harness-changed` gate reason with "Why it's blocked" (F2, V2 f17) <a name="i-vqa-changed-harness"></a> · done in [snds/synapse#38](https://github.com/snds/synapse/pull/38), merged 2026-10-28 <!-- sy:item id=i-vqa-changed-harness goal=g-vqa-open -->
- [x] Trust confirmation: show what's being approved (a link to the manifest or script, or the diff since the last trusted version), scroll it into view and focus Cancel (F3, F4; Sean round 3 #7) <a name="i-vqa-trust-confirm"></a> · done in [snds/synapse#38](https://github.com/snds/synapse/pull/38), merged 2026-10-28; the diff since the last trusted version isn't built: approvals keep only hashes <!-- sy:item id=i-vqa-trust-confirm goal=g-vqa-open -->
- [x] An open sheet hides the status columns, and at 960 px leaves a list about 200 px wide: pad the content while a sheet is open; full width with a back control under about 1100 px (R4/V2 f3, f4) <a name="i-vqa-sheet-cover"></a> <!-- sy:item id=i-vqa-sheet-cover goal=g-vqa-open -->
- [x] Plain words on Harnesses: results ("Passed", "Not run"), the "judges run in H4" note, backticks; the run sheet's title is its task, with the verdict as a badge; Revoke as an outline button; a loading skeleton; times through the Region setting with "attempt N" (F7, F8, F13, f13, f15) <a name="i-vqa-harness-words"></a> · done in [snds/synapse#38](https://github.com/snds/synapse/pull/38), merged 2026-10-28 <!-- sy:item id=i-vqa-harness-words goal=g-vqa-open -->
- [x] Copy-link failure shows the raw exception: a plain sentence in `DetailSheet` and `Shell` (F15, V2 f21) <a name="i-vqa-clipboard"></a> <!-- sy:item id=i-vqa-clipboard goal=g-vqa-open -->
- [x] The sample data: actions change state, the proposal link opens its own fix, rebuilt from a real `sy harness` run, runs sorted newest first (F5, F16, R4 f7, f10) <a name="i-vqa-sample"></a> · done in [snds/synapse#38](https://github.com/snds/synapse/pull/38), merged 2026-10-28 <!-- sy:item id=i-vqa-sample goal=g-vqa-open -->
- [x] Asks belong to their project, ordered to avoid collisions, shown as a checklist with their context; a linked doc opens as a sheet scrolled to its anchor (Sean round 3 #1, #2; done in [snds/synapse#39](https://github.com/snds/synapse/pull/39), plan 14 §12) <a name="i-vqa-asks-in-project"></a> <!-- sy:item id=i-vqa-asks-in-project goal=g-vqa-open -->
- [ ] Decide who the Agent gates tab is for: keep it, or move it to Settings or the docs (Sean round 3 #5) <a name="i-vqa-gates-ia"></a> <!-- sy:item id=i-vqa-gates-ia goal=g-vqa-open -->
- [ ] Review every screen against Persona 1 in `docs/personas.md` (Sean round 3 #8, round 2's journey note) <a name="i-vqa-persona-pass"></a> <!-- sy:item id=i-vqa-persona-pass goal=g-vqa-open -->
- [ ] Unicron's 12 Button findings ([list](../29-unicron/vqa-findings-2026-10-28.md)): 1–11 and the pressed state (F17) are done in [snds/unicron#61](https://github.com/snds/unicron/pull/61), released in `@unicron/ui` 0.16.0; left: item 12, the Spinner under reduced motion, which waits on Sean <a name="i-vqa-unicron"></a> <!-- sy:item id=i-vqa-unicron goal=g-vqa-open needs=unicron ask=sean -->
