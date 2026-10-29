# Held out from review agents

Sean's own verdicts on visual QA rounds, written before he read any report. They're the answer key for later rounds, so they're sealed: no review agent may read them, or its report is no longer independent ([lead-visual-qa](../../../03-skills/lead-visual-qa/SKILL.md), [trial §13](../visual-qa-trial.md#13-your-round-2-notes-held-out-2026-10-28)).

| File | Holds | Sealed |
|---|---|---|
| `round2-notes.sealed` | Round 2: Sean's notes on the five surfaces, and the point-by-point comparison with the agents' findings | 2026-10-28, to the `vqa-plant` certificate |
| `round3-harness-screen-notes.sealed` | Round 3: Sean's notes on the reworked Harnesses screen (R4's answer key), and his round-2 c5 calls | 2026-10-28, to the `vqa-plant` certificate |
| `round3-comparison.sealed` | Round 3: each report against the notes, the suggested c5 calls, and the round-2 agreement and lessons moved out of the trial document | 2026-10-28, to the `vqa-plant` certificate |

Open one only at your own terminal, after the round it measures has reported:

```
python3 03-skills/visual-prove-engine/plant.py open-file 07-projects/26-synapse/held-out/round2-notes.sealed
```

The private key is in `~/.config/snds-workspace/control/`, where agent sandboxes can't read.
