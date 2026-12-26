import asyncio

import pytest

from arena.config import ArenaConfig
from avalon.engine import Role
from avalon.llm_agent import DECOY_MERLIN, DECOY_PERCIVAL, LLMAgent

ROLES = ["Merlin", "Percival", "Servant", "Assassin", "Morgana"]


def agent(role, strategy, **info):
    a = LLMAgent(player_id=0, role=role, condition="chat_only", api_key="test", percival_condition="four_world",
                 speech_strategy=strategy)
    a.set_private_info({"role": role, "side": role not in (Role.ASSASSIN, Role.MORGANA), "seen_evil": [],
                        "percival_game": True, **info})
    return a


def test_only_merlin_and_percival_get_decoy_speech():
    percival = {"merlin_candidates": [1, 2]}
    assert DECOY_MERLIN in agent(Role.MERLIN, "decoy")._build_system_prompt()
    assert DECOY_PERCIVAL in agent(Role.PERCIVAL, "decoy", **percival)._build_system_prompt()
    for role in (Role.LOYAL_SERVANT, Role.ASSASSIN, Role.MORGANA):
        assert agent(role, "decoy")._build_system_prompt() == agent(role, "default")._build_system_prompt()
    assert DECOY_MERLIN not in agent(Role.MERLIN, "default")._build_system_prompt()


def test_percival_is_given_suspects_only_once_its_table_has_some():
    a = agent(Role.PERCIVAL, "decoy", merlin_candidates=[1, 2])
    prompts = []

    async def speak(prompt, **_):
        prompts.append(prompt)
        return "ok"
    a._call_llm = speak
    asyncio.run(a.team_discussion(0, 0, 1, 2))
    a.memory.percival.log_weights = [0.0, -9.0, -9.0, -9.0]
    asyncio.run(a.team_discussion(1, 0, 1, 3))
    assert "top suspects" not in prompts[0]
    world = a.memory.percival.worlds[0]
    assert all(f"Player {p} (" in prompts[1].split("top suspects")[1] for p in world.evil)


def test_decoy_needs_the_belief_table_and_keeps_old_hashes():
    seats = [{"provider": "fake"} for _ in range(5)]
    plain = ArenaConfig(seats=seats, roles=ROLES, percival_condition="four_world")
    assert plain.config_hash() != ArenaConfig(seats=seats, roles=ROLES, percival_condition="four_world", speech_strategy="decoy").config_hash()
    with pytest.raises(ValueError):
        ArenaConfig(seats=seats, roles=ROLES, speech_strategy="decoy")
