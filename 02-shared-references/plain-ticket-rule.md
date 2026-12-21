---
title: Plain ticket rule
status: canonical
---

# Plain ticket rule

## When to follow this

Follow this rule whenever you write a Linear issue, a Jira ticket, a GitHub issue, or a GitHub pull request description. Follow it when you copy one of those items onto Linear.

## Test items

A ticket made only to test something is a test item. Start its title with `[test]`, add the label `test-item`, and log it: [[test-items-practice]].

## The shared plain shape

Write one human version first. Then fit that same version to the tool. Keep the facts, the title, and the first lines.

The four opening lines:

1. Title: the task or the problem, in plain words, short enough to read on a list.
2. First sentence: what is true now, or what the person needs.
3. Who it is for, and what done looks like. Done is something a reviewer can see.
4. Where the proof is: the Figma file, the screen, the pull request, or the conversation. Link it.

Then stop. Put extra background under a short heading only when the person who will do the work needs it.

If the team's template asks for a field, fill that field. Keep the sentences inside the field in this shape.

## How to write the words

Use plain language. Answer in the first line. One idea per sentence. Ordinary words. Expand jargon the first time you use it. Keep the depth.

State the change. Name the screen, the state, and the person before a file path or an internal code. Keep one name for one thing. Quote a person who reported a bug, and link the conversation. Stop when the job, the check, and the link are there.

A title that names a theme, such as "Checkout improvements," is too vague. Name the task. "Make Place order the only strong button on checkout" is a task.

Write "do not" when a person must not miss the instruction.

Sample after-shape:

> Title: Make "Place order" the only strong button on checkout
>
> On the checkout screen, "Place order" and "Save for later" look equally strong. Shoppers tap the wrong one.
>
> Done when a person reviewing the Figma file can see one strong button, "Place order," and a quieter "Save for later," including the error state when the card is declined.
>
> File: [checkout review frame]

## How each tool fits the same shape

Linear. The title states the task. A description is optional. Write only what the assignee needs. Quote the person who reported a bug or a request, and link the source. Open with the task. Leave the story form "As a user, I want" for a Jira team that already uses it. A design exploration can be a real issue when the outcome is named, for example "Review the empty state for saved searches."

Jira. Many employer teams still expect a story and a done list. Use the story sentence only when the team uses it, and keep it in plain words: who, what they need to do, and why. Then list the checks. Each check is a visible result. "A shopper can save an item and see it on the saved list" is a check. "Implement persistence layer" is a build step.

GitHub. The title states the problem or the change. A bug body says what happened, what should have happened, and the steps to see it, plus the screen or the version. A pull request body says why the change exists, what a person will notice, how it was checked, and what feedback is wanted. Link the related issue.

Open Engine issues that carry the label `agent-instructions` keep the engine title marker, the agent-code bracket, the pointer body, and the receipts. The outcome after the brackets, and any first lines a person will read, still use this plain shape. The brief stays in the workspace or the owning repo.

## Link every pull request to its Linear issue

Linear shows a pull request's project only through its linked issue. A pull request with no issue reads "No issue" in Reviews, and it cannot be grouped or filtered by project.

Every pull request an agent opens on a personal repo names one issue on team `SEA`:

1. Find the issue for the work. If none exists, create one in the project that owns the repo. Do not invent a project. If no project fits, ask Sean.
2. Put the ID in the pull request body. Use `Closes SEA-123` when merging finishes the issue. Use `Part of SEA-123` when the issue covers more work. The branch name may carry the ID too, such as `claude/sea-123-short-name`.
3. Check the link. The pull request shows on the issue in Linear, and Reviews shows the project. Linear moves a linked issue to Agent Working when the pull request opens. Set it to Agent Review once the pull request waits on Sean.

A small change still gets its own short issue. Do not link new work to a done issue: an open pull request can pull a done issue back into progress. The done issues titled "<Project> changes merged in <Month Year>" hold older pull requests only.

Repos map to projects by name: `snds/warpcore` is Warpcore, `snds/workspace` is Workspace Brain, and `snds/media-sentinel` belongs to Media Player.

Employer repos follow the employer tracker. Never link an employer pull request to a `SEA` issue.

## Mirrors: same title, same first lines, one status

A mirrored copy keeps the same title and the same first lines. Keep the same voice. Copy the human version. Do not rewrite it into a second description.

Linear holds the status. Write the status name that team already uses.

Use one pattern at a time for the Jira or GitHub item:

- Link only. Put the Jira or GitHub URL on the Linear issue. Sean opens the other system when he needs it. This is the pattern that matches "Linear is the board."
- Sync. Use this only while a team still has to work in both places. A synced copy keeps moving with Linear.

The other ticket is a link, or a synced copy. An unsynced copy is a second status, and the two will drift. Do not keep a Linear issue and an unsynced Jira status or GitHub column as two boards. Do not write the other system's status into the Linear title or a label.

A GitHub pull request can be linked without syncing GitHub Issues. GitHub only knows open and closed, so a finer Linear status does not fully fit. Linear's default pull-request move is In Progress, then Done. Check that automation against the status names on the team before anyone relies on it.

## Board names, lanes, and the employer wall

Copy the names the board already uses. If a workspace folder has no Linear project, say that. Do not invent a Linear project.

Say which board when a bare issue id could be misread. An id such as `SEA-5` is not unique across Linear workspaces. In chat, handoff notes, and logs, qualify it.

Employer ticket bodies stay on the employer tracker. Generalized employer summaries may live on the employer team (`CEN`). They never move into personal-team (`SEA`) items, except as generalizations for the workspace, Synapse, or Warpcore (Sean, 2026-12-19). Do not copy customer detail, an internal hostname, or an employer ticket body onto the personal board or into the workspace repo. A movement-only lane writes a pointer, a status, and receipts. The substance stays in the owning repo.

This rule does not create, edit, or comment on Linear, Jira, or GitHub items by itself. Write or mirror only when the ask is to write or mirror.

Related: [plain language](../08-knowledge/design/plain-language.md) and [user preferences](../04-preferences/user-preferences.md).
