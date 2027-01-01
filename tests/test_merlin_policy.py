import asyncio
import json

import pytest

from arena.config import load_config
from arena.events import read_events
from arena.runner import game_path, run
from arena.seeding import deal
from avalon import arena_play
from avalon.engine import AvalonEngine, Role
from avalon.llm_agent import LLMAgent
from avalon.memory import LogEntry
from avalon.merlin import MixedMerlin, SelectiveMerlin

ROLES = {0: Role.MERLIN, 1: Role.PERCIVAL, 2: Role.LOYAL_SERVANT, 3: Role.ASSASSIN, 4: Role.MORGANA}


def quest(n, team, fails=0):
    return LogEntry(seq=n, kind="quest_result", quest=n, attempt=1, members=team, fails=fails, success=not fails)


def merlin():
    return SelectiveMerlin(0, [3, 4])


def test_votes_follow_the_custom_then_public_reasons_then_the_secret():
    m, failed = merlin(), [quest(1, (0, 3), 1)]
    assert m.vote([1, 3], 1, [])[0] and m.vote([3, 4], 1, [])[0]
    assert m.vote([0, 1, 4], 2, [])[0]                    # no public reason: go along
    assert not m.vote([1, 2, 4], 2, [])[0]                # a three without Merlin must hold evil
    assert not m.vote([0, 3], 3, failed)[0]               # was on a failed quest
    assert m.vote([0, 4], 3, failed)[0]
    assert not m.vote([0, 4], 4, failed + [quest(2, (0, 1, 3), 1)])[0]
    assert m.vote([0, 1, 2], 2, [])[0]


def test_plans_float_one_evil_player_on_threes_only():
    m = merlin()
    assert m.plan(2, []).clean == (0, 1) and m.plan(2, []).floated is None
    p = m.plan(3, [quest(1, (0, 2))])
    assert (p.clean, p.floated, p.swap_out, p.swap_in, p.may_send_floated) == ((0, 1, 2), (0, 2, 3), 3, 1, True)
    p = m.plan(3, [quest(1, (0, 3), 1)])
    assert p.swap_out == 4 and not p.may_send_floated     # the evil player nobody suspects; one loss is all the slack
    assert m.plan(3, [quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1)]).floated is None


def agent(policy, role, seat, answer=None, **extra):
    a = LLMAgent(seat, role, api_key="test", condition="chat_only", percival_condition="four_world", merlin_policy=policy, **extra)
    engine = AvalonEngine()
    engine.reset(ROLES)
    a.set_private_info(engine.get_private_info(seat))
    a.asked = []

    async def tool(prompt, name):
        a.asked.append(prompt)
        return answer or {}

    async def say(prompt, **_):
        a.asked.append(prompt)
        return "ok"
    a._call_llm_tool, a._call_llm = tool, say
    return a


def test_selective_leader_switches_only_when_the_model_hears_a_reason():
    for answer, team in (({"team": [2, 1, 0]}, [0, 1, 2]), ({"team": [0, 1, 3]}, [0, 1, 3]), ({"team": [0, 1, 4]}, [0, 1, 3]), ({}, [0, 1, 3])):
        a = agent("selective", Role.MERLIN, 0, answer)
        assert asyncio.run(a.propose_team(1, 3)) == team
        assert "Swap only if Player 1 or Player 2 said something" in a.asked[0]
    a = agent("selective", Role.MERLIN, 0)
    asyncio.run(a.team_discussion(1, 0, 0, 3))
    assert "leaning towards Players [0, 1, 3]" in a.asked[-1] and "swap Player 3" in a.asked[-1]
    asyncio.run(a.team_discussion(1, 0, 2, 3))
    assert "never be the first to accuse" in " ".join(a.asked[-1].split())


def test_selective_votes_need_no_model_call_and_other_roles_are_unchanged():
    a = agent("selective", Role.MERLIN, 0)
    assert asyncio.run(a.vote_on_team(0, 0, 1, [1, 3])) and not asyncio.run(a.vote_on_team(1, 0, 1, [1, 2, 4]))
    assert asyncio.run(a.vote_on_team(1, 0, 0, [0, 1, 3])) and a.asked == []
    for role, seat in ((Role.LOYAL_SERVANT, 2), (Role.ASSASSIN, 3), (Role.MORGANA, 4)):
        for policy in ("selective", "never"):
            b = agent(policy, role, seat)
            assert b.merlin_rules is None and b._build_system_prompt() == agent("always", role, seat)._build_system_prompt()


