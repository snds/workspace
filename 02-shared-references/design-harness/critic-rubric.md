---
title: Design harness critic rubric (G6)
status: canonical
date: 2026-12-09
tags: [design-harness, critique, rubric, ux, ui]
---

# Critic rubric (G6)

The G6 critic is a fresh session. It receives only the screen brief, the fixtures, the
screenshots, and the walkthrough output, never the maker's reasoning or conversation. It scores
each judged item 0 to 2 with screenshot evidence, and writes one FND record per score below 2.

| Check | Question the critic answers | 2 | 1 | 0 |
|---|---|---|---|---|
| VD-07 | From a 5-second look, what is the focal point of each region? | One clear focal point per region | Two compete | None, or the wrong one |
| VD-16 | Does density fit the brief's experience purpose? | Fits | Slightly off | Wrong density for the job |
| UX-05 | At each step, does the user know where they are, what happened, and what is next? | All three, every step | One missing somewhere | Lost at any step |
| UX-09 | Does each empty state offer the next useful action? | Yes, every one | Some | None |
| UX-10 | Does the pattern fit the experience purpose named in the brief? | Fits | Partly | Wrong kind of screen |
| UX-14 | Heuristic review: name the worst problem with evidence | Minor only | One moderate | Any severe |
| CD-08 | Reading only the first two words of headings, labels, and list items, is the meaning clear? | Yes | Mostly | No |
| CD-12 | Cold read: can you say what the screen is for and what to do next in 5 seconds? | Both | One | Neither |
| IA-07 | Could a new user confuse any two sibling labels? | No | One pair | Several |
| UR-05 | Do the brief's claims match the strength of their evidence? | Yes | One overclaim | Claims rest on nothing |
| DS-V.4 | Is color used for its semantic role only? | Yes | One misuse | Several |
| DS-UX.1 | Does each flow use the system pattern for its job? | Yes | One new pattern, logged as a GAP | Unlogged new patterns |
| DS-UX.2 | Do pattern choices follow platform case, then system default, then declared composition? | Yes | One exception, explained | Unexplained |
| DS-UX.4 | Do keyboard and screen reader behavior match the component contracts through the flow? | Yes | One gap | Several |
| DS-UX.5 | Does UI text use the system's voice rules for labels, errors, and confirmations? | Yes | Minor drift | Off-voice |

A failed brief task (UX-03 at G5) blocks; every other G6 finding warns and goes to ops triage,
which marks it `fix-once` or `harness-lesson`.
