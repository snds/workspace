# Testing

## Goal

[HUMAN: what "working" means here, including failing safely and protecting private data.]

## Critical journey

[HUMAN: the one path that must never break — copy it from APP_FLOW Primary journey.]

## Checks

<!-- Separate what a machine runs from what a person must do. Never mark a check passed that did not run. -->

### Happy path
- [ ] [HUMAN] -- measure: [HUMAN]

### Validation (missing or bad input)
- [ ] [HUMAN]

### Error handling (network, API, service down)
- [ ] [HUMAN]

### Permissions (wrong person, logged out)
- [ ] [HUMAN — or n/a (no accounts)]

### Devices and responsive
- [ ] [HUMAN: smallest phone, tablet, desktop, OSes]

### Accessibility
- [ ] Inputs have labels, focus is visible, keyboard reaches everything, color is never the only signal

### Regression
- [ ] [HUMAN: the suite that guards fixed bugs] -- measure: [HUMAN]

## Release blockers

<!-- G4 needs every line ticked. -->
- [ ] Critical journey completes end to end
- [ ] [HUMAN: e.g. private data is never visible to another account]

## Result format

For each failure: test · expected · actual · device/browser · steps · screenshot/log · severity · status.
