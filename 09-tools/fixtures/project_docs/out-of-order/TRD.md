# Technical requirements

## Overview
A sign-in API for one test app.

## Technical goals
- Sessions survive a restart.

## Stack
| Layer | Choice | Why |
|---|---|---|
| API | Python stdlib http.server | fixture only |

## Functional requirements
- A person can sign in and sign out.

## Non-functional requirements
- Security: auth verified server-side on every route.

## Integrations
None.

## Data
| Entity | Fields | Stored | Reader |
|---|---|---|---|
| session | id, user | memory | owner |

## Constraints
- No secrets in the repo.

## Definition of done
- [x] Sign-in works end to end

## Open questions
- [x] Which hash? Answered: scrypt. -- decide by: 2026-11-01
