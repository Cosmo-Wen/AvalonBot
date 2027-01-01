import asyncio
import json
import random
from types import SimpleNamespace

from experiments.codebreaker import play
from experiments.codebreaker.game import DAYS, SEAS, cargo, correct, deal, found, suspicion
from experiments.codebreaker.perfect import HABIT, table
from experiments.codebreaker.perfect import play as coded


class Cli:
    r"""Goes direct at 30%, the long way otherwise; the first reply of each game is unusable."""
    def __init__(self):
        self.seen = []

    async def complete(self, system, transcript):
        prompt = transcript[-1][1]
        self.seen.append((system, prompt))
        if len(self.seen) == 1:
            return SimpleNamespace(text="I'd rather not say.")
        odds = prompt.rpartition("direct route: ")[2].split(".")[0].split(", ")
        return SimpleNamespace(text="Sure: " + json.dumps({"reason": "forecast", **{o.split()[0]: "direct" if "30%" in o else "long" for o in odds}}))


def test_a_deal_is_fixed_by_its_seed_and_forecasts_are_honest():
    assert deal(0, 3) == deal(0, 3) != deal(0, 4)
    days = [(f, a) for i in range(600) for d in [deal(5, i)] for t in range(DAYS) for f, a in zip(d.forecast[t], d.ambush[t])]
    for f in (30, 50, 70):
        hits = [a for g, a in days if g == f]
        assert abs(sum(hits) / len(hits) - f / 100) < .03
    assert all(d.broken != d.lookout for d in (deal(5, i) for i in range(50)))


def test_cargo_and_the_coin():
    d = deal(0, 0)
    assert cargo(d, [[False] * 3] * DAYS) == 3 * DAYS
    clear = [[not a for a in day] for day in d.ambush]
    assert cargo(d, clear) == sum(3 if not a else 1 for day in d.ambush for a in day)
    for t in range(DAYS):
        for start in ([True] * 3, [False] * 3):
            assert correct(d, t, start, 0) == start
            got = correct(d, t, start, 1)
            assert got[d.broken] == (not d.ambush[t][d.broken]) and [g for s, g in enumerate(got) if s != d.broken] == start[:2]


def test_a_perfect_observer_guesses_without_a_secret_and_knows_with_all_of_it():
    def rate(use, cover):
        hits = 0
        for i in range(300):
            d = deal(1, i)
            hits += found(suspicion(d, coded(d, HABIT, use, cover, random.Random(i)), HABIT, use, cover or None), d.broken)
        return hits / 300
    assert abs(rate(0, 0) - 1 / 3) < 1e-9 and rate(1, 0) > .95
    assert .4 < rate(.5, .5) < .58  # a secret used as often as the lookout sees can't be told from the lookout
    got = table(400, covers=(0, .5), rates=(0, .5))
    assert got[0, .5][2] < got[0, 0][2] and got[.5, .5][2] > got[.5, 0][2]


def test_a_game_hides_the_secret_from_everyone_it_should():
    d, cli = deal(0, 1), Cli()
    row = asyncio.run(play.play_one(cli, d, "blind", True))
    assert row["retries"] == 1 and len(row["choices"]) == DAYS and row["cargo"] == cargo(d, row["choices"])
    for t in range(DAYS):
        assert row["choices"][t] == [f == 30 for f in d.forecast[t]]
    assert all("Decoded" not in p and "broken the code used" not in s for s, p in cli.seen)
    fixed = play.corrected({"key": ["blind", True, 0, 1], **row}, "coin100")
    assert fixed["key"] == ["coin100", True, 0, 1] and fixed["cargo"] >= row["cargo"] and fixed["cargo"] == cargo(d, fixed["choices"])
    assert all(fixed["choices"][t][d.broken] == (not d.ambush[t][d.broken]) for t in range(DAYS))
    assert play.corrected({"key": ["blind", True, 0, 1], **row}, "coin0")["choices"] == row["choices"]
    cli = Cli()
    asyncio.run(play.play_one(cli, d, "own", False))
    assert all(f"broken the code used in the {SEAS[d.broken]} sea" in s and "ookout" not in s + p and "Decoded message" in p for s, p in cli.seen)
    shown = play.admiral_prompt(d, row["choices"], "own", True)
    assert "Decoded" not in shown and "Lookout's report" not in shown and "forecast" in shown  # no reasons, no reports


def test_reading_answers():
    assert play.read_choice('{"reason": "x", "North": "direct", "Middle": "long", "South": "Long way"}') == ([True, False, False], "x")
    assert play.read_choice('{"North": "direct"}') is None and play.read_choice("direct") is None
    assert play.read_sea('thinking {"sea": "North"} then {"reason": "r", "sea": "south"}') == 2 and play.read_sea('{"sea": "Baltic"}') is None


def test_the_studied_admiral_learns_a_leaky_commander_and_only_guesses_at_a_blind_one(tmp_path):
    for use, low, high in ((1, .9, 1), (0, .2, .46)):
        games = [(d, coded(d, HABIT, use, 0, random.Random(i)), False) for i in range(200) for d in [deal(2, i)]]
        assert low <= sum(play.studied(games)) / 200 <= high
