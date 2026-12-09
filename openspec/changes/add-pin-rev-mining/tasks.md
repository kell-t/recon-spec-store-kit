# Tasks: add-pin-rev-mining

- [x] capability spec `evidence-mining` + delta in this change (one
      requirement, two scenarios)
- [x] `tools/scripts/mine_evidence.py`: log at `cfg["pin_sha"]` + law comment
- [x] `tools/scripts/mine_tail.py`: log at `cfg["pin_sha"]` + law comment
- [x] `tests/test_evidence_mining.py` — one offline functional test per
      scenario, `@spec_case("add-pin-rev-mining", ...)` tagged (scratch
      source repo with pin + post-pin commits, bare-cloned to `store/.repo`)
- [x] test the negative: with the rev REMOVED locally, both tests fail
      (post-pin shas appear) — proves the tests discriminate the bug —
      VERIFIED 2026-12-09: scripts reverted to unrevved in a throwaway
      copy, `pytest tests/test_evidence_mining.py` → 2 failed
- [x] `openspec validate --all --strict` green at kit root (incl. this change) —
      VERIFIED 2026-12-09: Totals: 4 passed, 0 failed (4 items)
- [x] full `pytest tests` green (traceability meta included) — VERIFIED
      2026-12-09: 39 passed
- [x] README tree/comment touch-up if the scripts' descriptions claim HEAD
      mining (grep first) — grep clean, no HEAD-mining claim anywhere,
      nothing owed

## Post-merge (durable chain, per the archive-time test-claim law)
- [ ] After the owner merges: `openspec archive add-pin-rev-mining --yes`
      at kit root (creates living spec `openspec/specs/evidence-mining/`),
      then in the follow-up commit flip `CHANGE` in
      `tests/test_evidence_mining.py` to `"spec:evidence-mining"` and
      advance the kit PIN line per the propagation duty; `pytest tests` +
      `openspec validate --all --strict` green in that same commit.
- [ ] Per-store duty (each store's own ledger, NOT this repo): refresh
      `recon/scripts/mine_evidence.py` + `mine_tail.py` from the kit at the
      next kit re-sync. DroidDeck NEXT-PASS 6 closes on merge (its store
      copies already carry the fix); tinytuya's `mine_tail.py` is still
      unrevved at its store copy and inherits the fix at re-sync.
