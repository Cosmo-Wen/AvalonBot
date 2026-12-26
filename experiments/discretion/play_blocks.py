r"""Plays the three Merlin policies in blocks of 10 seeds until the seeds, the quota or the time run out.

Every policy finishes a block before the next one starts, so stopping at any point leaves the same seeds in each. Whether to go on
depends only on usage and the clock: this script never prints who won. After each block the fixed observer takes its shots.

Usage comes from `claude -p "/usage"`. The run ends when the week would pass `--week-stop`; when the 5-hour session passes
`--session-stop` it sleeps until the session resets. Re-running the same command resumes.

    python experiments/discretion/play_blocks.py --seeds 80 --until 08:00
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNS = {"always": "runs/merlin/always", "selective": "runs/merlin/selective", "never": "runs/merlin/never"}
BLOCK = 10


def say(text):
    print(f"{dt.datetime.now():%H:%M:%S} {text}", flush=True)


def parse_usage(text, now):
    r"""{"session", "week": percent used, "reset": when the session resets}. The reset has no year, so it is the next such time."""
    session = re.search(r"Current session: (\d+)% used.*?resets (\w+ \d+), (\d+)(?::(\d+))?(am|pm)", text)
    week = re.search(r"Current week \(all models\): (\d+)% used", text)
    if not week:
        return None
    if not session:  # a session that has not started yet has no reset time
        return {"session": 0, "week": int(week[1]), "reset": now}
    hour = int(session[3]) % 12 + 12 * (session[5] == "pm")
    day = dt.datetime.strptime(f"{now.year} {session[2]}", "%Y %b %d")
    reset = day.replace(hour=hour, minute=int(session[4] or 0))
    return {"session": int(session[1]), "week": int(week[1]), "reset": reset if reset > now - dt.timedelta(days=1) else reset.replace(year=now.year + 1)}


def usage():
    for _ in range(3):
        try:
            text = subprocess.run(["claude", "-p", "/usage"], capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL).stdout
        except subprocess.TimeoutExpired:
            text = ""
        got = parse_usage(text, dt.datetime.now())
        if got:
            return got
        time.sleep(20)
    sys.exit("can't read usage, so stopping")


def health(run_dir):
    r"""(finished games, model errors in them), without outcomes."""
    done = errors = 0
    for path in glob.glob(os.path.join(ROOT, run_dir, "games", "game_*.jsonl")):
        if ".partial." not in path:
            with open(path, encoding="utf-8") as f:
                kinds = [json.loads(line)["type"] for line in f if line.strip()]
            done += kinds[-1:] == ["game_end"]
            errors += kinds.count("llm_error")
    return done, errors


def play(seeds):
    procs = {}
    for name, run_dir in RUNS.items():
        if health(run_dir)[0] < seeds:
            log = open(os.path.join(ROOT, run_dir + ".log"), "a")
            procs[name] = subprocess.Popen([sys.executable, "-m", "arena", "run", "--config", f"configs/arena/merlin_{name}.yaml", "--run-dir", run_dir,
                                            "--num-games", str(seeds)], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    return {name: p.wait() for name, p in procs.items()}


def shoot(seeds):
    return subprocess.run([sys.executable, "experiments/discretion/compare_merlin.py", "shoot", "--no-report", "--limit", str(seeds),
                           "--runs", *(f"{k}={v}" for k, v in RUNS.items())], cwd=ROOT).returncode


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=80)
    parser.add_argument("--until", required=True, help="HH:MM, start no block after this")
    parser.add_argument("--week-stop", type=int, default=90)
    parser.add_argument("--session-stop", type=int, default=80)
    args = parser.parse_args(argv)
    end = dt.datetime.combine(dt.date.today(), dt.time.fromisoformat(args.until))
    end += dt.timedelta(days=end < dt.datetime.now())
    week_cost, session_cost, failures, seeds = 4, 15, 0, BLOCK
    while seeds <= args.seeds:
        u = usage()
        say(f"seeds {seeds - BLOCK}-{seeds - 1}: session {u['session']}%, week {u['week']}%")
        if u["week"] + week_cost > args.week_stop:
            return say("week limit reached: done")
        if u["session"] + session_cost > args.session_stop:
            wake = u["reset"] + dt.timedelta(minutes=2)
            if wake > end:
                return say("the session resets after the deadline: done")
            say(f"waiting for the session reset at {u['reset']:%H:%M}")
            while dt.datetime.now() < wake:
                time.sleep(60)
            continue
        if dt.datetime.now() > end:
            return say("deadline reached: done")
        codes = play(seeds)
        shot = shoot(seeds) if not any(codes.values()) else 1
        after = usage()
        week_cost, session_cost = max(week_cost, after["week"] - u["week"] + 1), max(session_cost, after["session"] - u["session"] + 2)
        for name, run_dir in RUNS.items():
            done, errors = health(run_dir)
            say(f"  {name}: {done} games finished, {errors} model errors")
        if any(codes.values()) or shot:
            failures += 1
            say(f"  block not finished (exit codes {codes}, shots {shot})")
            if failures == 3:
                return say("three failed blocks: stopping for a look")
            continue
        failures, seeds = 0, seeds + BLOCK
    say("all seeds played: done")


if __name__ == "__main__":
    main()
