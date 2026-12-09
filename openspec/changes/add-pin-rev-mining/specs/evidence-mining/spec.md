# evidence-mining (delta)

## Purpose

Keep each store's mined evidence corpus honest about the pin it models: history enumeration is bounded at the store's recorded pin, so a moved cache HEAD can never inject commits from outside the pin's window into the evidence.

## ADDED Requirements

### Requirement: Evidence miners enumerate commits bounded at the store pin

`mine_evidence.py` and `mine_tail.py` SHALL obtain their commit list by logging the source cache at `store_config.pin_sha`, never at an unrevved cache HEAD. A fetched default branch moves the bare cache's HEAD past the pin, and an adopted legacy cache's root checkout can sit at yet another rev; an unrevved log then silently mines a window other than the pin's.

#### Scenario: Mining stops at the pin while the cache HEAD is ahead

- WHEN the source cache's HEAD names a commit that descends from the store's `pin_sha`
- THEN running `mine_evidence.py` writes a mined commit set whose newest commit is the pin itself
- AND no commit newer than the pin appears in the mined JSON

#### Scenario: Tail mining sees no post-pin commits

- WHEN the source cache's HEAD descends from the store's `pin_sha`
- AND `tail_after` predates the post-pin commits
- THEN running `mine_tail.py` writes a tail set that excludes every commit which is not an ancestor of the pin
- AND the pin's own commit still appears when its date is after `tail_after`
