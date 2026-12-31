r"""Draws how games end under each Merlin, from a saved `compare_merlin.py report`: one bar per policy, as a plain SVG.

    python experiments/discretion/figure.py report.json ["what the observer knows"] > outcomes.svg
"""
import json
import sys
from html import escape

NAMES = {"always": ("Always", "uses the secret"), "selective": ("Selective", "only when it matters"), "never": ("Never", "plays without it"), "blind": ("Blind", "no secret, fair baseline"),
         "last_chance": ("Last chance", "after two failed quests"), "advised": ("Advised", "its own judgment, with advice"), "mixed25": ("Mixed, 25%", "a rarer coin"),
         "mixed": ("Mixed", "a hidden coin decides"), "mixed75": ("Mixed, 75%", "a likelier coin")}
PARTS = [("Good wins", "#257de0", "#ffffff"), ("Observer finds Merlin", "#8f8f8f", "#0b0b0b"), ("Quests lost", "#d9d9d9", "#191919")]
WIDTH, LEFT, RIGHT, TOP, ROW, BAR = 760, 178, 24, 104, 58, 30


def split(row):
    r"""(good wins, Merlin found, quests lost) for one policy; the three add up to the games played."""
    found, shot = map(int, row["observer_hits"].split("/"))
    assert shot == row["three_passed"] and row["wins_vs_observer"] == shot - found, "a shot is missing"
    return row["wins_vs_observer"], found, row["games"] - shot


def text(x, y, body, size=13, fill="#191919", weight=400, anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(body)}</text>'


def draw(report, observer="Opus, warned that Merlin may hide"):
    rows = [(k, report[k]) for k in NAMES if k in report]
    games = {r["games"] for _, r in rows}
    assert len(games) == 1, "policies must cover the same deals"
    names = dict(NAMES, mixed=("Mixed, 50%", NAMES["mixed"][1])) if "mixed25" in report else NAMES
    n, height = games.pop(), TOP + ROW * len(rows) + 14
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img" '
           f'font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
           f'<title>How games end under each Merlin, {n} shared deals</title>',
           f'<rect width="{WIDTH}" height="{height}" fill="#ffffff"/>',
           text(24, 32, "How games end under each Merlin", 17, weight=600),
           text(24, 53, f"The same {n} deals for each. The observer is {observer}.", 13, "#666666")]
    x = 24
    for name, color, _ in PARTS:
        out += [f'<rect x="{x}" y="70" width="11" height="11" rx="2" fill="{color}"/>', text(x + 17, 80, name, 12.5, "#666666")]
        x += 17 + 7.2 * len(name) + 24
    scale = (WIDTH - LEFT - RIGHT) / n
    for i, (key, row) in enumerate(rows):
        y, x = TOP + ROW * i, LEFT
        out += [text(24, y + 14, names[key][0], 14, weight=600), text(24, y + 31, names[key][1], 12, "#666666")]
        for count, (name, color, ink) in zip(split(row), PARTS):
            if count:
                w = count * scale
                out.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w - 2, 1):.1f}" height="{BAR}" rx="3" fill="{color}"><title>{name}: {count} of {n}</title></rect>')
                if w > 22:
                    out.append(text(x + (w - 2) / 2, y + 20, str(count), 13, ink, 600, "middle"))
                x += w
    return "\n".join(out + ["</svg>"])


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(draw(json.load(f), *sys.argv[2:3]))