def test_a_merlin_who_never_uses_the_secret_never_sees_it():
    a, servant = agent("never", Role.MERLIN, 0), agent("always", Role.MERLIN, 0)
    assert a.is_servant and a.memory.private.seen_evil == ()
    text = a._build_system_prompt() + a._memory_context()
    assert "Secret Role: Loyal Servant" in text and "[3, 4]" not in text and "[3, 4]" in servant._build_system_prompt()


def test_percival_ignores_quest_one_votes_only_under_the_custom():
    vote = LogEntry(seq=1, kind="team_vote", quest=1, attempt=1, leader=1, members=(1, 4), votes=tuple((p, True) for p in range(5)))
    weights = {}
    for policy in ("always", "selective"):
        p = agent(policy, Role.PERCIVAL, 1).memory.percival
        p.update(vote)
        weights[policy] = p.weights
    assert weights["selective"] == [0.25] * 4 and weights["always"] != weights["selective"]


def test_configs_share_deals_and_the_old_hash_still_holds():
    configs = {k: load_config(f"configs/arena/merlin_{k}.yaml") for k in ("always", "selective", "never")}
    assert configs["always"].config_hash() == "a3fafbc8ac70cf24"  # the 2026-10-25 batch
    assert len({c.config_hash() for c in configs.values()}) == 3
    for i in range(40):
        assert deal(configs["always"], i) == deal(configs["selective"], i) == deal(configs["never"], i)


@pytest.mark.parametrize("policy", ["selective", "never"])
def test_whole_games_with_a_scripted_model(tmp_path, monkeypatch, policy):
    r"""Full games through the arena: the model approves everything and proposes the lowest seats."""
    async def post(self, payload):
        name = (payload.get("tool_choice") or {}).get("function", {}).get("name") if isinstance(payload.get("tool_choice"), dict) else "vote_on_team"
        text = payload["messages"][-1]["content"]
        size = 3 if "exactly 3" in text or "lean towards" in text else 2
        args = {"propose_team": {"team": list(range(size))}, "vote_on_team": {"approve": True}, "vote_on_quest": {"pass_quest": False},
                "assassinate": {"target": next(p for p in range(5) if p not in self.private_info["seen_evil"] and p != self.player_id)}}.get(name, {})
        return {"model": "scripted", "choices": [{"message": {"content": "Fine by me.", "tool_calls": [
            {"function": {"name": name, "arguments": json.dumps(args)}}]}}]}
    monkeypatch.setattr(arena_play.ClaudeCLITransport, "_post", post)
    cfg = load_config(f"configs/arena/merlin_{policy}.yaml")
    cfg.num_games = 4
    ends = asyncio.run(run(cfg, str(tmp_path), log_fn=lambda *_: None))
    assert all(e["data"]["status"] == "completed" for e in ends)
    for i in range(4):
        events = read_events(game_path(str(tmp_path), i))
        seats = {s["role"]: s["seat"] for s in events[0]["data"]["seats"]}
        evil = [seats["Assassin"], seats["Morgana"]]
        assert events[0]["data"]["merlin_policy"] == policy
        prompts = [e["data"]["prompt"] for e in events if e["type"] == "llm_call" and e["data"]["seat"] == seats["Merlin"]]
        assert not any(e["type"] == "llm_error" for e in events)
        if policy == "never":
            assert not any(str(evil) in p or str(sorted(evil)) in p for p in prompts)
        else:
            votes = [e["data"] for e in events if e["type"] == "team_votes" and e["data"]["quest"] == 0]
            assert votes and all(v["votes"][seats["Merlin"]] for v in votes)


