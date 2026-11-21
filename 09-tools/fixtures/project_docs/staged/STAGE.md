# Stage S: fixture

## Done means (every phase)

- Exit tests pass and the docs match the build.

## Exit tests

| # | Test | Phase |
|---|---|---|
| X1 | Parser reads the table · passed 2026-11-01 | S1 |
| X2 | Status is derived from passes · passed 2026-11-02 | S2 |
| X3 | Dependencies come from the item table | S2 |
| X4 | Planned phases stay planned | S3 |

## Work items

### S1 · Parse

| # | Item | Depends on | Days |
|---|---|---|---|
| S1.1 | Table reader | — | 1 |

### S2 · Derive

| # | Item | Depends on | Days |
|---|---|---|---|
| S2.1 | Status from exits | S1.1 | 1 |

### S3 · Later

| # | Item | Depends on | Days |
|---|---|---|---|
| S3.1 | Something later | S2.1 | 1 |

## Out of scope

- Everything else.
