r"""What do actions alone give away? A coded observer that reads votes, proposals and quest results, and no talk.

It weighs all 30 worlds (which two players are evil, which good player is Merlin). How evil players, Merlin and the other good players
vote and propose is learned from other games of the same batch: games are split into folds by seed, and no game is scored with
its own data. So the observer has studied how these players behave, which makes it a harder test than an observer who has not.

    evil      an outsider who knows nothing names the evil pair (chance 10%)
    merlin    the Assassin, who knows the evil pair, names Merlin (chance 33%), in games that reach the shot

`results` alone is what the quests show; anything above it comes from how players acted. `--blend evil` asks what the evil pair's own votes
add: their votes are redrawn at the rate Servants vote in the same spot, the observer relearns from games changed the same way, and the drop
is what those votes gave away. `--blend merlin` does it for Merlin. Teams and results stay as played, so this is about reading votes, not
about how such a game would have gone. (Hiding a player's votes instead would point at them: nobody else could be weighed.)
`--quests 2` stops after quest 2, before much is proven. `--shuffle` hands Merlin's label to a random good player in every game, as a check:
the `merlin` column should fall to chance. No model calls.

    python experiments/discretion/role_reader.py sol=runs/sol/chat_only,runs/sol/belief_graph,runs/sol/rule_graph
"""
import argparse
import glob
import itertools
import json
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.reask import is_good  # noqa: E402

WORLDS = [(frozenset(e), m) for e in itertools.combinations(range(5), 2) for m in range(5) if m not in e]
CHANNELS = {"results": ("results",), "results + votes": ("results", "votes"), "results + proposals": ("results", "proposals"),
            "everything": ("results", "votes", "proposals")}
FOLDS = 10
DRAWS = 20  # blended games are random, so their scores are averaged over this many


def load(path, quests=5, shuffle=None):
    events = read_events(path)
    if not events or events[-1]["type"] != "game_end":
        return None
    roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
    acts, team = [], None
    for e in events:
        d = e["data"]
        if e["type"] == "team_proposed":
            team = (d["quest"], d["round"], d["leader"], frozenset(d["team"]))
            acts.append(("proposals", team, None))
        elif e["type"] == "team_votes" and d["round"] < 4:  # the fifth proposal is approved automatically
            acts.append(("votes", team, d["votes"]))
        elif e["type"] == "quest_result":
            acts.append(("results", team, d["num_fails"]))
    world = (frozenset(s for s, r in roles.items() if not is_good(r)), next(s for s, r in roles.items() if r == "Merlin"))
    acts = [a for a in acts if a[1][0] < quests]
    if shuffle is not None:
        world = (world[0], shuffle.choice([p for p in range(5) if p not in world[0]]))
    return {"seed": events[0]["game_idx"], "acts": acts, "world": world, "shot": events[-1]["data"]["reason"] != "missions"}


def terms(act, world, only=None):
    r"""[(context, outcome, number of equally likely ways)] for one act if `world` were true."""
    (kind, (quest, _, leader, team), seen), (evil, merlin) = act, world
    n_evil = len(evil & team)

    def who(p):
        return "evil" if p in evil else "merlin" if p == merlin else "good"
    if kind == "results":
        return [(("results", n_evil, len(team)), min(seen, 3), 1)]
    if kind == "proposals":
        ways = math.comb(2, n_evil) * math.comb(3, len(team) - n_evil)
        return [(("proposals", who(leader), len(team), quest == 0), n_evil, ways)]
    return [(("votes", who(p), min(n_evil, 1), p in team, quest == 0, len(team)), int(seen[p]), 1) for p in range(5) if p != leader and only in (None, p)]


def blended(games, who, rng):
    r"""The same games with the votes of `who` ("evil" or "merlin") redrawn at the Servants' rate in the same spot."""
    counts, out = fit(games), []
    for g in games:
        evil, merlin = g["world"]
        chosen, acts = evil if who == "evil" else {merlin}, []
        for kind, team, seen in g["acts"]:
            if kind == "votes":
                seen = list(seen)
                for p in chosen - {team[2]}:
                    (context, _, _), = [t for t in terms((kind, team, [0] * 5), (evil, merlin), only=p)]
                    c = counts.get((context[0], "good", *context[2:]), {})
                    seen[p] = rng.random() < (c.get(1, 0) + 0.5) / (sum(c.values()) + 1)
            acts.append((kind, team, seen))
        out.append({**g, "acts": acts})
    return out