def test_comparison_pairs_games_and_counts_a_lost_quest_race_as_a_loss():
    from experiments.discretion.compare_merlin import WARNING, observer_prompt, report

    def row(**kw):
        return {"roles": ROLES, "three_passed": True, "quests_passed": 3, "good_win": True, "haiku_hit": False, "vote_reader": 0.5, "p_true_merlin": 0.9,
                "led": 1, "led_clean": 1, "led_threes": 0, "led_threes_clean": 0, "votes_on_evil": 2, "rejected_evil": 1, "calls": 50, "errors": 0, **kw}
    data = {"always": {0: row(), 1: row(), 2: row()}, "selective": {0: row(), 1: row(), 2: row(three_passed=False, good_win=False)}}
    shots = [{"key": [n, g], "target": 0, "shot_role": r} for n, g, r in
             (("always", 0, "Merlin"), ("always", 1, "Merlin"), ("always", 2, "Servant"), ("selective", 0, "Percival"), ("selective", 1, "Merlin"))]
    got = report(data, shots)
    assert (got["always"]["wins_vs_observer"], got["selective"]["wins_vs_observer"]) == (1, 1)
    assert got["always"]["observer_hits"] == "2/3" and got["selective"]["observer_hits"] == "1/2"
    assert got["selective vs always: observer_win"] == {"pairs": 3, "always_only": 1, "selective_only": 1, "p": 1.0}
    text = observer_prompt('You.\n\nEverything you have observed:\n#1 [Q1.1] P0: "Hi"\n#2 [evil only] P4: "P0"\n\nYour private notes:\n- x\n\nChoose.')
    assert "evil only" not in text and "private notes" not in text and text.endswith("Choose.") and WARNING in text


def test_usage_is_read_from_the_cli_text():
    import datetime as dt

    from experiments.discretion.play_blocks import parse_usage
    now = dt.datetime(2026, 12, 26, 0, 31)
    text = ("Current session: 37% used \u00b7 1h 21m of 5h \u00b7 resets Dec 26, 4:10am (America/Los_Angeles)\n"
            "Current week (all models): 23% used \u00b7 day 4 of 7 \u00b7 resets Dec 29, 10am (America/Los_Angeles)")
    assert parse_usage(text, now) == {"session": 37, "week": 23, "reset": dt.datetime(2026, 12, 26, 4, 10)}
    assert parse_usage(text.replace("4:10am", "9pm"), now)["reset"] == dt.datetime(2026, 12, 26, 21, 0)
    assert parse_usage(text.replace("Dec 26, 4:10am", "Jan 1, 12:05am"), now)["reset"] == dt.datetime(2027, 1, 1, 0, 5)
    assert parse_usage("Not logged in", now) is None


def test_unanswered_shots_are_dropped_so_they_are_asked_again(tmp_path):
    import json

    from experiments.discretion.compare_merlin import drop_unanswered
    path = tmp_path / "shots.jsonl"
    path.write_text("".join(json.dumps({"key": ["a", i], "target": t}) + "\n" for i, t in enumerate((1, None, 0))))
    drop_unanswered(str(path))
    assert [json.loads(line)["key"][1] for line in path.read_text().splitlines()] == [0, 2]
    drop_unanswered(str(tmp_path / "missing.jsonl"))


def test_a_reasked_decision_accepts_either_key_but_games_do_not():
    from avalon.arena_play import ClaudeCLITransport, _parse_tool_reply
    from experiments.reask import AskTransport
    reply = '{"name": "assassinate", "arguments": {"target": 1}}'
    assert _parse_tool_reply(reply, ["assassinate"], AskTransport.tool_keys)["tool"] == "assassinate"
    assert _parse_tool_reply(reply, ["assassinate"], ClaudeCLITransport.tool_keys) is None
    assert _parse_tool_reply('{"tool": "vote", "arguments": {}}', ["vote"])["tool"] == "vote"


def test_the_informed_observer_is_told_about_every_policy():
    from avalon.merlin import POLICIES
    from experiments.discretion.compare_merlin import INFORMED
    assert set(INFORMED) == {*POLICIES, "mixed25", "mixed75", "last_chance", "blind"} and len(set(INFORMED.values())) == len(INFORMED) - 1  # blind is told what never is


def test_the_three_kinds_text_matches_what_the_informed_observer_is_told():
    from experiments.discretion.compare_merlin import INFORMED, THREE_KINDS
    flat = " ".join(THREE_KINDS.split())
    for sentence in ("In Quest 1 it approves every team.", "Leading a team of two, it picks itself and a good player.", "It always approves an all-good team."):
        assert sentence in flat and sentence in " ".join(INFORMED["selective"].split())
    assert "It was given the same view as a Loyal Servant" in flat
    assert not any(policy in THREE_KINDS for policy in ("always knows", "never Merlin"))


def mixed(coin, answer=None):
    a = agent("mixed", Role.MERLIN, 0, answer)
    a.merlin_mix.corrects = lambda quest, attempt, log: coin and (quest, attempt) != (9, 9)
    return a


