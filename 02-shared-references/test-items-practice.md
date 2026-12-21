---
title: Test items practice
status: canonical
description: How test items in any project tracker (Linear, GitHub, Jira, or any other) and on other surfaces get marked, logged, and cleared by checks and automations that need no agent.
created: 2026-12-21
---

# Test items practice

**Every test item gets marked in its tool and logged in one ledger. A sweep with no agent finds them, retires the due ones, and records what it did.** The ledger is [06-context/test-items.jsonl](../06-context/test-items.jsonl). The tool is `python3 09-tools/test_items.py`. The trackers it reads are in [test-item-trackers.json](test-item-trackers.json). Clearing is safe because every ledger line says how to remake the item.

Sean asked for this on 2026-12-21, in three parts:

- Track test items, and plan to clear them when testing is done or the effort that used them gets stale. They can be remade if a project resumes.
- "Cross-platform" means any project tracker like Linear: GitHub, Jira, and others. It must not be limited to those.
- It should be mechanical enough to run as checks and automations, whether or not an agent is there.
- It should need no new keys. Most of these tools already have MCP servers and sign-ins.

## What runs with no agent

| What | When | Where it runs | What it does |
|---|---|---|---|
| `test_items.py sweep` | every night | each Mac's upkeep timer (`upkeep.py`) | reads every tracker, logs, closes out, retires, commits the ledger |
| the same sweep | every night | any other device: Windows (Task Scheduler), Linux (cron), or a Mac without upkeep (launchd), set up with `job_runs.py schedule install` | the same, through the shared job runner |
| the same sweep | every day | GitHub Actions ([test-items-sweep.yml](../.github/workflows/test-items-sweep.yml)) | the same for this repo's GitHub issues, with every machine off, using Actions' built-in token |
| `test_items.py --check` and `--self-test` | every push and every harness run | CI and `workspace-harness.py` | fails on a broken ledger line, a bad tracker entry, or an employer tracker |
| the card line | every session start | `session-status.py` | "N test item(s) due to clear", read from the ledger alone |

An agent is never needed for the sweep. An agent or Sean is needed only for the two steps a script should not take alone: a hard delete, and an item on a surface with no adapter.

## The sweep, step by step

For each tracker in the config whose token is set on that machine:

1. **Find.** List every open item labelled `test-item`.
2. **Log what nobody logged.** A marked item missing from the ledger gets a line. Its clear-by date is 30 days out.
3. **Adopt.** A hand-logged line whose link matches a found item gets the tracker's key, so later sweeps can follow it.
4. **Close out.** A logged item that is no longer open and labelled is recorded as `gone`.
5. **Retire.** A due item is retired with a reversible action, and recorded as `retired` with the reason. This needs `auto_retire` on for that tracker.

A tracker with no token is skipped, not failed. A tracker that can't be reached becomes a card line, and nothing else changes for it.

## When an item is due

An open item is due when any one of these is true:

1. Its `clear_by` date has passed. The default is 30 days after it was made.
2. Its project's README status is paused, done, or archived. The effort ended.
3. Its project's baton has not changed for 21 days. The effort went stale. This is the same rule the upkeep uses for stale batons.

If the test finishes early, run `test_items.py done <id>`. The item is due at once, and the next sweep retires it.

## Any tracker can join

There are two open doors, and neither needs a change to the Python.

1. **The `mcp` adapter**, for any tool with an MCP server: Linear, Atlassian (Jira), Asana, Notion, and most others now. It calls the tool's own MCP server through the [MCPorter](https://github.com/steipete/mcporter) CLI. Linear is set up this way. A Jira example sits in the config, switched off.
2. **The `command` adapter**, for anything else: GitLab, Azure Boards, a self-hosted tracker, or a tool that doesn't exist yet.

An `mcp` entry names the server, the tool that lists items, and the tool that retires one. The Asana names below are an illustration; check a server's real tool names with `mcporter list <server> --schema` before you switch an entry on.

```json
{
  "name": "asana",
  "adapter": "mcp",
  "context": "personal",
  "enabled": true,
  "server": "https://mcp.asana.com/sse",
  "find_tool": "search_tasks",
  "find_args": {"tag": "{label}"},
  "list_key": "tasks",
  "retire_tool": "update_task",
  "retire_args": {"task_id": "{key}", "completed": true},
  "auto_retire": true
}
```

The list tool's rows need an `id` and a `url`. Rows whose `state_field` is completed or canceled are skipped.

A `command` entry looks like this:

```json
{
  "name": "asana",
  "adapter": "command",
  "context": "personal",
  "enabled": true,
  "token_env": "ASANA_TOKEN",
  "find": "python3 path/to/asana-test-items.py find --tag {label}",
  "retire": "python3 path/to/asana-test-items.py retire {key}",
  "auto_retire": true
}
```

