---
title: Linear board names
spec_version: "1.0"
status: canonical
---

# Linear board names

Read the live team before naming a status or a project. This file is the names from 16 December 2026.

## The rule

Copy the names the team already has. Do not translate one team's names into the other team's names. Do not create a Linear project because a workspace folder, a repository, or a request uses that name. If the project is not already on the board, say that the effort has no Linear project, and leave the choice to Sean.

Before naming a status or a project, read the live team. A note written earlier can be stale.

## Boards

A Linear team is the board. Both teams are in the same workspace.

| Team | Key | Board |
| --- | --- | --- |
| Sean Sands | `SEA` | Personal work |
| Centric | `CEN` | Employer work |

Personal issues stay on `SEA`. Employer issues stay on `CEN`. Do not file a new employer project or issue on `SEA`.

An issue id is unique only with its team. `SEA-5` and `CEN-1` name different boards. When the board is not already clear, write the team with the id.

## Issue statuses

Use the status name the team actually has. Do not write `Todo`, `In Progress`, or `Done` on team `SEA`. Do not write `Standing`, `Some Day`, `Agent Todo`, `Agent Working`, `Agent Needs Input`, `Agent Review`, or `Agent Done` on team `CEN`.

Set the status on purpose when an issue is created. Do not leave the team's default.

### Team SEA

These are the names `list_issue_statuses` returned for team `SEA`.

| Status Sean sees | What it is for |
| --- | --- |
| `Standing` | Durable setup and parked personal pointers. A new issue with no status lands here. It is not ready to pick up. |
| `Some Day` | Parked work. The spelling is `Some Day`. |
| `Agent Todo` | Work an agent runner may claim. |
| `Agent Working` | An agent has the work. |
| `Agent Needs Input` | Waiting on a person. |
| `Agent Review` | The work looks done, and a person still has to judge it. This status is started, not completed. |
| `Agent Done` | Finished. |
| `Canceled` | Dropped. |
| `Duplicate` | Duplicate. |

Team `SEA` has no issue status named `Backlog`, `Todo`, `In Progress`, `In Review`, or `Done`.

`Agent Review` is not the same as `Agent Done`.

New personal pointer issues on this board are `Standing`, or `Some Day` when the work is parked. They do not carry the `agent-instructions` label unless the issue is meant for the agent queue. That label's spelling stays exact.

### Team CEN

These are the names `list_issue_statuses` returned for team `CEN`. The team kept the statuses it already had. They were not renamed to the personal engine names.

| Status Sean sees | What it is for |
| --- | --- |
| `Backlog` | Not started, or dormant. |
| `Todo` | Waiting to be picked up. |
| `In Progress` | Work is underway. |
| `In Review` | Waiting on a review. |
| `Done` | Finished. |
| `Canceled` | Dropped. |
| `Duplicate` | Duplicate. |

Team `CEN` has no issue status named `Standing`, `Some Day`, `Agent Todo`, `Agent Working`, `Agent Needs Input`, `Agent Review`, or `Agent Done`.

Pointer issues on this team are `Todo` when they wait on Sean, and `Backlog` when the effort is dormant. They do not carry the `agent-instructions` label, and they are not the personal engine queue.

## Project status is a different word

Project status is not issue status. On this workspace the project statuses in use are `Backlog`, `Planned`, and `In Progress`. There is no project status named `Paused`.

A workspace README word such as `building`, `planning`, `active`, `paused`, or `archived` is a different field. Write the Linear project status as the name on the board. If the workspace word differs, write both and say they differ.

`In Progress` can be a project status on either team. On team `CEN` it can also be an issue status. Say which field you mean. `Backlog` is a project status on both teams, and an issue status on team `CEN` only.

## Do not invent a Linear project

A workspace folder is not a Linear project. A repository is not a Linear project. Look the project up on the live board.

If the lookup finds the project, use that project's name and its durable id, such as `P-SEA-2` or `P-CEN-31`. Copy the project status name the board shows.

If the lookup finds none, say that the effort has no Linear project. Do not create one. Do not write "the Linear project for" a name that is not on the board.

On this read, every listed project was on team `SEA` or team `CEN`. The tracked folder `07-projects/31-browser` had no Linear project. That is an example, not a closed list. Check the board.

Do not merge two projects because their names are close. `Centric Design System` and `Centric PLM Design System` are separate projects until Sean says they are the same effort.

## Employer pages stay pointers

A Centric project page and a Centric issue stay a pointer. The page may name the effort, the Linear project, the status, and a repository or workspace link.

Do not put customer detail, an internal hostname, or another tracker's ticket body on that page. Do not paste an employer ticket body into a reply that is describing the board.

Personal engine issues that were already on `SEA` stay where they are. New employer work goes on `CEN`.

## What to copy

When a reply or a page names Linear work, copy only what the board already has:

1. The team. `SEA` or `CEN`.
2. The project name and id, if that project exists. If it does not, say so.
3. The project status, as the name on the board.
4. The issue id and the issue status name that team uses.
5. The links that are already the pointer: plan, workspace page, design file, pull request, or the other tracker's URL.

Leave cycles off. Neither team has cycles. Do not invent a project label. The labels already on the workspace are `App`, `Design system`, `Tool`, `Game`, `Demo`, `Workspace`, `Research`, `Prototype`, and `Planning`.