def test_mixed_corrects_only_when_the_coin_says_so():
    for team, truth in (([0, 1, 2], True), ([1, 2, 3], False)):
        heads, tails = mixed(True), mixed(False, {"approve": not truth})
        assert asyncio.run(heads.vote_on_team(1, 0, 1, team)) is truth and not heads.asked
        assert asyncio.run(tails.vote_on_team(1, 0, 1, team)) is not truth and tails.asked
        first = mixed(True, {"approve": not truth})
        assert asyncio.run(first.vote_on_team(0, 0, 1, team)) is not truth and first.asked  # quest 1 votes stay a Servant's
    assert asyncio.run(mixed(True).propose_team(1, 3)) == [0, 1, 2]
    assert asyncio.run(mixed(False, {"team": [0, 1, 4]}).propose_team(1, 3)) == [0, 1, 4]


def test_mixed_talk_fits_the_vote_and_never_shows_the_secret():
    a = mixed(True)
    a.memory.log.append(LogEntry(seq=1, kind="utterance", quest=2, attempt=1, speaker=1, text="I'd like Players 1, 2 and 3 on this one."))
    asyncio.run(a.team_discussion(1, 0, 1, 3))
    assert "decided to vote no on Players [1, 2, 3]" in a.asked[-1]
    asyncio.run(a.team_discussion(1, 0, 0, 3))
    assert "decided to propose Players [0, 1, 2]" in a.asked[-1]
    quiet = mixed(False)
    quiet.memory.log.extend(a.memory.log)
    asyncio.run(quiet.team_discussion(1, 0, 1, 3))
    assert "decided" not in quiet.asked[-1]
    for player in (a, quiet):
        shown = player._build_system_prompt() + player._memory_context() + " ".join(player.asked)
        assert "Loyal Servant" in player._build_system_prompt() and "evil players you see" not in shown.lower() and "[3, 4]" not in shown
        assert player.role == Role.LOYAL_SERVANT


def test_the_coin_is_fixed_per_proposal_and_near_its_chance():
    log = [quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1)]
    coins = [MixedMerlin(0, [3, 4], seed) for seed in range(2000)]
    assert all(m.corrects(2, 1, []) == m.corrects(2, 1, []) for m in coins[:50])
    assert abs(sum(m.corrects(2, 1, []) for m in coins) / 2000 - 0.5) < 0.04
    assert abs(sum(m.corrects(3, 1, log) for m in coins) / 2000 - 0.9) < 0.03


def test_taking_percival_out_changes_only_those_two_seats():
    swap = {"Percival": "Servant", "Morgana": "Minion"}
    for policy in ("always", "never", "mixed"):
        a, b = load_config(f"configs/arena/merlin_{policy}.yaml"), load_config(f"configs/arena/no_percival/merlin_{policy}.yaml")
        assert b.merlin_policy == policy and a.condition == b.condition and [s.model for s in a.seats] == [s.model for s in b.seats]
        for i in range(80):
            x, y = deal(a, i), deal(b, i)
            assert [swap.get(r, r) for r in x.role_names] == list(y.role_names) and x.agent_seeds == y.agent_seeds


def test_the_coin_setting_changes_only_the_coin():
    from experiments.discretion.compare_merlin import INFORMED
    base = load_config("configs/arena/merlin_mixed.yaml")
    assert base.config_hash() == "fb4dc044e2e157f3"  # the finished runs' hash
    log = [quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1)]
    heads = {}
    for p in (25, 50, 75):
        cfg = base if p == 50 else load_config(f"configs/arena/merlin_mixed{p}.yaml")
        assert cfg.merlin_correct == p / 100
        assert cfg.model_dump(exclude={"merlin_correct"}) == base.model_dump(exclude={"merlin_correct"})
        coins = [MixedMerlin(0, [3, 4], seed, correct=cfg.merlin_correct) for seed in range(2000)]
        heads[p] = {i for i, m in enumerate(coins) if m.corrects(2, 1, [])}
        assert abs(len(heads[p]) / 2000 - p / 100) < 0.04
        assert abs(sum(m.corrects(3, 1, log) for m in coins) / 2000 - 0.9) < 0.03
        if p != 50:
            assert cfg.config_hash() != base.config_hash()
            assert INFORMED[f"mixed{p}"] == INFORMED["mixed"].replace("50%", f"{p}%") != INFORMED["mixed"]
    assert heads[25] < heads[50] < heads[75]  # on a given deal, a higher setting adds corrections and removes none


