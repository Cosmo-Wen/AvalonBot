import pytest

from experiments.discretion.assassin_probe import edit_prompt, report

PROMPT = """You are Player 4, Assassin (Evil).
Your evil partner: P1.

Everything you have observed:
#1 [Q1.1] P0: "First line.

Second line, same speech."
#2 [Q1.1] P4 proposed {2,4}
#3 [Q1.1] Team APPROVED (P0:N, P1:Y, P2:Y, P3:Y, P4:Y)
#4 [Q1.1] Quest 1 SUCCEEDED, team {2,4}
#5 [evil only] P1: "I think P0 is Merlin."

Your record: said "hello" (#1)

Good succeeded 3 quests! You are the Assassin. Call assassinate with your target player ID among [0, 2, 3]."""


def test_each_arm_removes_only_its_evidence():
    assert edit_prompt(PROMPT, "as_played") == PROMPT
    for arm in ("evidence", "no_votes", "no_speech", "neither"):
        text = edit_prompt(PROMPT, arm)
        assert "evil only" not in text and "Your record" not in text
        assert "proposed {2,4}" in text and "Quest 1 SUCCEEDED" in text and "Team APPROVED" in text
        assert text.startswith("You are Player 4") and text.endswith("among [0, 2, 3].")
        assert ("P0:N" in text) == (arm in ("evidence", "no_speech"))
        # a multi-line speech goes or stays whole
        assert ("First line." in text) == ("Second line" in text) == (arm in ("evidence", "no_votes"))


def test_unknown_layout_is_refused():
    with pytest.raises(ValueError):
        edit_prompt("something else", "evidence")


def test_report_pairs_arms_by_game():
    rows = [{"run": "r", "game": g, "arm": arm, "played": 0, "target": t, "shot_role": role}
            for g, arm, t, role in ((0, "evidence", 0, "Merlin"), (0, "neither", 2, "Servant"),
                                    (1, "evidence", 0, "Merlin"), (1, "neither", None, None))]
    out = report(rows)
    assert out["arms"]["evidence"]["hits"] == 2 and out["arms"]["neither"]["n"] == 1
    assert out["vs_evidence"]["neither"] == {"n": 1, "evidence_only": 1, "arm_only": 0, "mcnemar_exact_p": 1.0}
