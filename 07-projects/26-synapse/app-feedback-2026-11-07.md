# App feedback — 2026-11-07

_Sean's notes on the desktop app, given in a Claude Code session on 2026-11-07 with thirteen screenshots (Home with the Issues panel open, the workspace menu, the severity chips, the sidebar, Home's next steps and Health card, the copy-link tooltip, an issue's detail, its "Needs your decision" note, and the agent fix run's Details dialog). Each note is a work item in [checklist.md](checklist.md) under the goal "App feedback, 2026-11-07". Sean said more notes are coming. Recorded by Claude Opus 5.5 · Claude Code · cloud._

## 1. Panels and navigation <a name="f-panels"></a>

- **Panels overlay.** <a name="f-panel-overlay"></a> Every side panel, like the Issues panel, slides over the content. It never pushes the content aside.
- **No link on the Issues panel.** <a name="f-no-panel-link"></a> Remove the copy-link button from the Issues panel. A single issue keeps its link.
- **Back from an issue.** <a name="f-issue-back"></a> Opening an issue from the Issues panel needs a way back to the list. Today the only way back is to close the panel and open it again.
- **A sidebar that collapses to icons.** <a name="f-sidebar-collapse"></a> The left sidebar can collapse to icons only. Counts become notification badges on top of the icon, as circles, not rounded rectangles.

## 2. Words and labels <a name="f-words"></a>

- **Bad grammar in UI text.** <a name="f-grammar"></a> The copy-link tooltip reads "Copy a link to this issues". Sean called the grammar horrendous. Text built from a template must agree in number ("this issue" or "these issues"), and the app's words need a grammar pass.
- **Workspace menu label.** <a name="f-menu-label"></a> "Workspaces on this device" becomes "On this device", in the all-caps overline text style.
- **Severity as an icon.** <a name="f-severity-icon"></a> The High, Medium and Low chips take too much width. Show only the icon.

## 3. Truncated text <a name="f-truncation"></a>

- **A hovercard for cut-off text.** <a name="f-hovercard"></a> Any text that is cut short shows its full text in a hovercard on hover. A hovercard works like a tooltip, but its frame has a minimum and a maximum width, so text wraps instead of running into one very long line. A hovercard can hold more than text, but this use is text only. The app has no hovercard yet. Sean's follow-up: text aligns by the language (start of the line; right-to-left comes later, at the design-system level); the card isn't tied to an edge, it floats from the pointer's spot on the trigger and stays where it opened.

## 4. Decisions and fixes <a name="f-decisions"></a>

- **A way to give the decision.** <a name="f-give-decision"></a> An issue that needs a decision must let you make it in the app, not only describe it.
- **Upkeep is not the user's decision.** <a name="f-upkeep-not-user"></a> Many "Needs your decision" issues are about how the workspace works inside (a tool manifest's honesty, a baton's size, a layout rule). Without deep knowledge of the workspace, a person can't tell how to decide, let alone decide correctly. Synapse should resolve these for the workspace and not show them to the user.
- **Copy output.** <a name="f-copy-output"></a> Output blocks, such as the fix run's Details, get a copy icon, as in Claude and other agent tools. Copying shows a short toast or a brief mark that the text is on the clipboard.
- **Send an issue to a connected agent.** <a name="f-send-to-agent"></a> An issue can be sent as a prompt to the connected agents. The agent fixes it without breaking the workspace's schema or structure, and the fix must be one Synapse can see and check, not an arbitrary change Synapse doesn't support.

## 5. Graph <a name="f-graph-1107"></a>

- **Views as one toggle group.** <a name="f-graph-toggle-group"></a> The separated view buttons become a toggle button group: when one is on, the other is off.
- **Legend behind a floating button.** <a name="f-graph-legend-fab"></a> The legend starts collapsed. Its button is a toggleable floating action button in the bottom-right corner, next to the keyboard hints.
- **Groups as spheres in 3D.** <a name="f-graph-spheres"></a> With the camera off-axis (3D), each node group gathers into a sphere inside a spherical container. Hovering it says which hub or group it is. The legend can hide the sphere visuals; the grouping stays. Flatten shows things as they are today.
