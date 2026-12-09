"""Functional tests for the fix-code-string-quote-direction change delta.

One test per scenario, tagged with the exact requirement/scenario titles
(specmap.spec_case) so requirement edits surface via test_spec_traceability.

Offline by design: the auditor only reads files laid out under a scratch
store (specs_draft/, recon/evidence/, .repo/wt/<branch>) — no git origins,
no network.
"""
import shutil
import subprocess
import sys

from conftest import SCRIPTS, git
from specmap import spec_case

CHANGE = "fix-code-string-quote-direction"
R1 = "Code-string cite checks measure overlap in the quote's direction"

# Verbatim line planted in the fixture source file. Non-stopword tokens:
# raise, cannot, proceed, without, configured, device, key.
QUOTE = "raise ValueError cannot proceed without a configured device key"

# Fabricated wording — none of these tokens appears in the fixture file.
FABRICATED = "zebra xylophone quantum marigold heliotrope"


def _audit_store(tmp_path, quote):
    """Scratch store laid out like a real one: kit auditor scripts copied
    into recon/scripts, a one-scenario draft citing `code string:` at the
    planted line, and a source worktree whose file dwarfs the quote."""
    store = tmp_path / "store"
    scripts = store / "recon" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("common.py", "audit_scenarios.py"):
        shutil.copy(SCRIPTS / name, scripts / name)
    (scripts / "store_config.json").write_text(
        '{"pin_sha": "0000000000000000000000000000000000000000"}')
    (store / "recon" / "evidence").mkdir()

    # Source view = the cache's named worktree for the store's branch.
    git(store, "init", "-qb", "main", ".")
    src = store / ".repo" / "wt" / "main"
    (src / "pkg").mkdir(parents=True)
    lines = ["# big module — far more tokens than the quote"]
    lines = [QUOTE] + [
        "def helper_%d(state):  # filler context word_%d" % (i, i)
        for i in range(300)
    ]
    (src / "pkg" / "big.py").write_text("\n".join(lines) + "\n")

    drafts = store / "specs_draft"
    drafts.mkdir()
    (drafts / "misccap.md").write_text(
        "# misccap\n\n## Requirements\n\n"
        "### Requirement: Example behavior under audit\n\n"
        "The module SHALL raise when a device key is missing.\n\n"
        "#### Scenario: Code string evidence\n"
        "- Source: code string: pkg/big.py:1 \"%s\"\n" % quote)
    return store


def _run_audit(store):
    return subprocess.run(
        [sys.executable, "recon/scripts/audit_scenarios.py"],
        cwd=str(store), capture_output=True, text=True)


@spec_case(CHANGE, R1,
           "Verbatim code-string quote passes on a file far larger than "
           "the quote")
def test_verbatim_code_string_quote_passes_on_large_file(tmp_path):
    store = _audit_store(tmp_path, QUOTE)
    r = _run_audit(store)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "SCENARIOS GATE GREEN" in r.stdout


@spec_case(CHANGE, R1, "Fabricated code-string quote is flagged")
def test_fabricated_code_string_quote_is_flagged(tmp_path):
    store = _audit_store(tmp_path, FABRICATED)
    r = _run_audit(store)
    assert r.returncode != 0
    assert "code string quote overlap" in r.stdout