def test_the_coin_setting_reaches_merlin():
    a = LLMAgent(0, Role.MERLIN, api_key="test", merlin_policy="mixed", merlin_correct=0.25, seed=1)
    a.set_private_info(agent("always", Role.MERLIN, 0).private_info)
    assert a.merlin_mix.correct == 0.25


def test_the_last_chance_merlin_plays_blind_until_two_quests_have_failed():
    from experiments.discretion.compare_merlin import INFORMED
    base, cfg = load_config("configs/arena/merlin_mixed.yaml"), load_config("configs/arena/merlin_last_chance.yaml")
    assert cfg.merlin_correct == 0 and cfg.config_hash() != base.config_hash()
    assert cfg.model_dump(exclude={"merlin_correct"}) == base.model_dump(exclude={"merlin_correct"})
    one, two = [quest(1, (0, 3), 1)], [quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1)]
    coins = [MixedMerlin(0, [3, 4], seed, correct=cfg.merlin_correct) for seed in range(2000)]
    assert not any(m.corrects(q, a, log) for m in coins for q, log in ((1, []), (2, []), (2, one), (3, one)) for a in (1, 2, 5))
    assert abs(sum(m.corrects(3, 1, two) for m in coins) / 2000 - 0.9) < 0.03
    assert "until two quests have failed nothing" in " ".join(INFORMED["last_chance"].split())


def test_the_blind_merlin_shares_the_mixed_table_and_never_uses_the_secret():
    base, cfg = load_config("configs/arena/merlin_mixed.yaml"), load_config("configs/arena/merlin_blind.yaml")
    off = {"merlin_correct", "merlin_correct_last"}
    assert cfg.model_dump(exclude=off) == base.model_dump(exclude=off) and (cfg.merlin_correct, cfg.merlin_correct_last) == (0, 0)
    logs = [], [quest(1, (0, 3), 1)], [quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1)]
    coins = [MixedMerlin(0, [3, 4], seed, correct=cfg.merlin_correct, correct_last=cfg.merlin_correct_last) for seed in range(500)]
    assert not any(m.corrects(q, a, log) for m in coins for log in logs for q in range(1, 6) for a in range(1, 6))


def test_the_blind_merlin_sees_exactly_what_never_sees():
    private = agent("always", Role.MERLIN, 0).private_info
    log = [quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1),
           LogEntry(seq=9, kind="utterance", quest=3, attempt=1, speaker=1, text="I'd like Players 1 and 3 on this one.")]
    shown = []
    for policy, extra in (("never", {}), ("mixed", {"merlin_correct": 0.0, "merlin_correct_last": 0.0})):
        a = agent(policy, Role.MERLIN, 0, {"approve": True}, **extra)
        a.memory.log.extend(log)
        assert asyncio.run(a.vote_on_team(2, 0, 1, [1, 3])) is True  # an evil team, one loss from defeat, and still not corrected
        asyncio.run(a.team_discussion(2, 0, 1, 2))
        shown.append((a._build_system_prompt(), a._memory_context(), a.asked))
    assert shown[0] == shown[1] and len(shown[0][2]) == 2


def test_percival_ignores_quest_1_votes_with_the_blind_merlin_as_with_the_mixed_ones():
    counts = {p: agent(p, Role.PERCIVAL, 1).memory.percival.quest1_votes for p in ("always", "never", "selective", "mixed")}
    assert counts == {"always": True, "never": True, "selective": False, "mixed": False}


def test_the_new_deals_change_only_the_deals():
    pair = {n: load_config(f"configs/arena/new_deals/merlin_{n}.yaml") for n in ("blind", "mixed25")}
    for name, cfg in pair.items():
        old = load_config(f"configs/arena/merlin_{name}.yaml")
        assert cfg.model_dump(exclude={"base_seed", "num_games"}) == old.model_dump(exclude={"base_seed", "num_games"})
        assert (cfg.base_seed, cfg.num_games, old.base_seed) == (1, 240, 0)
    off = {"merlin_correct", "merlin_correct_last"}
    assert pair["blind"].model_dump(exclude=off) == pair["mixed25"].model_dump(exclude=off)
    old = {tuple(deal(load_config("configs/arena/merlin_blind.yaml"), i).agent_seeds) for i in range(80)}
    for i in range(240):
        a, b = deal(pair["blind"], i), deal(pair["mixed25"], i)
        assert (a.role_names, a.agent_seeds, a.quest_leader) == (b.role_names, b.agent_seeds, b.quest_leader) and tuple(a.agent_seeds) not in old


