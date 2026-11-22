# Testing

## Goal
Sign-in works and fails safely.

## Critical journey
Sign in → call protected route → sign out.

## Checks
### Validation
- [x] Empty password rejected
### Error handling
- [x] Store down returns 503
### Permissions
- [x] Logged-out call returns 401
### Devices
- [~] n/a (API only)
### Accessibility
- [~] n/a (no UI)
### Regression
- [x] unittest suite

## Release blockers
- [x] Critical journey completes
