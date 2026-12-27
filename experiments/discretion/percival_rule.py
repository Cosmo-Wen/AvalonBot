r"""Does Percival's quest 1 rule favour one Merlin policy? No model calls.

`never` and `always` let Percival's four-world table count quest 1 votes; `selective` and `mixed` make it ignore them. So `never` and the
mixed Merlins differ in Percival too. This replays finished games and asks, at each of Percival's later decisions, what each rule would
have done given the same history. The rule a game was played with must reproduce every real decision, or the replay is wrong. Fifth votes are left out: the game approves them.

    python experiments/discretion/percival_rule.py runs/merlin/never runs/merlin/last_chance
"""
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from avalon.arena_adapter import ArenaGraphAdapter  # noqa: E402
from avalon.percival import PercivalBelief  # noqa: E402
from experiments.discretion.compare_merlin import read_events  # noqa: E402

RULES = {"counts": True, "ignores": False}  # what happens to quest 1 votes


def replay(path):
    events = read_events(Path(path))
    seat = {s["role"]: s["seat"] for s in events[0]["data"]["seats"]}
    percival, evil = seat["Percival"], {seat["Assassin"], seat["Morgana"]}
    adapter = ArenaGraphAdapter(merlin_graph=False)
    for event in events:
        adapter.feed(event)
    memory = adapter.memories[percival]
    tables = {name: PercivalBelief(percival, memory.private.merlin_candidates, quest1_votes=q1) for name, q1 in RULES.items()}
    out, differs = Counter(games=1), False
    for entry in memory.log:
        team = tuple(sorted(entry.members)) if entry.kind in ("proposal", "team_vote") else None
        if team and entry.quest > 1 and (entry.leader == percival) == (entry.kind == "proposal") and (entry.kind == "proposal" or entry.attempt < 5):
            if entry.kind == "proposal":
                kind, real = "teams", team
                choice = {n: tuple(sorted(t.best_team(len(team)))) for n, t in tables.items()}
                bad = {n: bool(evil & set(c)) for n, c in choice.items()}
            else:
                kind, real = "votes", dict(entry.votes)[percival]
                choice = {n: t.approves(entry.members, entry.leader) for n, t in tables.items()}
                bad = {n: c == bool(evil & set(team)) for n, c in choice.items()}
            out[kind] += 1
            out[f"{kind}_differ"] += choice["counts"] != choice["ignores"]
            differs |= choice["counts"] != choice["ignores"]
            for n in RULES:
                out[f"{kind}_wrong_if_{n}"] += bad[n]
                out[f"{kind}_match_{n}"] += choice[n] == real
        for table in tables.values():
            table.update(entry)
    out["games_with_a_different_decision"] += differs
    return out


def main(runs):
    report = {}
    with ProcessPoolExecutor(4) as pool:
        for run in map(Path, runs):
            games = [str(p) for p in sorted((run / "games").glob("*.jsonl")) if "partial" not in p.name]
            total = sum(pool.map(replay, games), Counter())
            assert any(total[f"teams_match_{n}"] == total["teams"] and total[f"votes_match_{n}"] == total["votes"] for n in RULES), run
            report[run.name] = dict(sorted(total.items()))
    return report


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1:]), indent=1))
