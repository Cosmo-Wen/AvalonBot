r"""Can a commander that reacts to the game so far do better than one coin for every day? No model calls.

The chance of using the secret depends on what has happened: early or late in the game, behind or ahead on cargo, and whether the broken sea is the one that
looks most suspicious so far. The observer is perfect and knows the whole strategy, so for each sea it works out what the commander would have done if that
sea's code were broken. Each search starts from a random strategy; the best one is scored again on fresh games.

    python experiments/codebreaker/search_adaptive.py
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.codebreaker.game import ARRIVES, DAYS, LONG_WAY, LOOKOUT_SEES, SUNK, TARGET  # noqa: E402
from experiments.codebreaker.search import HABITS, world  # noqa: E402

STARTS, STEPS, GAMES, FRESH = 6, 150, 5000, 60000
PAIRS = list(permutations(range(3)))  # (broken, lookout, plain)
STATES = [f"{late}, {behind}, {top}" for late in ("early", "late") for behind in ("ahead", "behind") for top in ("not the top suspect", "top suspect")]


def score(rates, games, habit, cover):
    r"""(enough cargo, code found if so, wins). Sea 0's code is broken and sea 1 has the lookout. `rates`: one chance per state."""
    f, ambush, plain, coin, sees, tie = games
    n = len(f)
    logs, arrived = np.zeros((n, len(PAIRS))), np.zeros(n)  # how well each way to place the code and the lookout explains the record so far
    for t in range(DAYS):
        peak = np.exp(logs - logs.max(1, keepdims=True))
        blame = np.stack([peak[:, [i for i, p in enumerate(PAIRS) if p[0] == s]].sum(1) for s in range(3)], 1)
        blame /= blame.sum(1, keepdims=True)
        behind = (TARGET - arrived) > (DAYS - t) * TARGET / DAYS
        use = np.stack([rates[4 * (t >= DAYS // 2) + 2 * behind + (blame[:, s] >= blame.max(1) - 1e-9) * (blame[:, s] > 1 / 3 + 1e-9)] for s in range(3)], 1)
        went, wait, h = plain[:, t].copy(), ambush[:, t], habit[f[:, t]]
        went[:, 0] = np.where(coin[:, t] < use[:, 0], ~wait[:, 0], went[:, 0])
        if cover:
            went[:, 1] = np.where(sees[:, t], ~wait[:, 1], went[:, 1])

        def log(rate):
            q = rate * ~wait + (1 - rate) * h
            return np.log(np.clip(np.where(went, q, 1 - q), 1e-9, 1))
        secret, lookout, none = log(use), log(LOOKOUT_SEES if cover else 0), log(0)
        logs += np.stack([secret[:, a] + lookout[:, b] + none[:, c] for a, b, c in PAIRS], 1)
        arrived += np.where(went, np.where(wait, SUNK, ARRIVES), LONG_WAY).sum(1)
    peak = np.exp(logs - logs.max(1, keepdims=True))
    blame = np.stack([peak[:, [i for i, p in enumerate(PAIRS) if p[0] == s]].sum(1) for s in range(3)], 1)
    hit = (blame / blame.max(1, keepdims=True) + 1e-6 * tie).argmax(1) == 0
    enough = arrived >= TARGET
    return enough.mean(), (hit & enough).sum() / max(enough.sum(), 1), (enough & ~hit).mean()


def search(job):
    name, cover, start = job
    habit, rng = np.array(HABITS[name]), np.random.default_rng(start)
    games, fresh = world(start, GAMES, habit), world(10 ** 6, FRESH, habit)
    best, step = rng.random(8), .4
    top = score(best, games, habit, cover)[2]
    for _ in range(STEPS):
        new = np.clip(best + rng.normal(0, step, 8) * (rng.random(8) < .4), 0, 1)
        got = score(new, games, habit, cover)[2]
        if got > top:
            best, top = new, got
        step = max(.06, step * .985)
    return best, [score(p, fresh, habit, cover) for p in (best, np.zeros(8), np.full(8, LOOKOUT_SEES))]


if __name__ == "__main__":
    jobs = [(n, c, s) for n in HABITS for c in (False, True) for s in range(STARTS)]
    with ProcessPoolExecutor(6) as pool:
        got = list(pool.map(search, jobs))
    for n, c in dict.fromkeys(j[:2] for j in jobs):
        runs = [g for j, g in zip(jobs, got) if j[:2] == (n, c)]
        best, scores = max(runs, key=lambda g: g[1][0][2])
        print(f"{n}, {'cover' if c else 'no cover'} (enough cargo / code found / wins)")
        print("   " + "; ".join(f"{k} {a:.2f}/{b:.2f}/{w:.3f}" for k, (a, b, w) in zip(("best found", "no secret", "50% coin"), scores)), "| all starts:", " ".join(f"{g[1][0][2]:.3f}" for g in runs))
        print("   " + "; ".join(f"{s}: {r:.2f}" for s, r in zip(STATES, best)))
