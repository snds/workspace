# Checklist — Synapse

_Work items ([plan 13](https://github.com/snds/synapse/blob/main/docs/plan/13-session-handler.md) §4). The first four moved from the baton's Open decisions field on 2026-10-28, on Sean's confirmation._

## Goal: Stage 3 exit tests pass <!-- sy:goal id=g-stage3 -->

- [ ] Send the two wsx fix-backs: its conventions template's example links read as dangling; its registry's clock time <a name="i-wsx-fix-backs"></a> <!-- sy:item id=i-wsx-fix-backs goal=g-stage3 -->
- [ ] Snapshot and scan a source's git-ignored files when it isn't a git repository (U5's open item) <a name="i-u5-ignored-files"></a> <!-- sy:item id=i-u5-ignored-files goal=g-stage3 -->

## Goal: Workspace upkeep <!-- sy:goal id=g-upkeep -->

- [ ] Trim the five oversized batons, each in its own session: 18-bootstrap-generator 40 KB, 28-lockdown 21 KB, 25-fontface 18 KB, 19-workspace-brain 15 KB, 24-mailbird 12.4 KB <a name="i-trim-batons"></a> <!-- sy:item id=i-trim-batons goal=g-upkeep -->

## Goal: Stage 4 <!-- sy:goal id=g-stage4 -->

- [ ] Read Jira tickets, not just list them as links <a name="i-jira-read"></a> <!-- sy:item id=i-jira-read goal=g-stage4 needs=stage-4-credentials status=waiting -->

## Goal: App feedback, 2026-10-28 <!-- sy:goal id=g-feedback-1028 -->

_Sean's notes in full: [app-feedback-2026-10-28.md](app-feedback-2026-10-28.md)._

- [ ] Bulk fixes: a short dialog that says the fixes will be made, committed and merged, with a "Fix [#]" button; "Draft [#]" only for one item or one category ([notes](app-feedback-2026-10-28.md#f-bulk-fix)) <a name="i-fb-bulk-fix"></a> <!-- sy:item id=i-fb-bulk-fix goal=g-feedback-1028 -->
- [ ] One item or category: say what changes in a plain sentence, with no reference notes like "model §7.1" ([notes](app-feedback-2026-10-28.md#f-plain-change)) <a name="i-fb-plain-change"></a> <!-- sy:item id=i-fb-plain-change goal=g-feedback-1028 -->
- [ ] Move cost limits to a min–max setting; before a run, a cost check dialog with agent-neutral token and dollar estimates and a link to that setting ([notes](app-feedback-2026-10-28.md#f-cost-settings)) <a name="i-fb-cost"></a> <!-- sy:item id=i-fb-cost goal=g-feedback-1028 -->
- [ ] A top control bar for search, the workspace picker and the brand, clear of the window controls ([notes](app-feedback-2026-10-28.md#f-top-bar)) <a name="i-fb-top-bar"></a> <!-- sy:item id=i-fb-top-bar goal=g-feedback-1028 -->
- [ ] Page headers stay in the content area and gain a way back ([notes](app-feedback-2026-10-28.md#f-page-header)) <a name="i-fb-page-header"></a> <!-- sy:item id=i-fb-page-header goal=g-feedback-1028 -->
- [ ] Open sheets and dialogs where you are, with a link to review the source item ([notes](app-feedback-2026-10-28.md#f-open-in-place)) <a name="i-fb-open-in-place"></a> <!-- sy:item id=i-fb-open-in-place goal=g-feedback-1028 -->
- [ ] Health: one row component with an optional button; full-width hover; the button doesn't trigger the row ([notes](app-feedback-2026-10-28.md#f-health-row)) <a name="i-fb-health-row"></a> <!-- sy:item id=i-fb-health-row goal=g-feedback-1028 -->
- [ ] Graph: a fuller legend that can hide each type and fold into the toolbar; icon-only view toggle, flatten and filter ([notes](app-feedback-2026-10-28.md#f-graph)) <a name="i-fb-graph-controls"></a> <!-- sy:item id=i-fb-graph-controls goal=g-feedback-1028 -->
- [ ] Graph: type-ahead file search that highlights matches, with results in a sheet whose hover highlights each node ([notes](app-feedback-2026-10-28.md#f-graph-find)) <a name="i-fb-graph-find"></a> <!-- sy:item id=i-fb-graph-find goal=g-feedback-1028 -->
- [ ] Domains & skills: remove the request field at the top ([notes](app-feedback-2026-10-28.md#f-domains-field)) <a name="i-fb-domains-field"></a> <!-- sy:item id=i-fb-domains-field goal=g-feedback-1028 -->
- [ ] Library: the outline always shows, with flyout controls in place of tabs and a wider content area ([notes](app-feedback-2026-10-28.md#f-library-panel)) <a name="i-fb-library-panel"></a> <!-- sy:item id=i-fb-library-panel goal=g-feedback-1028 -->
- [ ] Unicron: menu width apart from its trigger, wider dialogs, click outside to close by default, sticky footers ([notes](app-feedback-2026-10-28.md#f-unicron)) <a name="i-fb-unicron"></a> <!-- sy:item id=i-fb-unicron goal=g-feedback-1028 needs=unicron -->
