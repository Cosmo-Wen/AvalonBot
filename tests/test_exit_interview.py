from experiments.discretion.exit_interview import flip, flippable, report

LOG = ["#1 [Q1.1] P0 proposed {0,1}", "#2 [Q1.1] Team APPROVED (P0:Y, P1:Y, P2:Y, P3:N, P4:Y)", "#3 [Q1.1] Quest 1 SUCCEEDED, team {0,1}",
       "#4 [Q2.1] P3 proposed {0,1,3}", "#5 [Q2.1] Team APPROVED (P0:N, P1:Y, P2:N, P3:Y, P4:Y)", "#6 [Q2.1] Quest 2 FAILED (1 fail), team {0,1,3}"]


def test_only_votes_that_keep_the_result_are_offered():
    assert [i for i, _ in flippable(LOG, 3)] == [1]  # P3 led the second team
    assert [i for i, _ in flippable(LOG, 0)] == [4]  # P0 led the first team
    assert [i for i, _ in flippable(LOG, 1)] == [1]  # without P1's yes the second team had only two
    assert flippable(LOG, 3)[0][1] == "Quest 1, team {0,1} proposed by P0: P3 voted no"


def test_flip_changes_one_vote_only():
    new = flip(LOG, 1, 3)
    assert new[1] == "#2 [Q1.1] Team APPROVED (P0:Y, P1:Y, P2:Y, P3:Y, P4:Y)"
    assert [a for a, b in zip(LOG, new) if a != b] == [LOG[1]] and LOG[1].count("N") == 1


def test_report_counts_moves_and_skips_unfinished_games():
    rows = [{"key": [g, arm], "target": t} for g, targets in ((0, (1, 1, 2, 1)), (1, (1, 1, 2, 1)), (2, (1, 2, 1, 1)))
            for arm, t in zip(("shot", "again", "most", "least"), targets)] + [{"key": [3, "shot"], "target": 1}]
    assert report(rows) == {"games": 3, "shot_moved": {"again": 1, "most": 2, "least": 0}, "most_only": 2, "least_only": 0, "p": 0.5}
