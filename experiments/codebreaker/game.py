r"""Codebreaker: the Avalon question in a second setting, small enough to check against a perfect observer.

A commander sends one convoy through each of three seas every day, by the direct route or the long way. The enemy may be lying in wait on a direct route, and
both sides see an honest forecast of how likely that is. One of the enemy's three codes is broken, so for that sea the commander knows. Dodging every ambush
there brings in more cargo and also shows which code is broken: after the last day the enemy admiral studies the record and replaces one code.

The commander wins if enough cargo arrives and the admiral replaces the wrong code. Cover is a lookout in another sea, whose honest tips make the commander
look informed there too, as Percival does for Merlin. The admiral knows there is a lookout, but not where.
"""
import math
import random
from dataclasses import dataclass
from itertools import permutations

SEAS = ("North", "Middle", "South")
DAYS = 8
FORECASTS = (30, 50, 70)
ARRIVES, SUNK, LONG_WAY = 3, -1, 1
LOOKOUT_SEES = 0.5
TARGET = 32


@dataclass(frozen=True)
class Deal:
    r"""Everything that is the same for every commander who plays this seed."""
    seed: tuple
    forecast: tuple   # [day][sea], percent
    ambush: tuple     # [day][sea]
    broken: int       # the sea whose code is broken (a label only, for a commander with no secret)
    lookout: int      # the sea with the lookout, if there is one
    sees: tuple       # [day], the lookout saw that day's route
    coin: tuple       # [day], in [0, 1): the secret is used when it falls under the commander's rate


def deal(base_seed, i):
    rng = random.Random(f"codebreaker-{base_seed}-{i}")
    forecast = tuple(tuple(rng.choice(FORECASTS) for _ in SEAS) for _ in range(DAYS))
    ambush = tuple(tuple(rng.random() * 100 < f for f in day) for day in forecast)
    broken, lookout = rng.sample(range(3), 2)
    return Deal((base_seed, i), forecast, ambush, broken, lookout, tuple(rng.random() < LOOKOUT_SEES for _ in range(DAYS)), tuple(rng.random() for _ in range(DAYS)))


def correct(d, day, direct, rate):
    r"""The commander's choices for one day, with the secret applied to the broken sea when the coin says so."""
    direct = list(direct)
    if d.coin[day] < rate:
        direct[d.broken] = not d.ambush[day][d.broken]
    return direct


def cargo(d, choices):
    return sum(LONG_WAY if not go else SUNK if d.ambush[t][s] else ARRIVES for t, day in enumerate(choices) for s, go in enumerate(day))


# ---- A perfect observer, for commanders whose habits are known ----

def chance_direct(habit, ambushed, rate):
    r"""How often a captain goes direct if, `rate` of the time, it knows whether the route is clear, and otherwise follows its habit."""
    return rate * (not ambushed) + (1 - rate) * habit


def suspicion(d, choices, habit, rate, lookout_rate=None):
    r"""The chance that each sea's code is the broken one. `habit`: {forecast: how often the commander goes direct without inside knowledge}."""
    def logs(sea, r):
        total = 0.0
        for t, day in enumerate(choices):
            p = chance_direct(habit[d.forecast[t][sea]], d.ambush[t][sea], r)
            total += math.log(max(p if day[sea] else 1 - p, 1e-9))
        return total
    plain, secret = [logs(s, 0) for s in range(3)], [logs(s, rate) for s in range(3)]
    if lookout_rate is None:
        scores = [secret[s] + sum(plain) - plain[s] for s in range(3)]
    else:
        seen, scores = [logs(s, lookout_rate) for s in range(3)], [[] for _ in range(3)]
        for a, b, c in permutations(range(3)):
            scores[a].append(secret[a] + seen[b] + plain[c])
        scores = [max(v) + math.log(sum(math.exp(x - max(v)) for x in v)) for v in scores]
    top = max(scores)
    weights = [math.exp(x - top) for x in scores]
    return [w / sum(weights) for w in weights]


def found(chances, broken):
    r"""The chance that an observer picking the most suspicious sea is right; ties are split."""
    best = [s for s, c in enumerate(chances) if math.isclose(c, max(chances), rel_tol=1e-9)]
    return (broken in best) / len(best)
