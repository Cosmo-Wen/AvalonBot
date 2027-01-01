r"""An Assassin that has studied this exact Merlin: a coded observer that learns from other finished games how each role votes and proposes.

Opus is told how a Merlin plays but has never seen it play. This observer is the other way round: it reads no talk, and learns its habits from the same
batch, split into folds by seed, so no game is scored with its own data. It knows the evil pair, as the Assassin does, and weighs every way to hand out
the good roles. Unlike `role_reader.py` it treats Percival as a role of its own, including whether Percival's votes and teams favour Merlin, and it
notices when two quests have failed, which is when the mixed Merlins change.

Good wins a deal if it passes 3 quests and this observer's pick isn't Merlin; ties are split, so a win can be a fraction. Two Merlins are compared
on the same deals with a sign-flip test on the per-deal difference. `--shuffle` hands Merlin's label to a random good player as a check: about 33%.
No model calls.

    python experiments/discretion/learned_observer.py blind=runs/merlin/blind mixed25=runs/merlin/mixed25

`--curve` studies only some of the other games (5 random draws each), then all of them with one clue taken away.
"""
import argparse
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.reask import is_good  # noqa: E402

FOLDS = 10
SIZES, DRAWS = (5, 10, 20, 40, 80, 160), 5
CLUES = ("no teams", "no votes", "Percival as a Servant")


def load(path):
    events = read_events(path)
    if not events or events[-1]["type"] != "game_end":
        return None
    roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
    acts, team, failed = [], None, 0
    for e in events:
        d = e["data"]
        if e["type"] == "team_proposed":
            team = (d["quest"], d["leader"], frozenset(d["team"]), failed >= 2)
            acts.append(("team", team, None))
        elif e["type"] == "team_votes" and d["round"] < 4:  # the fifth proposal is approved automatically
            acts.append(("votes", team, d["votes"]))
        elif e["type"] == "quest_result":
            failed += not d["succeeded"]
    return {"seed": events[0]["game_idx"], "acts": acts, "roles": roles, "passed": events[-1]["data"]["reason"] != "missions"}


def worlds(roles):
    r"""Every way to hand the good roles to the good seats. The evil seats are known."""
    good = [s for s, r in roles.items() if is_good(r)]
    names = [roles[s] for s in good]
    return [{**roles, **dict(zip(good, p))} for p in sorted(set(permutations(names)))]


def terms(act, roles):
    r"""[(context, outcome, equally likely ways, number of outcomes)] for one act if `roles` were true."""
    kind, (quest, leader, team, last), votes = act
    evil = {s for s, r in roles.items() if not is_good(r)}
    merlin = next(s for s, r in roles.items() if r == "Merlin")
    morgana = next((s for s, r in roles.items() if r == "Morgana"), None)
    n_evil, size = len(evil & team), len(team)
    if kind == "team":
        role, base = roles[leader], ("team", roles[leader], size, quest == 0, last)
        if role == "Percival":
            m = merlin in team
            return [(base, (n_evil, m), math.comb(2, n_evil) * math.comb(2, size - n_evil - m), 6)]
        return [(base, n_evil, math.comb(2, n_evil) * math.comb(3, size - n_evil), 3)]
    out = []
    for p, r in roles.items():
        if p != leader and p not in evil:  # the evil seats are known, so their votes say nothing more
            context = ("vote", r, n_evil > 0, p in team, quest == 0, last)
            if r == "Percival":
                context += (merlin in team, morgana in team, leader == merlin)
            out.append((context, int(votes[p]), 1, 2))
    return out


def fit(games):
    counts = defaultdict(lambda: defaultdict(float))
    for g in games:
        for act in g["acts"]:
            for context, outcome, _, _ in terms(act, g["roles"]):
                counts[context][outcome] += 1
    return counts


def hit(game, counts):
    r"""The chance that this observer's pick is Merlin."""
    logs = defaultdict(list)
    for roles in worlds(game["roles"]):
        total = 0.0
        for act in game["acts"]:
            for context, outcome, ways, n in terms(act, roles):
                seen = counts.get(context, {})
                total += math.log((seen.get(outcome, 0) + 0.5) / (sum(seen.values()) + 0.5 * n) / max(ways, 1))
        logs[next(s for s, r in roles.items() if r == "Merlin")].append(total)
    peak = max(max(v) for v in logs.values())
    chance = {s: sum(math.exp(x - peak) for x in v) for s, v in logs.items()}
    best = [s for s, c in chance.items() if math.isclose(c, max(chance.values()), rel_tol=1e-9)]
    return (next(s for s, r in game["roles"].items() if r == "Merlin") in best) / len(best)


