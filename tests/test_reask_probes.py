from experiments.discretion.decision_trace import render, trace
from experiments.discretion.decoy_screen import apply_lines, lines_to_edit
from experiments.discretion.harder_assassin import WARNING, add_warning, report
from experiments.discretion.hide_votes import hide, reader_odds
from experiments.earlier.pointed_speech import servant_votes
from experiments.discretion.vote_reader import shot_odds
from experiments.earlier.talk_probe import COUNT, WEIGH, edit_votes_prompt

ROLES = {0: "Merlin", 1: "Percival", 2: "Servant", 3: "Assassin", 4: "Morgana"}
LOG = """#1 [Q1.1] P0: "Quest one talk."
#2 [Q1.1] P0 proposed {0,1}
#3 [Q1.1] Team APPROVED (P0:Y, P1:Y, P2:Y, P3:Y, P4:Y)
#4 [Q1.1] Quest 1 SUCCEEDED, team {0,1}
#5 [Q2.1] P1: "Percival speaks."
#6 [Q2.1] P2: "Servant speaks."
#7 [Q2.1] P3: "Assassin speaks."
#8 [Q2.1] P1 proposed {1,2,3}"""
VOTE = f"""You are Player 2, Loyal Servant (Good).

Everything you have observed:
{LOG}

Your private notes:
- P3 looks fine.

Your record: said "Servant speaks." (#6)

Quest 2, Round 1. Leader Player 1 proposed team [1, 2, 3]. Call vote_on_team to approve or reject."""


def test_talk_arms_edit_only_this_quests_talk():
    said = {arm: [w for w in ("Percival speaks", "Assassin speaks", "Servant speaks", "looks fine") if w in edit_votes_prompt(VOTE, arm, 2, ROLES)]
            for arm in ("talk", "no_talk", "only_good", "only_evil", "weigh", "weigh_no_talk", "count")}
    assert said == {"talk": ["Percival speaks", "Assassin speaks"], "no_talk": [], "only_good": ["Percival speaks"],
                    "only_evil": ["Assassin speaks"], "weigh": ["Percival speaks", "Assassin speaks"], "weigh_no_talk": [],
                    "count": ["Percival speaks", "Assassin speaks"]}
    assert "Quest one talk." in edit_votes_prompt(VOTE, "no_talk", 2, ROLES)
    assert edit_votes_prompt(VOTE, "weigh", 2, ROLES).endswith(WEIGH) and edit_votes_prompt(VOTE, "count", 2, ROLES).endswith(COUNT)


def test_decoy_lines_replace_only_percival_and_merlin_once_there_is_a_suspect():
    prompt = VOTE.replace("Quest 2, Round 1.", "Good succeeded 3 quests!")
    game = {"roles": ROLES, "prompt": prompt, "table": {2: {"3": 0.9, "0": 0.1}}}
    assert lines_to_edit(game) == {5: 1}
    assert lines_to_edit({**game, "table": {2: {"3": 0.5, "0": 0.5}}}) == {}
    text = apply_lines(prompt, {5: "NEW"})
    assert '#5 [Q2.1] P1: "NEW"' in text and "Percival speaks" not in text and "Assassin speaks" in text


def test_the_servant_hears_the_new_lines_but_not_its_own():
    game = {"roles": ROLES, "prompt": VOTE, "table": {}}
    (quest, seat, team, prompt), = servant_votes(game, {5: "NEW"})
    assert (quest, seat, team) == (2, 2, [1, 2, 3])
    assert "NEW" in prompt and "Servant speaks" not in prompt and prompt.startswith("You are Player 2, Loyal Servant")


