from experiments.discretion.say_vs_vote import named, stance


def test_stance_takes_only_clear_first_person_sides():
    assert stance("I'm fine with Players 0 and 3. Let's see how it goes.") == 1
    assert stance("I\u2019ll approve it, since nobody has evidence yet.") == 1
    assert stance("I'm voting no on Players 1 and 4, since Player 1 failed.") == 0
    assert stance("I'm not comfortable with this team.") == 0
    for unclear in ("Player 2 will approve it.", "I'd reject any team that includes both.", "I'll approve if Player 1 explains.",
                    "I'll approve it. I'm rejecting it.", "Let's vote."):
        assert stance(unclear) is None


def test_named_reads_the_ways_players_write_a_team():
    assert named("I'm leaning toward Players 0, 2, and 3 here", 0) == [0, 2, 3]
    assert named("I think {3, 4} is cleanest", 3) == [3, 4]
    assert named("P0 and me for Quest 1", 4) == [0, 4]
    assert named("Player 1 and Player 2 on Quest 2", 1) == [1, 2]
    assert named("Player 3 looks quiet", 1) is None
