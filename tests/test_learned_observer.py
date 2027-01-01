import random

from experiments.discretion.learned_observer import compare, hit, fit, study, terms, without, worlds

ROLES = {0: "Merlin", 1: "Percival", 2: "Servant", 3: "Assassin", 4: "Morgana"}


def game(seed, roles, merlin_votes_truth, rng):
    acts = []
    evil = {s for s, r in roles.items() if r in ("Assassin", "Morgana")}
    merlin = next(s for s, r in roles.items() if r == "Merlin")
    for quest in (1, 2, 3):
        team = frozenset(rng.sample(range(5), 2))
        leader = rng.choice(sorted(evil))
        votes = {p: rng.random() < .5 for p in range(5)}
        if merlin_votes_truth:
            votes[merlin] = not evil & team
        acts.append(("votes", (quest, leader, team, False), votes))
    return {"seed": seed, "acts": acts, "roles": roles, "passed": True}


def deals(n, rng):
    for i in range(n):
        names = list(ROLES.values())
        rng.shuffle(names)
        yield i, dict(enumerate(names))


def test_it_learns_an_accurate_merlin_and_only_guesses_a_random_one():
    for truth, low, high in ((True, .6, 1), (False, .2, .47)):
        rng = random.Random(4)
        got = study([game(i, r, truth, rng) for i, r in deals(300, rng)])
        assert low < sum(h for _, h in got.values()) / 300 < high


def test_worlds_keep_the_evil_seats_and_cover_every_good_role():
    w = worlds(ROLES)
    assert len(w) == 6 and all(x[3] == "Assassin" and x[4] == "Morgana" for x in w)
    assert len(worlds({0: "Merlin", 1: "Servant", 2: "Servant", 3: "Assassin", 4: "Minion"})) == 3


def test_a_game_it_learned_nothing_about_is_a_guess():
    g = game(0, ROLES, True, random.Random(0))
    assert abs(hit(dict(g, acts=[]), fit([])) - 1 / 3) < 1e-9
    assert all(p not in (3, 4) for act in g["acts"] for p in [c for c, *_ in terms(act, ROLES)])


def test_the_comparison_counts_wins_per_deal():
    a = {i: (True, 1.0) for i in range(40)}
    b = {i: (True, 0.0 if i < 20 else 1.0) for i in range(40)}
    got = compare(a, b, random.Random(0), 2000)
    assert got["points"] == 50.0 and got["p"] < .01 and compare(a, a, random.Random(0), 200)["p"] == 1.0


def test_taking_a_clue_away():
    g = game(0, ROLES, True, random.Random(0))
    g["acts"].append(("team", (1, 0, frozenset({0, 1}), False), None))
    assert [a[0] for a in without(g, "no votes")["acts"]] == ["team"] and "team" not in [a[0] for a in without(g, "no teams")["acts"]]
    assert len(worlds(without(g, "Percival as a Servant")["roles"])) == 3
