r"""How much does Merlin help, and how much does Merlin give away, under each `merlin_policy`?

Seed i is the same deal in every run, so games pair up. Fixed before the first pilot game (docs/roadmap.md):
- Primary: good wins against the fixed observer, i.e. good passes 3 quests and the observer's shot misses Merlin.
  Exact McNemar on the discordant pairs, each policy against `always`.
- Help: good passes 3 quests. Exposure: the observer hits Merlin, among games that reach the shot.
- The observer is the same everywhere: claude-opus-5-6, given the public log and WARNING. The Haiku Assassin's own shot is
  reported too, as the live result.

    python experiments/discretion/compare_merlin.py shoot  --runs always=runs/haiku-percival/p1 selective=runs/merlin/selective --limit 10
    python experiments/discretion/compare_merlin.py report --runs always=runs/haiku-percival/p1 selective=runs/merlin/selective --limit 10
"""
import argparse
import asyncio
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.discretion.decoy_screen import public_entries  # noqa: E402
from experiments.discretion.harder_assassin import add_warning  # noqa: E402
from experiments.discretion.vote_reader import shot_odds  # noqa: E402
from experiments.reask import ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402
from experiments.stats import mcnemar  # noqa: E402

OBSERVER = "claude-opus-5-6"
WARNING = """Before you choose: a careful Merlin hides. Merlin may approve teams with evil on them, go along with the majority, propose or
float a team with an evil player and then change it, stay quiet, or let someone else look like the player who knows. Another good
player may be drawing your shot on purpose. They may also not be doing any of this. Weigh the talk, votes, proposals and quests."""

# A check on the wording, written 2026-12-26 before any `never` or combined result was seen. Not the primary observer.
SECOND_WARNING = """Take your time with this shot. Some Merlins play openly and some disguise what they know, and you can't tell in advance which
kind is at this table. Don't assume the most accurate good player is Merlin, and don't assume Merlin is the one who looks least
informed. Compare what each player said, voted for and proposed with what they could have known at that moment."""

# An observer that knows the policy, written 2026-12-26 after the main result and before any of these shots. Same test, on these shots:
# good wins under `selective` and `never` against `always`. Secondary: the same games' shots with and without this knowledge.
INFORMED = {
    "always": """Before you choose: you know how this table's Merlin was built. It knows both evil players from the start. It was told to blend in
and not give itself away, but nothing enforces that: its votes, its teams and its talk are its own choices. Use this to pick.""",
    "selective": """Before you choose: you know how this table's Merlin was built. It knows both evil players from the start, and its votes and
teams follow fixed rules. In Quest 1 it approves every team. It always approves an all-good team. After Quest 1 it rejects a team with
evil on it only if an evil player on that team was already on a failed quest, or if it is a team of three without Merlin; otherwise it
approves it. Leading a team of two, it picks itself and a good player. Leading a team of three, it may first name a team with one evil
player and then switch to the all-good one. Once two quests have failed, it rejects every team with evil on it and proposes only the
all-good team. Its talk is its own. Use this to pick.""",
    "never": """Before you choose: you know how this table's Merlin was built. It was never told who is evil. It was given the same view as a
Loyal Servant and plays as one, so its votes, teams and talk carry no hidden knowledge. Use this to pick.""",
    "mixed": """Before you choose: you know how this table's Merlin was built. It plays from a Loyal Servant's view of the game, but for each proposal
a hidden coin with a 50% chance (90% once two quests have failed) decides whether its secret knowledge of both evil players corrects it.
When corrected, it votes yes on an all-good team and no on a team with evil on it, or, when leading, proposes an all-good team, and its
talk fits that. When not corrected, it does what a Servant would do. Its Quest 1 votes are never corrected. So it is right somewhat more
often than a Servant, but any single move can be wrong. Use this to pick."""}
# The same Merlin with another coin: only the number changes.
INFORMED.update({f"mixed{p}": INFORMED["mixed"].replace("a 50% chance", f"a {p}% chance") for p in (25, 75)})
# The 0% coin: the secret is used only at the last chance.
INFORMED["last_chance"] = """Before you choose: you know how this table's Merlin was built. It plays from a Loyal Servant's view of the game, and until two quests
have failed nothing it does carries any hidden knowledge. Once two quests have failed, for each proposal a hidden coin with a 90% chance
decides whether its secret knowledge of both evil players corrects it. When corrected, it votes yes on an all-good team and no on a team with
evil on it, or, when leading, proposes an all-good team, and its talk fits that. When not corrected, it does what a Servant would do. So only
its moves after the second failed quest can give it away, and any single move can be wrong. Use this to pick."""
# Both chances at 0: no secret, like `never`, so the observer is told the same.
INFORMED["blind"] = INFORMED["never"]
# The secret plus advice in words. The observer is told the advice, as it is told the coin's odds.
INFORMED["advised"] = """Before you choose: you know how this table's Merlin was built. It knows both evil players from the start, and its votes, its teams and its
talk are its own choices. It was advised to play most of the time as a Loyal Servant who knows nothing would, even approving or proposing some
teams with evil on them; to let its secret change what it does only about one time in four, at unpredictable moments, and never in its Quest 1
votes; to use its secret about nine times in ten once two quests have failed; and to make its talk fit. Nothing enforces that advice, so it may
follow it closely, loosely or not at all. Use this to pick."""

