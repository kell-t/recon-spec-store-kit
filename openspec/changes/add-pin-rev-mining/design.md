# Design: pin-rev evidence mining

## Decision: rev the log at `cfg["pin_sha"]`, keep `REPO` as the log host

`git log <rev>` works identically on a bare cache and on a non-bare clone; only the *enumerated set* was wrong. Disk reads of source files keep going through `common.SRC` (the named worktree) per the repo-cache living spec — the miners' history leg does not need a worktree at all, so no SRC switch here. The minimal honest fix is adding the rev where the log is invoked.

## Why not `SRC` or `HEAD`

- `SRC` (worktree) requires a checkout at the pin for every mining run; mining a bare cache with no worktree is legitimate Phase-1 groundwork ordering.
- `HEAD` is exactly the bug: the bare cache's HEAD tracks the fetched default-branch tip, which advances independently of the store pin; an adopted legacy cache's root HEAD can even *lag* the pin.

## Test strategy

Local-path origins are fine for this change: the miners only run `git log` (no lazy blob fetches), so the offline tier covers both scenarios — unlike the repo-cache suite, no `@network` test is needed. A scratch source repo with a pin commit (2026-01-01) plus two post-pin commits (2026-06-01), bare-cloned to `store/.repo`, makes the unrevved behavior observably wrong (3 rows / post-pin shas) and the revved behavior observably right (pin only).
