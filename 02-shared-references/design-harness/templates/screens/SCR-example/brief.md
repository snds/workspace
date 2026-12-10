---
# Screen brief (G0). Every field is required; the evaluator refuses an empty one.
# Replace each value. Lists use "- item". Keep IDs as written in the policy's id_patterns.
id: SCR-example
nav: NAV-home                # the sitemap entry this screen is (optional; a built route with no brief fails UX-01)
origin: authored            # authored | inferred (inferred stays an assumption until a person confirms)
experience_purpose: operational   # operational | evaluation | reading | <named other>
primary_role: ROLE-example
jobs:
  - JOB-01
tasks:
  - id: TASK-SCR-example.1
    goal: Find the item that needs attention first
    step_target: 3
    walkthrough: design/screens/SCR-example/walkthroughs/task1.spec.ts   # optional: where its walkthrough lives
  - id: TASK-SCR-example.2
    goal: Update its status
    step_target: 2
  - id: TASK-SCR-example.3
    goal: Hand it to the next owner
    step_target: 3
data:
  - object: OBJ-example
    volume: typical 200, max 10000
states:
  loading: Loading your items
  empty: No items yet. Create the first one.
  error: Items could not load. Try again.
  partial: Some items could not load. Showing the rest.
  no_permission: You can view items but not change them. Ask an owner for edit access.
entry:
  - NAV-home
exit:                       # places (NAV-) or screens (SCR-) this screen leads to
  - NAV-home
failures:
  - failure: network lost while saving
    recovery: keep the edit locally and retry
cost_of_mistake: medium     # low | medium | high (high needs real-user testing before G7)
frequency: daily
device: desktop
success_measure: Time to first status change under 30 seconds, checked 2027-02-01
out_of_scope:
  - Bulk import
required_elements:            # each element may say which task it drives (IA-14); one that drives none may not belong
  - heading: Items
  - action: Update status
    drives: TASK-SCR-example.1
  - field: Search items
panels:
  - name: Attention list
    decision: Which item do I act on first?
decisions:
  - decision: Sort by due date, overdue first
    cites: [INS-0001]
  - decision: Status change happens inline, not in a dialog
    cites: [ASM-0001]
---

# SCR-example

Free notes for the designer go here. The evaluator reads only the frontmatter above.