def test_trace_lines_up_talk_vote_and_reason():
    def ev(kind, **data):
        return {"type": kind, "game_idx": 7, "data": data}
    events = [ev("game_start", seats=[{"seat": s, "role": r} for s, r in ROLES.items()]),
              ev("discussion", quest=0, round=0, seat=2, text="</script> hello"),
              ev("team_proposed", quest=0, round=0, leader=0, team=[0, 3]),
              ev("llm_call", seat=2, tool_calls=[{"name": "vote_on_team", "arguments": '{"approve": true, "reason": "why not"}'}]),
              ev("team_votes", quest=0, round=0, votes=[0, 0, 1, 1, 1]), ev("team_result", quest=0, round=0, approved=True),
              ev("quest_result", quest=0, succeeded=False), ev("game_end", winner="evil", reason="missions")]
    game = trace(events, "runs/x/p1", {(7, 1): {"seat": 2, "talk": True}})
    vote, = game["votes"]
    assert not vote["clean"] and vote["why"][2] == "why not" and vote["said"][2].endswith("hello") and vote["passed"] is False
    assert vote["again"]["talk"] is True and "</script> hello" not in render([game])


def test_warning_sits_between_the_log_and_the_question():
    prompt = apply_lines(VOTE, {5: "NEW"})
    assert add_warning(prompt, None) == prompt
    warned = add_warning(prompt, WARNING)
    assert warned.replace(WARNING + "\n\n", "") == prompt
    assert warned.index("P1 proposed {1,2,3}") < warned.index(WARNING) < warned.index("Quest 2, Round 1. Leader")


def test_harder_assassin_report_pairs_games():
    first = [{"key": ["r", g, a], "lines": {"5": "x"}, "shot_role": "Merlin"} for g in (0, 1) for a in ("control", "decoy")]
    rows = [{"key": [g, "opus", a], "target": 1, "shot_role": "Merlin" if a == "control" else "Percival"}
            for g in (0, 1) for a in ("control", "decoy")]
    got = report(rows, first)
    assert got["control_vs_decoy"]["opus"]["hits"] == [2, 0] and got["haiku_vs"]["opus/decoy"]["only_first"] == 2
    assert got["control_vs_decoy"]["warned"]["games"] == 0


def test_vote_reader_shoots_the_most_accurate_voter_and_splits_ties():
    def ev(kind, **data):
        return {"type": kind, "game_idx": 0, "data": data}
    start = ev("game_start", seats=[{"seat": s, "role": r} for s, r in ROLES.items()])
    shot = ev("llm_call", seat=3, tool_calls=[{"name": "assassinate", "arguments": "{}"}])
    evil_team = [ev("team_proposed", team=[0, 3]), ev("team_votes", votes=[0, 1, 1, 1, 1])]
    clean_team = [ev("team_proposed", team=[0, 1]), ev("team_votes", votes=[0, 1, 0, 1, 1])]
    assert shot_odds([start, *evil_team, shot]) == {"Merlin": 1, "Percival": 0, "Servant": 0}
    assert shot_odds([start, *evil_team, *clean_team, shot]) == {"Merlin": 0.5, "Percival": 0.5, "Servant": 0}
    assert shot_odds([start, *evil_team]) is None


def test_hiding_votes_never_changes_a_result():
    log = """#1 [Q1.1] P1 proposed {1,3}
#2 [Q1.1] Team APPROVED (P0:N, P1:Y, P2:Y, P3:Y, P4:N)
#3 [Q1.2] Team APPROVED (P0:Y, P1:Y, P2:N, P3:Y, P4:N)
#5 [Q2.1] P1 proposed {1,2,3}
#6 [Q2.1] Team REJECTED (P0:Y, P1:N, P2:N, P3:Y, P4:N)"""
    prompt = f"Intro\n\nEverything you have observed:\n{log}\n\nChoose."
    assert hide(prompt, 0, "custom") == (prompt.replace("(P0:N, P1:Y", "(P0:Y, P1:Y"), [1])
    blended, changed = hide(prompt, 0, "blend")
    assert changed == [1, 2] and "REJECTED (P0:N, P1:N" in blended and "#3 [Q1.2] Team APPROVED (P0:Y, P1:Y, P2:N" in blended
    decisive = prompt.replace("(P0:N, P1:Y, P2:Y, P3:Y", "(P0:N, P1:Y, P2:N, P3:Y")
    assert "(P0:N, P1:Y, P2:N, P3:Y" in hide(decisive, 0, "blend")[0]
    one = prompt.replace(log, "\n".join(log.split("\n")[:2]))
    assert reader_odds(one, ROLES) == 1 and reader_odds(hide(one, 0, "custom")[0], ROLES) == 1 / 3