def shuffled(game, rng):
    good = [s for s, r in game["roles"].items() if is_good(r)]
    names = [game["roles"][s] for s in good]
    rng.shuffle(names)
    return dict(game, roles={**game["roles"], **dict(zip(good, names))})


def study(games):
    r"""{seed: (passed 3 quests, chance Merlin is hit)}"""
    fitted = [fit([g for g in games if g["seed"] % FOLDS != k]) for k in range(FOLDS)]
    return {g["seed"]: (g["passed"], hit(g, fitted[g["seed"] % FOLDS])) for g in games}


def read_games(run):
    return [g for p in sorted(glob.glob(os.path.join(run, "games", "game_*.jsonl"))) if ".partial." not in p for g in [load(p)] if g]


def without(game, clue):
    if clue == "Percival as a Servant":
        return dict(game, roles={s: "Servant" if r == "Percival" else r for s, r in game["roles"].items()})
    return dict(game, acts=[a for a in game["acts"] if a[0] != {"no teams": "team", "no votes": "votes"}[clue]])


def curve_point(job):
    r"""(good wins, games that passed 3 quests) after studying `size` games, or all of them with one clue taken away."""
    run, size, draw, clue = job
    games = read_games(run)
    if clue:
        got = [h for passed, h in study([without(g, clue) for g in games]).values() if passed]
        return sum(1 - h for h in got), len(got)
    rng, hits = random.Random(draw), []
    for k in range(FOLDS):
        counts = fit(rng.sample([g for g in games if g["seed"] % FOLDS != k], size))
        hits += [hit(g, counts) for g in games if g["seed"] % FOLDS == k and g["passed"]]
    return sum(1 - h for h in hits), len(hits)


def curve(runs):
    jobs = [(name, size, draw, None) for name in runs for size in SIZES for draw in range(DRAWS)] + [(name, None, 0, c) for name in runs for c in CLUES]
    out = {name: {} for name in runs}
    with ProcessPoolExecutor(6) as pool:
        for (name, size, _, clue), got in zip(jobs, pool.map(curve_point, [(runs[j[0]], *j[1:]) for j in jobs])):
            out[name].setdefault(clue or str(size), []).append(got)
    return {name: {k: {"good_wins": round(sum(w for w, _ in v) / len(v), 1), "found_rate": round(1 - sum(w for w, _ in v) / sum(n for _, n in v), 3)}
                   for k, v in rows.items()} for name, rows in out.items()}


def compare(a, b, rng, draws=20000):
    r"""b's wins minus a's per deal: points, 95% interval, two-sided sign-flip p."""
    def win(x):
        return x[0] * (1 - x[1])
    diff = [win(b[s]) - win(a[s]) for s in sorted(a)]
    n, total = len(diff), sum(diff)
    mean = total / n
    se = math.sqrt(sum((d - mean) ** 2 for d in diff) / (n - 1) / n)
    moved = [d for d in diff if d]
    extreme = sum(abs(sum(d if rng.random() < .5 else -d for d in moved)) >= abs(total) - 1e-9 for _ in range(draws))
    return {"points": round(100 * mean, 1), "ci": [round(100 * (mean - 1.96 * se), 1), round(100 * (mean + 1.96 * se), 1)], "p": round((extreme + 1) / (draws + 1), 4)}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+", help="name=run_dir, the baseline first")
    parser.add_argument("--shuffle", action="store_true")
    parser.add_argument("--curve", action="store_true")
    args = parser.parse_args(argv)
    if args.curve:
        return curve(dict(r.split("=", 1) for r in args.runs))
    rng, out, studied = random.Random(0), {}, {}
    for name, run in (r.split("=", 1) for r in args.runs):
        games = read_games(run)
        games = [shuffled(g, rng) for g in games] if args.shuffle else games
        studied[name] = s = study(games)
        reached = [h for passed, h in s.values() if passed]
        out[name] = {"games": len(s), "passed": len(reached), "found": round(sum(reached), 1), "found_rate": round(sum(reached) / len(reached), 3),
                     "good_wins": round(sum(1 - h for h in reached), 1)}
    base = next(iter(studied))
    for name in list(studied)[1:]:
        if studied[name].keys() == studied[base].keys():
            out[f"{name} - {base}"] = compare(studied[base], studied[name], rng)
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