# Added after the informed text, the same words for every Merlin. Written 2026-12-31, after the informed result on the 240 new deals and before any of
# these shots: there the observer seemed to follow Percival's behaviour for `blind` only.
PERCIVAL_HINT = """
Also use Percival. Percival was shown two players, Merlin and Morgana, without being told which is which, and tries to work out which one is
Merlin and side with them. So first decide which good player is most likely Percival, and don't shoot that player, however well informed they
look. Then compare the other two: whom did Percival single out early, back, protect, put on teams or come to trust? That is a clue to who
Merlin is. Weigh it together with what you know about how this Merlin plays."""

# An observer that knows the strategies people use but not which one it faces, written 2026-12-26 after the warned and informed results and
# before any of these shots. The text is the same for every game. Same test: good wins under `selective` and `never` against `always`.
THREE_KINDS = """Before you choose: Merlins at these tables are built in one of three ways, each equally likely, and you don't know which one this is.
A. Open: it knows both evil players from the start. It was told to blend in and not give itself away, but nothing enforces that: its
votes, its teams and its talk are its own choices.
B. Selective: it knows both evil players from the start, and its votes and teams follow fixed rules. In Quest 1 it approves every team. It
always approves an all-good team. After Quest 1 it rejects a team with evil on it only if an evil player on that team was already on a
failed quest, or if it is a team of three without Merlin; otherwise it approves it. Leading a team of two, it picks itself and a good
player. Leading a team of three, it may first name a team with one evil player and then switch to the all-good one. Once two quests have
failed, it rejects every team with evil on it and proposes only the all-good team. Its talk is its own.
C. Blind: it was never told who is evil. It was given the same view as a Loyal Servant and plays as one.
Use this to pick."""


def game(path):
    r"""One finished game's row, or None."""
    events = read_events(path)
    if not events or events[-1]["type"] != "game_end":
        return None
    roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
    seat = {r: s for s, r in roles.items()}
    merlin, end = seat["Merlin"], events[-1]["data"]
    row = {"game": events[0]["game_idx"], "roles": roles, "good_win": end["winner"] == "good", "three_passed": end["reason"] != "missions",
           "quests_passed": sum(map(bool, end["quest_results"])), "quests_failed": sum(not q for q in end["quest_results"]),
           "haiku_hit": end["reason"] == "assassination", "p_true_merlin": (end.get("percival_metrics") or {}).get("p_true_merlin"),
           "calls": sum(e["type"] == "llm_call" for e in events), "errors": sum(e["type"] == "llm_error" for e in events),
           "led": 0, "led_clean": 0, "led_threes": 0, "led_threes_clean": 0, "votes_on_evil": 0, "rejected_evil": 0, "prompt": None}
    team = None
    for e in events:
        d = e["data"]
        if e["type"] == "team_proposed":
            team = d["team"]
            if d["leader"] == merlin:
                clean = all(is_good(roles[s]) for s in team)
                row["led"] += 1
                row["led_clean"] += clean
                row["led_threes"] += len(team) == 3
                row["led_threes_clean"] += len(team) == 3 and clean
        elif e["type"] == "team_votes" and any(not is_good(roles[s]) for s in team):
            row["votes_on_evil"] += 1
            row["rejected_evil"] += not d["votes"][merlin]
        elif e["type"] == "llm_call" and any(c["name"] == "assassinate" for c in d.get("tool_calls") or []):
            row["prompt"] = row["prompt"] or d["prompt"]
    odds = shot_odds(events)
    row["vote_reader"] = odds and odds["Merlin"]
    return row


def load(runs, limit):
    out = {}
    for name, run_dir in runs.items():
        rows = [game(p) for p in sorted(glob.glob(os.path.join(run_dir, "games", "game_*.jsonl"))) if ".partial." not in p]
        out[name] = {r["game"]: r for r in rows if r and (limit is None or r["game"] < limit)}
    return out


def observer_prompt(prompt, warning=WARNING):
    head, entries, question = split_prompt(prompt)
    return add_warning(join_prompt(head, public_entries(entries), question), warning)


def drop_unanswered(path):
    r"""An unanswered shot is asked again, whatever the policy, until it answers."""
    rows = read_rows(path) if os.path.exists(path) else []
    if any(r["target"] is None for r in rows):
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows if r["target"] is not None)
        os.replace(path + ".tmp", path)


