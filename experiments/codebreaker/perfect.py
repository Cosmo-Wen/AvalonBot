r"""How much of a secret should a commander use when a perfect observer is watching? No model calls.

The observer knows the commander's habits, how often the secret is used and how often the lookout sees, but not which sea is which. Prints, for each
strength of cover, how often enough cargo arrives / the admiral then finds the broken code / the commander wins.

    python experiments/codebreaker/perfect.py --games 4000
"""
import argparse
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.codebreaker.game import TARGET, cargo, correct, deal, found, suspicion  # noqa: E402

RATES = (0, .25, .5, .75, 1)
HABIT = {30: .9, 50: .5, 70: .1}


def play(d, habit, rate, cover, rng):
    r"""One coded commander. With cover, the lookout's tip is always followed."""
    choices = []
    for t, forecast in enumerate(d.forecast):
        direct = [rng.random() < habit[f] for f in forecast]
        if cover and rng.random() < cover:
            direct[d.lookout] = not d.ambush[t][d.lookout]
        choices.append(correct(d, t, direct, rate))
    return choices


def cell(job):
    games, habit, target, cover, rate = job
    passed = hits = 0
    for i in range(games):
        d = deal("perfect", i)
        choices = play(d, habit, rate, cover, random.Random(i))
        if cargo(d, choices) >= target:
            passed += 1
            hits += found(suspicion(d, choices, habit, rate, cover or None), d.broken)
    return passed / games, hits / max(passed, 1), (passed - hits) / games


def table(games, habit=HABIT, target=TARGET, covers=RATES, rates=RATES, workers=1):
    jobs = {(c, r): (games, habit, target, c, r) for c in covers for r in rates}
    if workers == 1:
        return {k: cell(j) for k, j in jobs.items()}
    with ProcessPoolExecutor(workers) as pool:
        return dict(zip(jobs, pool.map(cell, jobs.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=4000)
    parser.add_argument("--target", type=int, default=TARGET)
    parser.add_argument("--habit", type=json.loads, help='how often the commander goes direct at each forecast, e.g. {"30":1,"50":0.4,"70":0}')
    args = parser.parse_args()
    got = table(args.games, {int(k): v for k, v in args.habit.items()} if args.habit else HABIT, args.target, workers=6)
    print("cover \\ secret used" + "".join(f"{r:>18.0%}" for r in RATES))
    for cover in RATES:
        print(f"{cover:>19.0%}" + "".join(f"{'%.2f/%.2f/%.2f' % got[cover, r]:>18}" for r in RATES))
