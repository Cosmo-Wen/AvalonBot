r"""One page that shows how each character decided: said out loud, chose, and why in private.

For every team vote it lines up what each player told the table, how they voted, the private reason they
gave with the vote, and whether the vote was right given the true roles. A map of all votes in the game
shows who reads the table well and when. With --talk (talk_probe.py output), re-asked votes also show how
that player votes when the talk is removed.

A private reason is what the model wrote with its choice, not proof of what caused it; the re-asked votes are.

    python experiments/discretion/decision_trace.py runs/haiku-percival/p1 --games 0 5 12 --out runs/decisions.html
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.reask import is_good, read_rows  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decision_trace.html")


def trace(events, run, talk=None):
    r"""One game as {roles, votes: [...], shot, ...}; each vote carries the quest's talk and every player's reason."""
    start, end = events[0]["data"], events[-1]["data"]
    roles = {s["seat"]: s["role"] for s in start["seats"]}
    evil = {s for s, r in roles.items() if not is_good(r)}
    by_code = {s for s, r in roles.items() if r == "Percival" and start.get("percival_condition") == "four_world"}
    game = {"id": f"{os.path.basename(os.path.normpath(run))}-{events[0]['game_idx']}", "run": os.path.basename(os.path.normpath(run)),
            "seed": events[0]["game_idx"], "roles": [roles[s] for s in sorted(roles)], "evil": sorted(evil),
            "winner": end["winner"], "reason": end["reason"], "votes": [], "shot": None}
    said, private, quest = {}, {}, None
    for e in events:
        d = e["data"]
        if e["type"] == "discussion":
            if d["quest"] != quest:
                said, quest = {}, d["quest"]
            said[d["seat"]] = d["text"]
        elif e["type"] == "llm_call":
            for c in d.get("tool_calls") or []:
                if c["name"] in ("vote_on_team", "propose_team", "assassinate"):
                    try:
                        args = json.loads(c["arguments"] or "{}")
                    except json.JSONDecodeError:
                        continue
                    private[(c["name"], d["seat"])] = args.get("reason") or args.get("reasoning") or ""
        elif e["type"] == "team_proposed":
            leader = d["leader"]
            game["votes"].append({
                "quest": d["quest"] + 1, "round": d["round"] + 1, "leader": leader, "team": d["team"],
                "clean": not evil & set(d["team"]), "said": [said.get(s, "") for s in sorted(roles)], "fresh": d["round"] == 0,
                "pick": "From the four-world belief table, not the model." if leader in by_code else private.pop(("propose_team", leader), "")})
        elif e["type"] == "team_votes":
            v = game["votes"][-1]
            hammer = v["round"] == 5
            v["vote"] = [bool(x) for x in d["votes"]]
            v["why"] = ["Fifth proposal: approved automatically." if hammer else "From the four-world belief table, not the model."
                        if s in by_code else private.pop(("vote_on_team", s), "") for s in sorted(roles)]
            again = (talk or {}).get((events[0]["game_idx"], v["quest"])) if v["round"] == 1 else None
            if again:
                v["again"] = again
        elif e["type"] == "team_result":
            game["votes"][-1]["approved"] = d["approved"]
        elif e["type"] == "quest_result":
            game["votes"][-1]["passed"] = d["succeeded"]
        elif e["type"] == "assassination":
            game["shot"] = {"by": d["assassin"], "at": d["target"], "hit": d["hit_merlin"], "why": private.get(("assassinate", d["assassin"]), "")}
    return game


def load_talk(path):
    r"""{(game, quest): {seat, arm: approved}} from talk_probe.py rows."""
    out = {}
    for r in read_rows(path):
        _, game, quest, arm = r["key"]
        out.setdefault((game, quest), {"seat": r["seat"]})[arm] = r["approve"]
    return out


def render(games):
    data = json.dumps(games, ensure_ascii=False).replace("<", "\\u003c")
    with open(TEMPLATE, encoding="utf-8") as f:
        return f.read().replace("/*GAMES*/[]", data)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+")
    parser.add_argument("--games", type=int, nargs="*", help="seeds to include (default: all)")
    parser.add_argument("--talk", help="talk_probe.py output for these games")
    parser.add_argument("--out", default="runs/decisions.html")
    args = parser.parse_args(argv)
    talk = load_talk(args.talk) if args.talk else None
    games = []
    for run in args.runs:
        for path in sorted(glob.glob(os.path.join(run, "games", "game_*.jsonl"))):
            if ".partial." in path:
                continue
            events = read_events(path)
            if events[-1]["type"] == "game_end" and (not args.games or events[0]["game_idx"] in args.games):
                games.append(trace(events, run, talk))
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render(games))
    print(f"{len(games)} games -> {args.out}")


if __name__ == "__main__":
    main()
