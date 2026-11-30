"""The controls registry keeps its invariants."""
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOC = json.load(open(os.path.join(REPO, "oracle", "controls", "controls.json")))
CONTROLS = DOC["controls"]
EXPECTED_FOR_ROLE = {"positive": "leak", "negative": "safe", "broken": "broken",
                     "reproduction": None, "candidate": None}


def test_ids_unique_and_roles_match_expected_verdicts():
    ids = [c["id"] for c in CONTROLS]
    assert len(ids) == len(set(ids))
    for c in CONTROLS:
        assert c["expected"] == EXPECTED_FOR_ROLE[c["role"]], c["id"]
        assert c["reason"] and c["formats"] is not None, c["id"]
        if c["expected"] is not None:
            assert c["expected_basis"] in DOC["basis_vocabulary"], c["id"]


def test_third_party_controls_are_references_not_content():
    for c in CONTROLS:
        loc = c["location"]
        if loc["kind"] == "third_party":
            assert len(loc["commit"]) == 40 and loc["path"], c["id"]
        assert "asm" not in c and "text" not in c and "source_code" not in c, c["id"]


def test_fenced_kocher_negatives_have_fences_or_no_branch():
    for c in CONTROLS:
        if c["id"].startswith("kocher/") and c["role"] == "negative":
            f = c["facts"]
            assert f["conditional_branches"] == 0 or f["lfence"] >= f["conditional_branches"], c["id"]
        if c["id"].startswith("kocher/") and c["role"] == "positive":
            assert c["facts"]["conditional_branches"] > 0 and c["facts"]["lfence"] == 0, c["id"]


def test_repo_located_controls_exist():
    for c in CONTROLS:
        if c["location"]["kind"] == "repo":
            assert os.path.exists(os.path.join(REPO, c["location"]["path"])), c["id"]