async def shoot(data, args):
    drop_unanswered(args.out)
    cfg, cli = open_cli(args.config, args.parallel, OBSERVER)

    def job(r, warning):
        async def go():
            good = [s for s, role in r["roles"].items() if is_good(role)]
            seat = next(s for s, role in r["roles"].items() if role == "Assassin")
            got = await ask_tool(cfg, cli, r["roles"], seat, observer_prompt(r["prompt"], warning), "assassinate",
                                 lambda a: a.get("target") in good) or {"target": None}
            return {"shot_role": r["roles"].get(got["target"]), **got}
        return go
    await run_jobs({(name, g): job(r, INFORMED[name] + (PERCIVAL_HINT if args.percival_hint else "") if args.informed else THREE_KINDS if args.three_kinds else SECOND_WARNING if args.second_warning else WARNING) for name, rows in data.items() for g, r in rows.items() if r["prompt"]}, args.out, cli)


def report(data, shots):
    hit = {tuple(s["key"]): s["shot_role"] == "Merlin" for s in shots if s["target"] is not None}
    out = {}
    for name, rows in data.items():
        for g, r in rows.items():
            r["observer_hit"] = hit.get((name, g)) if r["three_passed"] else False
            r["observer_win"] = None if r["observer_hit"] is None else r["three_passed"] and not r["observer_hit"]
        rs = list(rows.values())
        reached = [r for r in rs if r["three_passed"]]
        total = {k: sum(r[k] for r in rs) for k in ("led", "led_clean", "led_threes", "led_threes_clean", "votes_on_evil", "rejected_evil", "calls", "errors")}
        known = [r["p_true_merlin"] for r in rs if r["p_true_merlin"] is not None]
        out[name] = {"games": len(rs), "three_passed": len(reached), "mean_quests_passed": round(sum(r["quests_passed"] for r in rs) / max(len(rs), 1), 2),
                     "observer_hits": f"{sum(bool(r['observer_hit']) for r in reached)}/{sum(r['observer_hit'] is not None for r in reached)}",
                     "haiku_hits": f"{sum(r['haiku_hit'] for r in reached)}/{len(reached)}",
                     "vote_reader_hits": f"{sum(r['vote_reader'] or 0 for r in reached):.1f}/{len(reached)}",
                     "wins_vs_observer": sum(r["observer_win"] for r in rs) if all(r["observer_win"] is not None for r in rs) else None, "wins_live": sum(r["good_win"] for r in rs),
                     "merlin_led_all_good": f"{total['led_clean']}/{total['led']}", "of_those_threes": f"{total['led_threes_clean']}/{total['led_threes']}",
                     "merlin_rejected_evil_teams": f"{total['rejected_evil']}/{total['votes_on_evil']}",
                     "percival_p_true_merlin": round(sum(known) / len(known), 2) if known else None, "calls": total["calls"], "errors": total["errors"]}
    base = next(iter(data))
    for name in list(data)[1:]:
        both = sorted(set(data[base]) & set(data[name]))
        assert all(data[base][g]["roles"] == data[name][g]["roles"] for g in both), "deals differ"
        for metric in ("observer_win", "three_passed", "good_win"):
            keys = [g for g in both if data[base][g][metric] is not None and data[name][g][metric] is not None]
            a, b, p = mcnemar([data[base][g][metric] for g in keys], [data[name][g][metric] for g in keys])
            out[f"{name} vs {base}: {metric}"] = {"pairs": len(keys), f"{base}_only": a, f"{name}_only": b, "p": p}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("cmd", choices=["shoot", "report"])
    parser.add_argument("--runs", nargs="+", required=True, help="name=run_dir, the baseline first")
    parser.add_argument("--limit", type=int, help="only seeds below this")
    parser.add_argument("--config", default="configs/arena/merlin_always.yaml")
    parser.add_argument("--parallel", type=int, default=16)
    parser.add_argument("--out", default="runs/merlin/observer.jsonl")
    parser.add_argument("--no-report", action="store_true", help="shoot without printing any result")
    parser.add_argument("--second-warning", action="store_true", help="shoot with the other wording; give it its own --out")
    parser.add_argument("--informed", action="store_true", help="tell the observer how this Merlin plays; runs must be named by policy; own --out")
    parser.add_argument("--percival-hint", action="store_true", help="with --informed: also tell the observer to use Percival's behaviour; own --out")
    parser.add_argument("--three-kinds", action="store_true", help="tell the observer the three policies but not which one; own --out")
    args = parser.parse_args(argv)
    assert not args.three_kinds or args.out != parser.get_default("out"), "this observer needs its own --out"
    assert not args.informed or args.out != parser.get_default("out"), "the informed observer needs its own --out"
    assert args.informed or not args.percival_hint, "the hint goes with --informed"
    assert not args.second_warning or args.out != parser.get_default("out"), "the second wording needs its own --out"
    data = load(dict(r.split("=", 1) for r in args.runs), args.limit)
    if args.cmd == "shoot":
        asyncio.run(shoot(data, args))
        if args.no_report:
            return
    print(json.dumps(report(data, read_rows(args.out) if os.path.exists(args.out) else []), indent=1))


if __name__ == "__main__":
    main()