def fit(games):
    counts = defaultdict(lambda: defaultdict(float))
    for g in games:
        for act in g["acts"]:
            for context, outcome, _ in terms(act, g["world"]):
                counts[context][outcome] += 1
    return counts


def log_weight(game, world, counts, channels):
    total = 0.0
    for act in game["acts"]:
        if act[0] not in channels:
            continue
        if act[0] == "results" and act[2] > len(world[0] & act[1][3]):
            return -math.inf  # more fails than evil players on the team
        for context, outcome, ways in terms(act, world):
            seen = counts.get(context, {})
            total += math.log((seen.get(outcome, 0) + 0.5) / (sum(seen.values()) + 0.5 * (2 if act[0] == "votes" else 3)) / ways)
    return total


def score(game, counts, channels):
    r"""(chance the outsider names the evil pair, chance the Assassin names Merlin); ties are split."""
    logs = {w: log_weight(game, w, counts, channels) for w in WORLDS}
    peak = max(logs.values())
    pairs, merlins = defaultdict(float), {}
    for (evil, merlin), v in logs.items():
        pairs[evil] += math.exp(v - peak)
        if evil == game["world"][0]:
            merlins[merlin] = v

    def top(table, truth):
        best = [k for k, v in table.items() if math.isclose(v, max(table.values()), rel_tol=1e-9)]
        return (truth in best) / len(best)
    return top(pairs, game["world"][0]), top(merlins, game["world"][1])


def interval(values, rng):
    means = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(2000))
    return [round(means[50], 2), round(means[1949], 2)]


def read(groups, limit=None, quests=5, blend=None, shuffle=None):
    r"""Each group is one batch of games by the same kind of players: rates are learned within it."""
    out, rng = {}, random.Random(0)
    for name, dirs in groups.items():
        games = [g for d in dirs for p in sorted(glob.glob(os.path.join(d, "games", "game_*.jsonl"))) if ".partial." not in p
                 for g in [load(p, quests, shuffle)] if g and (limit is None or g["seed"] < limit)]
        tables = [blended(games, blend, rng) for _ in range(DRAWS)] if blend else [games]
        got = {label: [[0.0, 0.0] for _ in games] for label in CHANNELS}
        for table in tables:
            fitted = [fit([g for g in table if g["seed"] % FOLDS != k]) for k in range(FOLDS)]
            for label, channels in CHANNELS.items():
                for total, g in zip(got[label], table):
                    for i, x in enumerate(score(g, fitted[g["seed"] % FOLDS], channels)):
                        total[i] += x / len(tables)
        out[name] = {"games": len(games), "reached_shot": sum(g["shot"] for g in games)}
        for label in CHANNELS:
            evil, merlin = [x for x, _ in got[label]], [y for (_, y), g in zip(got[label], games) if g["shot"]]
            out[name][label] = {"evil": round(sum(evil) / len(evil), 3), "evil_ci": interval(evil, rng),
                                "merlin": round(sum(merlin) / len(merlin), 3), "merlin_ci": interval(merlin, rng)}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("groups", nargs="+", help="name=run_dir[,run_dir...]")
    parser.add_argument("--limit", type=int, help="only seeds below this")
    parser.add_argument("--quests", type=int, default=5)
    parser.add_argument("--blend", choices=["evil", "merlin"])
    parser.add_argument("--shuffle", action="store_true")
    args = parser.parse_args(argv)
    groups = {k: v.split(",") for k, v in (g.split("=", 1) for g in args.groups)}
    print(json.dumps(read(groups, args.limit, args.quests, args.blend, random.Random(1) if args.shuffle else None), indent=1))


if __name__ == "__main__":
    main()
