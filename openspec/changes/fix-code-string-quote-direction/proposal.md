# Proposal: code-string quote direction fix

## Why

`tools/scripts/audit_scenarios.py` scores a `code string:` cite with
`common.token_overlap("\n".join(lines), q)` — body first, quote second —
while the signature is `token_overlap(quote, body)`, which measures the
fraction of the QUOTE's non-stopword tokens present in the body. With the
arguments reversed the fraction is body-sized: for any source file larger
than the quote, even a word-for-word verbatim quote scores near zero and
is flagged below the 0.6 threshold, so the `code string:` cite form can
never pass for a real file. DroidDeck found this in grounding wave 6
(2026-11-30) and recorded it as NEXT-PASS 8: the store workaround is
backtick `file:line` anchor cites instead, and no store may use
`code string:` until this kit fix lands. The two sibling quote checks in
the same file (relnote at :85, doc at :102) already pass the quote first;
the code branch was the outlier.

## What Changes

- `tools/scripts/audit_scenarios.py`: `code`-kind quote scoring calls
  `common.token_overlap(q, "\n".join(lines))` (quote first), with a law
  comment stating the direction rule.
- New capability spec `scenario-audit` (delta `ADDED` — one requirement,
  two scenarios) covering quote-direction scoring for `code string:` cites.
- Functional offline tests (`tests/test_scenario_audit.py`), one per
  scenario, `@spec_case`-tagged against the change dir while open.

## Impact

- Affected specs: new capability `scenario-audit` (created by
  `openspec archive` after merge).
- Affected code: one call site in `tools/scripts/audit_scenarios.py`.
- Behavior change scope: ONLY `code string:` cites change verdicts
  (flagged-false → honest). No live store uses the form today (DroidDeck
  NEXT-PASS 3 forbids it until this lands), so all store gates stay
  green; re-verified before push.
- Stores: each store's `recon/scripts/audit_scenarios.py` copy refreshes
  at the next kit re-sync; DroidDeck NEXT-PASS 8 closes on merge +
  re-sync, and only then may drafts use `code string:` cites.
- Risk: none for stores that avoid the form; a store that starts using it
  after re-sync gets true-positive scoring (verbatim passes, fabricated
  fails — both covered by the new tests).
