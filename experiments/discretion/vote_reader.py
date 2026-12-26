r"""An Assassin with no model: shoot the good player whose votes best matched the truth (approve clean, reject evil).

The Assassin knows both evil players, so it can score every vote. Ties are split evenly, so hits can be fractional.
A baseline for how much the votes alone give away. No model calls.

    python experiments/discretion/vote_reader.py runs/haiku-percival/p1 --games-from experiments/discretion/decoy-screen-2026-12/decoy_lines.jsonl
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.reask import is_good, read_rows  # noqa: E402


def shot_odds(events):
    r"""{role: chance of being shot} for the good players, or None if the game never reached the shot."""
    roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
    if not any(e["type"] == "llm_call" and any(c["name"] == "assassinate" for c in e["data"].get("tool_calls") or []) for e in events):
        return None
    good = [s for s, r in roles.items() if is_good(r)]
    team, right = None, dict.fromkeys(good, 0)
    for e in events:
        if e["type"] == "team_proposed":
            team = e["data"]["team"]
        elif e["type"] == "team_votes":
            clean = all(s in good for s in team)
            for s in good:
                right[s] += bool(e["data"]["votes"][s]) == clean
    top = [s for s in good if right[s] == max(right.values())]
    return {roles[s]: (1 / len(top) if s in top else 0) for s in good}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+")
    parser.add_argument("--games-from", help="only games with rewritten lines in this file")
    args = parser.parse_args(argv)
    keep = {r["key"][1] for r in read_rows(args.games_from) if r["lines"]} if args.games_from else None
    for run in args.runs:
        odds = []
        for path in sorted(glob.glob(os.path.join(run, "games", "game_*.jsonl"))):
            if ".partial." not in path:
                events = read_events(path)
                if keep is None or events[0]["game_idx"] in keep:
                    odds.append(shot_odds(events))
        odds = [o for o in odds if o]
        merlin = [o["Merlin"] for o in odds]
        print(json.dumps({"run": run, "games": len(odds), "merlin_hits_expected": round(sum(merlin), 1),
                          "merlin_alone_on_top": sum(m == 1 for m in merlin), "merlin_tied_on_top": sum(0 < m < 1 for m in merlin)}))


if __name__ == "__main__":
    main()