The `find` command prints a JSON list: `[{"key": "…", "title": "…", "url": "https://…"}]`. The `retire` command takes `{key}` (and `{url}`) and makes one reversible change, such as archive or close. It exits non-zero on failure. Any language works, and the tool's own CLI works too.

If a tool has no API at all, log its test items by hand with `add`. The ledger date and the card line still cover them.

## Mark it in the tool

Use the same marks everywhere, so one search in any tool finds every test item, logged or not.

- Start the title or name with `[test]`.
- Add the label or tag `test-item`. Use a workspace-wide label where the tool has one.
- Put the ledger id (`t-YYYYMMDD-short-name`) in the description, when you logged it by hand.

| Tool | Label or tag | One search finds them all | What `retire` does | Can it be undone? |
|---|---|---|---|---|
| Linear | workspace label `test-item` | filter: label is `test-item` | moves the issue to canceled | yes, move it back. Deleted issues also come back within 30 days ([Linear docs](https://linear.app/docs/delete-archive-issues)) |
| GitHub | repo label `test-item` | `label:test-item is:open user:snds` | closes as not planned | yes, reopen it. A deleted issue is gone for good ([GitHub docs](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/deleting-an-issue)) |
| Jira | label `test-item` | JQL `labels = test-item` | adds `test-item-retired`, and moves to a status if `transition_id` is set | yes. A deleted work item is gone without a backup ([Atlassian KB](https://support.atlassian.com/jira/kb/restore-deleted-work-items-in-jira-cloud-using-local-backup-files/)) |
| Any other | tag `test-item` | that tool's tag filter | whatever its `retire` command does | must be yes |

A test label, status, project, or view has no label of its own. For those, the `[test]` name prefix is the mark, and they are logged by hand.

## Log it when you make it

An agent that makes a test item logs it in the same turn. The sweep is the safety net, not the plan.

```
python3 09-tools/test_items.py add --what "[test] Triage automation check" --surface linear \
  --where "https://linear.app/…/issue/…" --project 19-workspace-brain \
  --remake "New issue in Triage with label bug; watch the rule move it" \
  --clear-when "the triage rule passes twice" --made-by "Claude Opus / Claude Code / Personal MBP"
```

| Field | Meaning |
|---|---|
| `id` | made by the tool: `t-YYYYMMDD-short-name` |
| `what` | the item, as named in its tool |
| `surface` | a tracker (`linear`, `github`, `jira`, `asana`, `notion`, `trello`, `clickup`, `monday`, `other-tracker`) or another surface (below) |
| `where` | an https link, so it opens on the Macs, the Windows PC, and the iPhone |
| `project` | the `07-projects/` folder it serves, or `none` |
| `remake` | how to make it again: steps, a template, or a command |
| `clear_when` | the test or event that ends its use |
| `clear_by` | the date to clear it by |
| `made_by` | Agent · Surface · Machine, or `test-item sweep · <tracker>` |
| `tracker`, `key` | set by the sweep, so it can follow the item |

On a surface with no shell, such as a chat app or the phone, write the same fields as a copy-ready line. The next session with a shell adds it. If you forget, the sweep logs the item the next night, as long as it carries the `test-item` label.

## Hard deletes

Retiring is reversible. Deleting often isn't. So the sweep never deletes.

To delete retired items for good, an agent lists them with their links and asks Sean once for the batch. His yes covers that batch only. Then it deletes each one and records `--how deleted`. Delete a test label, status, or project only after the items that use it are gone.

If Sean says an item is still in use, move its date: `test_items.py extend <id> --clear-by YYYY-MM-DD`. If he decides it is now a real item, record `--how kept` and drop its `[test]` mark and `test-item` label.

## Remaking

When a project resumes, find its cleared lines with `grep <project> 06-context/test-items.jsonl` and follow each `remake`. Log the remade item as a new line. The old line stays as history.

## Sign-ins, not keys

Nothing here asks you to make or paste a key. Each tracker reuses a sign-in you already have.

Each tracker lists its sign-ins in `via`, in order. A device uses the first one it has, and skips the tracker when it has none. So the same config works on a Mac, the Windows PC, Linux, or Actions, with whatever each one is signed in to.

| Tracker | Sign-ins it tries, in order | Set up by `test_item_setup.py` as |
|---|---|---|
| Linear | 1. Linear's MCP server, with its own browser sign-in (OAuth, the same as connecting it to Claude). 2. A `LINEAR_API_KEY`, only if one already happens to be set. | one click on Linear's sign-in page, which opens by itself |
| GitHub | your `gh` sign-in (`gh auth token`) on any device; the built-in token in Actions, which reaches this repo's issues | none, if `gh auth login` is already done |
| any `mcp` tracker | that tool's MCP server and its browser sign-in | one click on that tool's sign-in page |

The sweep always calls MCP servers with `--no-oauth`, so a night-time run never opens a browser. When a sign-in is missing or expired, that tracker is skipped and the card says which command signs it back in.

MCPorter needs Node 24 or newer, on any OS: `npm install -g mcporter` (or `brew install steipete/tap/mcporter` on a Mac). To point the sweep at another copy, set `mcp_cli` in the tracker's entry.

Devices whose declared identity is a work one (`default_identity: centric` in [devices.json](devices.json)) never sweep personal trackers. The config's `skip_device_identities` sets this.

## Whichever device is on

Every device can run the sweep on its own schedule. They don't step on each other, because they share one run record, [06-context/job-runs.jsonl](../06-context/job-runs.jsonl), kept by `09-tools/job_runs.py`:

1. After each tracker is swept, the device appends a row: which job (`test-items:linear`), which device, when, whether it worked, and which sign-in it used.
2. Before sweeping a tracker, a device checks the record. If any device swept it in the last 20 hours, it skips that tracker. Each device still covers the trackers the others couldn't.
3. When no device has swept a tracker for about a day and a half, the session card says so, with the reason from the last try (for example, "not signed in").

## Each device sets itself up

Nothing needs to be typed on a device. `09-tools/test_item_setup.py` notices what a device lacks and fixes it, each step only when it's missing:

1. **The MCP sign-in tool.** With Node 24+ it runs `npm install -g mcporter`. Without it, it uses the OS's package manager: Homebrew on a Mac, winget on Windows (Node first, then npm). Linux without Node 24 is reported, not changed.
2. **Each tracker's sign-in.** A quick read tells whether the device is signed in. If not, the tracker's own sign-in page opens in the browser, and one click finishes it. A script never signs in for you.
3. **The nightly schedule.** A Mac with the upkeep timer already has it. Any other device gets it through Task Scheduler, launchd, or cron.

It runs at two moments, with no one starting it:

- **At every session start**, on every surface, the session card checks this device. If anything is missing, it starts the setup in the background, at most once every 12 hours, and the card says so. That covers a new device and a sign-in that lapsed. It never runs in CI, in a cloud container, on a work device, or when `WS_NO_AUTO_SETUP=1` is set.
- **Every night**, before the sweep, it runs without opening a browser. It installs and schedules what it can, and marks missing sign-ins so the next session start opens their page.

`python3 09-tools/test_item_setup.py status` shows what this device still lacks. `setup --dry-run` shows what it would do.

To set the schedule by hand instead, the scheduler command is:

```
python 09-tools/job_runs.py schedule install --job test-items-sweep --at 03:45 --commit 06-context/test-items.jsonl -- python 09-tools/test_item_setup.py nightly
```

It registers with Task Scheduler on Windows, launchd on macOS, or cron on Linux. Each run pulls first (fast-forward only), runs the sweep, records it, and commits only the ledger and the run record. `job_runs.py schedule show …` prints what it would register, and `schedule remove --job test-items-sweep` takes it out. Local CI uses the same device lookup and will add its runs to the same record.

**The one gap:** Linear and other MCP trackers aren't swept when every device is off. Their sign-ins live on a device, and Actions has none without a stored key. The card flags it if that lasts.

## Employer trackers

Employer test items never go in this ledger, and the sweep never reads an employer tracker, because employer content never lands in this workspace. In an employer tracker, such as work Jira, use only the marks: the `[test]` prefix and the `test-item` label, and that tracker's own search and automation rules. The check refuses any tracker or ledger line whose `context` is not `personal`.

## Other surfaces

The same practice covers test items outside trackers. The ledger also takes `figma`, `git-branch` (name it `claude/test-<topic>`), `claude-artifact`, `claude-doc`, `google-drive`, `google-calendar`, `gmail`, `slack`, `home-assistant`, `cloud`, `local-file`, `device`, and `other`. Any of them can get an adapter through the `command` adapter; until then, the ledger date and the card line cover them. A repo's committed test fixtures are not test items; the repo keeps them on purpose.

A test item inside this workspace may be deleted rather than archived. That is the one exception to the archive-not-delete rule, because the ledger line, with its `remake` steps, is the provenance.

## Related

- [[plain-ticket-rule]] — the shape for the tickets themselves
- [[nightly-maintenance-recipe]] — the upkeep timer that runs the sweep each night
- [[decision-test-items-tracked-and-cleared]] — why this exists