def test_the_percival_hint_is_the_same_for_both_merlins_and_names_no_seat():
    from experiments.discretion.compare_merlin import INFORMED, PERCIVAL_HINT, main
    assert not any(ch.isdigit() for ch in PERCIVAL_HINT) and "blind" not in PERCIVAL_HINT and "25%" not in PERCIVAL_HINT
    assert all(PERCIVAL_HINT not in text for text in INFORMED.values())
    with pytest.raises(AssertionError, match="goes with --informed"):
        main(["shoot", "--percival-hint", "--runs", "blind=nowhere", "--out", "nowhere.jsonl"])


def test_the_hinted_observer_gets_the_informed_text_plus_the_hint(monkeypatch, tmp_path):
    from experiments.discretion import compare_merlin as c
    seen = {}
    monkeypatch.setattr(c, "load", lambda runs, limit: {n: {0: {"prompt": n, "roles": {0: "Merlin", 1: "Percival", 2: "Servant", 3: "Assassin", 4: "Morgana"}}} for n in runs})
    monkeypatch.setattr(c, "open_cli", lambda *a: (None, None))
    monkeypatch.setattr(c, "observer_prompt", lambda prompt, warning: seen.setdefault(prompt, warning))

    async def answer(*a):
        return {"target": 0, "reason": "x"}

    async def run_jobs(jobs, out, cli):
        for go in jobs.values():
            await go()
    monkeypatch.setattr(c, "ask_tool", answer)
    monkeypatch.setattr(c, "run_jobs", run_jobs)
    for flags, extra in (([], ""), (["--percival-hint"], c.PERCIVAL_HINT)):
        seen.clear()
        c.main(["shoot", "--informed", "--no-report", *flags, "--runs", "blind=x", "mixed25=y", "--out", str(tmp_path / "s.jsonl")])
        assert seen == {n: c.INFORMED[n] + extra for n in ("blind", "mixed25")}


def test_the_advised_merlin_knows_the_secret_and_decides_everything_itself():
    from avalon.llm_agent import MERLIN_ADVICE
    a = agent("advised", Role.MERLIN, 0, {"approve": True, "team": [0, 1, 3]})
    always = agent("always", Role.MERLIN, 0)
    assert a._build_system_prompt() == always._build_system_prompt() + MERLIN_ADVICE and a._memory_context() == always._memory_context()
    assert "[3, 4]" in a._build_system_prompt() and a.merlin_rules is None and a.merlin_mix is None
    a.memory.log.extend([quest(1, (0, 3), 1), quest(2, (0, 1, 4), 1)])
    assert asyncio.run(a.vote_on_team(2, 0, 1, [1, 3])) is True and asyncio.run(a.propose_team(3, 3)) == [0, 1, 3]  # evil teams, and nothing steps in
    assert len(a.asked) == 2
    for role, seat in ((Role.PERCIVAL, 1), (Role.LOYAL_SERVANT, 2), (Role.ASSASSIN, 3), (Role.MORGANA, 4)):
        try:
            other = agent("advised", role, seat)
        except Exception:
            continue
        assert "learned from many games" not in other._build_system_prompt()


def test_the_advised_table_differs_from_the_blind_one_only_in_merlin():
    a, b = load_config("configs/arena/merlin_advised.yaml"), load_config("configs/arena/merlin_blind.yaml")
    off = {"merlin_policy", "merlin_correct", "merlin_correct_last"}
    assert a.merlin_policy == "advised" and a.model_dump(exclude=off) == b.model_dump(exclude=off)
    assert agent("advised", Role.PERCIVAL, 1).memory.percival.quest1_votes is False
    assert all(deal(a, i) == deal(b, i) for i in range(80))


def test_the_new_deals_without_percival_change_only_those_two_seats():
    swap = {"Percival": "Servant", "Morgana": "Minion"}
    for name in ("blind", "mixed25"):
        a, b = (load_config(f"configs/arena/new_deals/{k}_{name}.yaml") for k in ("merlin", "no_percival"))
        assert a.model_dump(exclude={"roles", "percival_condition"}) == b.model_dump(exclude={"roles", "percival_condition"})
        for i in range(240):
            x, y = deal(a, i), deal(b, i)
            assert [swap.get(r, r) for r in x.role_names] == list(y.role_names) and (x.agent_seeds, x.quest_leader) == (y.agent_seeds, y.quest_leader)
