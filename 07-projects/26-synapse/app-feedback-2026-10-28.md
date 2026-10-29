# App feedback — 2026-10-28

_Sean's notes on the desktop app, given in a Claude Code session on 2026-10-28 with six screenshots (Home's draft dialog, Health's draft dialog, the Health header and workspace menu, a Health row, the "Needs your decision" group, the Domains & skills request field). Each note is a work item in [checklist.md](checklist.md) under the goal "App feedback, 2026-10-28"; the Unicron notes are also on the [Unicron baton](../29-unicron/SESSION-STATE.md) as inbound asks. Recorded by Claude Opus 5.5 · Claude Code · Work MBP._

## 1. Drafting and fixing with an agent <a name="f-agent-fixes"></a>

- **Bulk fixes say less.** <a name="f-bulk-fix"></a> A long batch dialog listing every file and every change is too much to read. For a bulk fix (across categories, such as "Fixes Claude can draft 80"), the dialog just says that the fixes will be made, committed and merged. Its button reads "Fix [#]".
- **Drafting is for one item or one category.** <a name="f-draft-scope"></a> "Draft [#]" stays only on a single item or a single category, where you review each change.
- **Plain "what changes" text.** <a name="f-plain-change"></a> On a single item or category, say what changes in a short, plain sentence. Do not cite reference notes such as "Fix the marker (model §7.1)".
- **Cost limits move to Settings.** <a name="f-cost-settings"></a> The per-file and total dollar limits become a min–max setting in Settings, not fields on the dialog.
- **A cost check before the run.** <a name="f-cost-interstitial"></a> Before a run starts, an interrupting dialog says how many tokens it will likely use and what that will likely cost. The estimate and its notation do not depend on which agent runs it. It links to the Settings for the cost limits.

## 2. App shell and navigation <a name="f-shell"></a>

- **A top control bar.** <a name="f-top-bar"></a> Search, the workspace picker and the brand move into a bar across the top. Today the window's traffic-light controls crowd the workspace picker and cut its name short.
- **Page headers stay in the content area.** <a name="f-page-header"></a> Each page or section heading stays with its content, separate from the top bar. The header gains a way back to the previous page or section.
- **Open the thing in place.** <a name="f-open-in-place"></a> When an action would take you to another page just to open a sheet or dialog, open that sheet or dialog where you are. Offer a way to review the source item; that link then goes to its page with the same sheet or dialog open.

## 3. Health <a name="f-health"></a>

- **A row component with an optional button.** <a name="f-health-row"></a> The row hover stops short where some rows have a button and others don't. Make the row one component: the whole row highlights and clicks as it does today, and a button sits inside it, hidden by a prop. Clicking the button runs its action without triggering the row click.

## 4. Graph <a name="f-graph"></a>

- **A fuller legend.** <a name="f-graph-legend"></a> Explain node colours and node sizes as well as the lines.
- **Show or hide each legend type.** <a name="f-graph-legend-toggle"></a> Each kind in the legend can be hidden or shown.
- **Collapse the legend into the toolbar.** <a name="f-graph-legend-collapse"></a> The legend can fold into a toggle in the toolbar at the top.
- **Graph/list as an icon toggle.** <a name="f-graph-view-toggle"></a> The two views are one toggle button with icons only.
- **Flatten and filter as icon buttons.** <a name="f-graph-icon-buttons"></a> Hide their labels, and hide the select arrow on filter.
- **Find a file with type-ahead.** <a name="f-graph-find"></a> Results show as you type, and every file with that name is highlighted on the graph. Results open in a sheet with no background blur. Hovering a result highlights its node and its parent or children, and dims the rest, as the graph does today.

## 5. Domains & skills <a name="f-domains"></a>

- **Remove the request field.** <a name="f-domains-field"></a> The "Type a request to see what it loads" field at the top isn't clear. Remove it.

## 6. Library <a name="f-library"></a>

- **A new file panel.** <a name="f-library-panel"></a> With a file selected, the panel always shows the outline (table of contents). Below it sit controls for what are tabs today. Each opens a floating flyout beside its control, with a close button, that also closes on a click outside. This gives the content more room and a wider maximum width.

## 7. Unicron (the shared design system) <a name="f-unicron"></a>

- **Menus sized apart from their trigger.** <a name="f-u-menu-width"></a> A select's or dropdown's list can be wider or narrower than the control that opens it, within a minimum and maximum width so it never gets too long.
- **Wider dialogs.** <a name="f-u-dialog-width"></a> Dialogs are too narrow for their content. Set minimum and maximum widths, and rules for when a very narrow dialog is allowed.
- **Click outside to close.** <a name="f-u-outside-dismiss"></a> Dialogs, panels, panes and sheets close on a click on the background behind them. A prop controls it, and closing is the default.
- **Sticky footers.** <a name="f-u-sticky-footer"></a> Footer controls everywhere have a prop that keeps them stuck to the bottom of their container, so scrolling never hides them.
