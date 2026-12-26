import itertools
import math
import random

from experiments.discretion.role_reader import WORLDS, blended, fit, log_weight, score, terms


def game(seed, informed="merlin"):
    r"""Five random teams. The `informed` side approves exactly the teams that suit it; everyone else approves everything."""
    rng = random.Random(seed)
    seats = rng.sample(range(5), 5)
    evil, merlin, acts = frozenset(seats[3:]), seats[0], []
    for q, size in enumerate((2, 3, 2, 3, 3)):
        t = (q, 0, rng.randrange(5), frozenset(rng.sample(range(5), size)))
        dirty = bool(t[3] & evil)
        votes = [not dirty if informed == "merlin" and p == merlin else dirty if informed == "evil" and p in evil else True for p in range(5)]
        acts += [("votes", t, votes), ("results", t, min(len(t[3] & evil), 1))]
    return {"seed": seed, "acts": acts, "world": (evil, merlin), "shot": True}


def test_worlds_and_proof():
    assert len(WORLDS) == 30
    g = game(0)
    counts = fit([g])
    failed = next(t for k, t, fails in g["acts"] if k == "results" and fails)
    clear = next(w for w in WORLDS if not w[0] & failed[3]) if len(failed[3]) == 2 else None
    assert clear is None or log_weight(g, clear, counts, ("results",)) == -math.inf
    assert log_weight(g, g["world"], counts, ("results",)) > -math.inf


def rate(informed, channels, column, blend=None):
    games = [game(i, informed) for i in range(450)]
    if blend:
        games = blended(games, blend, random.Random(0))
    counts = fit(games[:300])
    return sum(score(g, counts, channels)[column] for g in games[300:]) / 150


def test_merlin_is_found_by_votes_only_when_the_votes_are_informed():
    assert rate("merlin", ("results", "votes"), 1) > 0.8
    assert 0.2 < rate(None, ("results", "votes"), 1) < 0.47
    assert math.isclose(rate("merlin", ("results",), 1), 1 / 3)


def test_blending_votes_takes_away_what_they_showed():
    for side, column in (("merlin", 1), ("evil", 0)):
        nothing = rate(side, ("results",), column)
        shown = rate(side, ("results", "votes"), column) - nothing
        assert shown > 0.1
        assert abs(rate(side, ("results", "votes"), column, blend=side) - nothing) < shown / 2


def test_every_team_is_counted_once():
    world = (frozenset({3, 4}), 0)
    for size in (2, 3):
        ways = {}
        for team in itertools.combinations(range(5), size):
            (_, n, w), = terms(("proposals", (0, 0, 1, frozenset(team)), None), world)
            ways.setdefault(n, []).append(w)
        assert all(len(v) == v[0] for v in ways.values())
