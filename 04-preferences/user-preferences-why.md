# User preferences — why each rule was set

_The stories behind the rules in [user-preferences.md](user-preferences.md), moved here word for word on 2026-11-05 to keep the session floor under budget. The rules themselves did not change. Read this file on demand, never at session start._

<a name="plain-language"></a>
## Plain language (2026-09-15)

**Worked example — the failure that set this rule.** An explanation of the unattended runner
used `--allowed-tools`, `--strict-mcp-config`, "prompt-injection path" and "lane-scoped" with
no definitions, stacked four abstract numbered points, and never said the simple thing first:
*it reads job tickets and does the work on its own, and it is switched off because a ticket
could tell it to do something harmful.* Lead with that sentence next time.

<a name="asks-context"></a>
## Questions for me (2026-11-04)

On 2026-11-04 I was given long reports on other work, then items such as "Known-SDR
screens" with no context, and I couldn't tell what they meant or what answer was wanted.

<a name="outcomes-after-result"></a>
## Report outcomes only after seeing the result (2026-11-04)

On 2026-11-04 an agent launch and its status line went out together. The launch was refused
by the permission check, so the status said work was running when it had never started. Sean has
seen the same kind of false status in other projects.

<a name="actions-ready"></a>
## Actions only when ready (2026-09-23)

On 2026-09-23 I was given publish commands as an option while wave B was still running.
I ran them, and `main` was published before the fix round landed. Early commands read as
"do this now".

<a name="one-block"></a>
## One copyable block per command (2026-09-24)

I copy each block with its copy button and paste it straight into
a terminal or an agent chat; anything else makes me retype or trim.

<a name="absolute-paths"></a>
## Full absolute paths (2026-10-12, re-stated 2026-10-13)

I paste straight into whatever terminal is open; a command that depends on
where I am fails. **Re-stated 2026-10-13** after an agent gave `~/...` paths and no `cd`
(Fontface session): this applies to every command for me, including one-liners like `gh auth
switch` whose folder doesn't matter. Start them with the `cd` to the related project anyway.

<a name="home-folder"></a>
## Home folder from devices.json (2026-10-25)

On 2026-10-25 a cloud session wrote `/Users/sean/...` commands for the Personal MBP.

<a name="run-it-first"></a>
## Run it yourself first (2026-10-14)

On 2026-10-13 I got three `workspace-doctor.sh` commands with `~/` paths and no `cd`, and
the script wasn't even executable, so none of them ran.

<a name="merge-review"></a>
## Every merge ends with the project up for review (2026-10-28)

On 2026-10-28 I was handed "rebuild the
app" and `--install-pin` as my steps.

<a name="linked-refs"></a>
## Linked references (2026-10-19)

On 2026-10-19 a project reply listed "The deep scan, then the other agent runs" with no
context and nothing to click. I couldn't tell what it meant or where it sat on the status page.

<a name="review-context"></a>
## Changes for review (2026-10-23)

Reviewing the
hub-depth flags (2026-10-23) needed the spoke each section resembled and what loads the hub;
the bare flags didn't say enough to decide.

<a name="plain-language-mechanics"></a>
## How the plain-language sentence reaches every surface

Every surface injects one standing sentence before it opens this file. That sentence is the
`rules` block in `02-shared-references/beacons.json`. `render_shims.py` writes it into the
beacons and into `00-bootstrap/dist/RULES.txt`. Session hooks print that file on any folder.
The project you have open does not carry a copy. Change the sentence in `beacons.json`, then
render. Do not paste this file into an employer repo.

<a name="linked-refs-page"></a>
## Linked references: the page side

**The page side:** status pages follow [artifact-standards.md](../02-shared-references/artifact-standards.md)
("Status pages"), checked by `09-tools/validate-status-anchors.py`. The workspace app gives every
item the same kind of link.

<a name="ui-control-or-command"></a>
## A UI control or one copy-paste command (2026-11-07)

A dashboard's Re-scan sent me to GitHub's form to pick a setting by hand, and my test run came as
prose.
