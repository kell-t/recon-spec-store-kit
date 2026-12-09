# Tasks: fix-code-string-quote-direction

- [x] capability spec `scenario-audit` + delta in this change (one
      requirement, two scenarios)
- [x] `tools/scripts/audit_scenarios.py`: score `code string:` quotes with
      `common.token_overlap(q, body)` + direction-law comment
- [x] `tests/test_scenario_audit.py` — one offline functional test per
      scenario, `@spec_case("fix-code-string-quote-direction", ...)` tagged
      (scratch store: draft cites `code string:` verbatim vs fabricated,
      source worktree file ~300 lines dwarfing the quote)
- [x] test the negative: with the FIXED call replaced by the HEAD (buggy)
      `audit_scenarios.py` blob in a throwaway copy, the verbatim scenario
      fails (`code string quote overlap 0%`) and the fabricated scenario
      still passes — proves the tests discriminate the bug — VERIFIED
      2026-12-10: `1 failed, 1 passed` against the buggy blob
- [x] no store verdict changes: fixed auditor vs each store's own copy over
      all four live stores (DroidDeck, gufo, hermes-agent, tinytuya), same
      store `common.py`, outputs byte-identical, `SCENARIOS GATE GREEN` ×4 —
      VERIFIED 2026-12-10 (no live store uses the `code string:` form;
      DroidDeck NEXT-PASS 3 forbids it until this lands)
- [x] `openspec validate --all --strict` green at kit root (incl. this
      change) — VERIFIED 2026-12-10: Totals: 4 passed, 0 failed (4 items)
- [x] full `pytest tests` green (traceability meta included) — VERIFIED
      2026-12-10: 39 passed
- [x] requirement body measured under the 500-char strict limit — 429 chars
- [x] template grep: `code string:` appears in no template/doc claiming
      other behavior (`templates/SCENARIO_PASS_TEMPLATE.md` never mentions
      it; cite grammar lives in `common.parse_source`) — nothing owed

## Post-merge (durable chain, per the archive-time test-claim law)
- [ ] After the owner merges: `openspec archive fix-code-string-quote-direction
      --yes` at kit root (creates living spec `openspec/specs/scenario-audit/`),
      then in the follow-up commit flip `CHANGE` in
      `tests/test_scenario_audit.py` to `"spec:scenario-audit"` and
      advance the kit PIN line per the propagation duty; `pytest tests` +
      `openspec validate --all --strict` green in that same commit.
- [ ] Per-store duty (each store's own ledger, NOT this repo): refresh
      `recon/scripts/audit_scenarios.py` from the kit at the next kit
      re-sync — all four store copies carry the buggy line 157 (measured
      2026-12-10: DroidDeck, gufo, hermes-agent, tinytuya). DroidDeck
      NEXT-PASS 8 closes on merge + re-sync; only then may drafts use
      `code string:` cites.
