# Proposal: pin-rev evidence mining

## Why

`mine_evidence.py` and `mine_tail.py` enumerated history with `git -C REPO log --no-merges ...` — no rev. On the `.repo` cache layout that follows the bare cache's HEAD (the default-branch tip), and on an adopted legacy non-bare cache the vestigial root checkout can sit at yet another rev. Whenever upstream main moved past a store's pin, an unrevved mining run silently mined post-pin commits into `commits.json`/`tail_commits.json` — evidence newer than the window the specs model. Both live stores hit this class: DroidDeck recorded it as NEXT-PASS 6 ("kit owed the same fix") and tinytuya's 2026-12-08 grounding wave found its adopted cache's root checkout lagging at the OLD pin, forcing a store-side fix. Every store copy must not diverge from the kit — the fix belongs upstream.

## What Changes

- `tools/scripts/mine_evidence.py`: log at `cfg["pin_sha"]` (revved), with a comment stating the law.
- `tools/scripts/mine_tail.py`: same rev pinning.
- New capability spec `evidence-mining` (delta `ADDED` — one requirement, two scenarios) covering both miners' pin-bounded enumeration.
- Functional offline tests (`tests/test_evidence_mining.py`), one per scenario, `@spec_case`-tagged against the change dir while open.

## Impact

- Affected specs: new capability `evidence-mining` (created by `openspec archive` after merge).
- Affected code: the two miner scripts in `tools/scripts/` (2-line behavior change + comments).
- Stores: each store's `recon/scripts/` copies refresh at the next kit re-sync (DroidDeck NEXT-PASS 6 closes on merge; tinytuya's `mine_tail.py` store copy is still unrevved and inherits the fix at re-sync).
- Risk: none for stores already carrying the store-side fix (byte-equivalent behavior); stores that mined at a moved HEAD should re-mine — that duty is theirs, recorded in their own ledgers.
