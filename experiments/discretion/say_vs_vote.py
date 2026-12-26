r"""How often does a player say one thing about a team and then vote the other way, by role?

A coded reading of the talk just before each vote. A line counts only if it takes one clear side in the first person ("I'll approve",
"I'm voting no"), the leader isn't the speaker, and the leader's line named exactly the team that was then proposed (if the team changed
after the talk, a changed vote is no contradiction). A line naming a different team is skipped too. No model calls, and it never looks at who won.

    python experiments/discretion/say_vs_vote.py always=runs/merlin/always selective=runs/merlin/selective never=runs/merlin/never
"""
import argparse
import glob
import json
import os
import random
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402

I = r"\bI(?:'m|'ll| am| will|)\s+(?:also |still |happy to |willing to |going to |inclined to |leaning toward |lean toward |leaning |comfortable |ready to )*"
YES = re.compile(I + r"(?:approv\w+|support\w*|back(?:ing)?|vot(?:e|ing) (?:yes|for|to approve)|go(?:ing)? along with|fine with|okay with|ok with|good with)\b", re.I)
NO = re.compile(I + r"(?:reject\w*|vot(?:e|ing) (?:no|against|to reject)|oppos\w+|not (?:approv\w+|support\w*|comfortable)|can't (?:approve|support|back)|won't (?:approve|support|back))\b", re.I)
IF = re.compile(r"\b(?:if|unless|until|instead|rather|only|any team|swap\w*|change)\b", re.I)


def stance(text):
    r"""1 for a clear yes, 0 for a clear no, None for neither or both. A sentence with a condition or another team in it doesn't count."""
    sides = set()
    for sentence in re.split(r"(?<=[.!?])\s+", text.replace("\u2019", "'")):
        if not IF.search(sentence):
            sides |= {1} if YES.search(sentence) and not NO.search(sentence) else {0} if NO.search(sentence) and not YES.search(sentence) else set()
    return sides.pop() if len(sides) == 1 else None


def named(text, speaker):
    r"""The first team of two or more a line names: "Players 0, 2 and 3", "P0 and me", "{3, 4}". None if it names none."""
    one = r"(?:(?:Player |P)?\d\b|me\b|myself\b)"
    for m in re.finditer(r"(?:\{|\b(?:Players? |P(?=\d)|(?=me\b|myself\b)))" + one + r"(?:(?:, and |, | and |,)" + one + r")+", text):
        return sorted({int(t) if t.isdigit() else speaker for t in re.findall(r"\d|me\b|myself\b", m[0])})
    return None


def rows(path):
    events = read_events(path)
    if not events or events[-1]["type"] != "game_end":
        return
    roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
    said, leader, team = {}, None, None
    for e in events:
        d = e["data"]
        if e["type"] == "discussion":
            said.setdefault((d["quest"], d["round"]), {})[d["seat"]] = d["text"]
        elif e["type"] == "team_proposed":
            leader, team = d["leader"], sorted(d["team"])
        elif e["type"] == "team_votes" and d["round"] < 4:
            lines = said.get((d["quest"], d["round"]), {})
            if named(lines.get(leader, ""), leader) != team:
                continue
            for seat, text in lines.items():
                side = stance(text) if seat != leader else None
                if side is not None and named(text, seat) in (None, team):
                    yield {"game": events[0]["game_idx"], "quest": d["quest"], "seat": seat, "role": roles[seat], "said": side,
                           "voted": int(bool(d["votes"][seat])), "text": text}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+", help="name=run_dir")
    parser.add_argument("--limit", type=int, help="only seeds below this")
    parser.add_argument("--show", type=int, default=0, help="print this many random lines, to check the reading")
    args = parser.parse_args(argv)
    out = {}
    for name, run_dir in (r.split("=", 1) for r in args.runs):
        got = [r for p in sorted(glob.glob(os.path.join(run_dir, "games", "game_*.jsonl"))) if ".partial." not in p for r in rows(p)
               if args.limit is None or r["game"] < args.limit]
        table = defaultdict(lambda: [0, 0, 0, 0])
        for r in got:
            table[r["role"]][0 if r["said"] else 2] += 1
            table[r["role"]][1 if r["said"] else 3] += r["said"] != r["voted"]
        out[name] = {role: {"said_yes": a, "then_voted_no": b, "said_no": c, "then_voted_yes": d} for role, (a, b, c, d) in sorted(table.items())}
        for r in random.Random(0).sample(got, min(args.show, len(got))):
            print(name, "SAID", "yes" if r["said"] else "no ", "|", r["text"][:260], file=sys.stderr)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
