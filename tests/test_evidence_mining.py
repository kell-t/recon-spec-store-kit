"""Functional tests for the add-pin-rev-mining change delta.

One test per scenario, tagged with the exact requirement/scenario titles
(specmap.spec_case) so requirement edits surface via test_spec_traceability.

Offline by design: the miners only invoke `git log` on the cache — no
lazy blob fetches — so a local-path origin is a legitimate fixture here
(unlike the repo-cache suite's partial-clone leg).
"""
import json
import os
import shutil
import subprocess
import sys

from conftest import SCRIPTS, git
from specmap import spec_case

CHANGE = "add-pin-rev-mining"
R1 = "Evidence miners enumerate commits bounded at the store pin"

PIN_DATE = "2026-01-01T12:00:00+00:00"
POST_DATE = "2026-06-01T12:00:00+00:00"


def _commit(repo, msg, date):
    env = dict(os.environ, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    subprocess.run(["git", "-c", "user.email=tests@kit.local",
                    "-c", "user.name=kit-tests", "commit", "-qm", msg],
                   cwd=str(repo), check=True, env=env,
                   capture_output=True, text=True)


def _run(store, script):
    return subprocess.run([sys.executable, "recon/scripts/%s.py" % script],
                          cwd=str(store), capture_output=True, text=True)


def _mining_store(tmp_path):
    """Scratch store: source repo (pin + 2 post-pin commits) bare-cloned
    to .repo, kit miners + store_config.yaml pinned at the oldest commit."""
    src = tmp_path / "src"
    src.mkdir()
    git(src, "init", "-qb", "main", ".")
    (src / "a").write_text("1")
    git(src, "add", "-A")
    _commit(src, "feat: pin commit (misc): at pin", PIN_DATE)
    pin = git(src, "rev-parse", "HEAD")
    for i in (2, 3):
        (src / "a").write_text(str(i))
        git(src, "add", "-A")
        _commit(src, "feat: post-pin growth %d (misc): later" % i, POST_DATE)

    store = tmp_path / "store"
    scripts = store / "recon" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("common.py", "mine_evidence.py", "mine_tail.py"):
        shutil.copy(SCRIPTS / name, scripts / name)
    cfg = {"pin_sha": pin, "pr_ref_mode": "ref-free",
           "tail_after": "2025-12-01", "docs": [], "test_files": [],
           "capabilities": {"misc": {"scopes": ["misc"],
                                     "subject_regex": "misc"}}}
    (scripts / "store_config.yaml").write_text(
        "pin_sha: \"%s\"\npr_ref_mode: ref-free\ntail_after: \"2025-12-01\"\n"
        "docs: []\ntest_files: []\ncapabilities:\n  misc:\n"
        "    scopes: [misc]\n    subject_regex: misc\n" % pin)
    # JSON twin so the test runs on a pytest interpreter without PyYAML
    # (load_config falls back to store_config.json on ImportError).
    (scripts / "store_config.json").write_text(json.dumps(cfg))
    git(store, "init", "-qb", "main", ".")
    # bare clone: its HEAD names the source tip = a descendant of the pin,
    # exactly the condition the unrevved log mined through.
    subprocess.run(["git", "clone", "-q", "--bare", str(src),
                    str(store / ".repo")], check=True)
    ev = store / "recon" / "evidence"
    ev.mkdir()
    # mine_tail merges the tail into the PR corpus; a ref-free store may
    # have empty corpora — stub them so the leg under test runs.
    (ev / "pr_commits.json").write_text("[]")
    (ev / "pr_index.json").write_text("{}")
    return store, pin


def _assert_head_ahead_of_pin(store, pin):
    head = git(store / ".repo", "rev-parse", "HEAD")
    assert head != pin
    r = subprocess.run(["git", "-C", str(store / ".repo"), "merge-base",
                        "--is-ancestor", pin, head])
    assert r.returncode == 0            # precondition: HEAD descends from pin


@spec_case(CHANGE, R1, "Mining stops at the pin while the cache HEAD is ahead")
def test_mine_evidence_bounded_at_pin(tmp_path):
    store, pin = _mining_store(tmp_path)
    _assert_head_ahead_of_pin(store, pin)
    r = _run(store, "mine_evidence")
    assert r.returncode == 0, r.stderr
    rows = json.loads((store / "recon" / "evidence" /
                       "commits.json").read_text())
    shas = {x["sha"] for x in rows}
    assert shas == {pin[:12]}           # newest mined commit IS the pin


@spec_case(CHANGE, R1, "Tail mining sees no post-pin commits")
def test_mine_tail_bounded_at_pin(tmp_path):
    store, pin = _mining_store(tmp_path)
    _assert_head_ahead_of_pin(store, pin)
    r = _run(store, "mine_tail")
    assert r.returncode == 0, r.stderr
    tail = json.loads((store / "recon" / "evidence" /
                       "tail_commits.json").read_text())
    shas = {x["sha"] for x in tail}
    assert pin[:12] in shas             # pin date > tail_after: still present
    assert shas == {pin[:12]}           # every non-ancestor of pin excluded
