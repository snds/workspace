# App flow

<!-- Role: app_flow. The roads people travel. Write it before screens are built. For every step ask:
what if this fails, what if they go back, what if there is no data yet? -->

## Entry points

- [HUMAN: where a person can start — landing page, invite link, deep link, tray icon, command]

## Primary journey

[HUMAN: Start → step → step → goal]

## Screens

### [HUMAN: screen name]

- Purpose: [HUMAN]
- Primary action: [HUMAN]
- Secondary action: [HUMAN]
- Loading: [HUMAN: what shows while waiting]
- Empty: [HUMAN: what a new person sees before data exists]
- Error: [HUMAN: what shows on failure, and how to retry]
- Exit / recovery: [HUMAN: back, cancel, undo]

## Decision points

- [HUMAN: where the flow branches, and on what]

## Secondary flows

- [HUMAN: returning person, settings, forgot password, delete account, billing, notifications — or n/a (reason)]

## States

<!-- The full list the build must cover. PRODUCTION_READINESS item PR-UX-01 checks against it. -->
- Loading · Empty · Validation error · Network error · Saved · [HUMAN: product-specific states]
