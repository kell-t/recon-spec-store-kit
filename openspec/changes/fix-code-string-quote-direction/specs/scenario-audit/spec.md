# scenario-audit (delta)

## Purpose

Keep the scenario-grounding auditor honest about the direction a quote is
scored: measured from the quote toward the body, a genuine verbatim quote
passes on source files of any size, while invented wording still fails —
so a grounded scenario can neither be rejected for the file's length nor
accepted for fabricated text.

## ADDED Requirements

### Requirement: Code-string cite checks measure overlap in the quote's direction

The scenario auditor's `code string:` cite check SHALL score each quote with
the quote as the first argument of `common.token_overlap(quote, body)`, so
the measured fraction is the share of the quote's non-stopword tokens found
in the code body (threshold 0.6). With the arguments reversed the fraction
is body-sized instead: a genuine verbatim quote from a large source file
scores near zero and every honest cite is flagged.

#### Scenario: Verbatim code-string quote passes on a file far larger than the quote

- WHEN a draft scenario cites `code string: <path>:<line>` with a quote
  copied verbatim from a source file whose token count far exceeds the
  quote's
- THEN the scenario auditor prints `SCENARIOS GATE GREEN` and exits zero

#### Scenario: Fabricated code-string quote is flagged

- WHEN a draft scenario cites `code string: <path>:<line>` with quote
  wording that appears nowhere in the cited file
- THEN the scenario auditor reports a `code string quote overlap`
  violation and exits non-zero
