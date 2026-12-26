# Without Percival: the pilot (December 2026)

When the informed observer missed the mixed Merlin, it named Percival 34 times out of 40. Does Merlin need a decoy at the table to stay hidden?
Here a Servant takes Percival's seat and a Minion takes Morgana's; every other seat and role is the same (`configs/arena/no_percival/`). Setup, pass mark and
tests were fixed at `dfe4468`, before the first game. 1,365 Haiku calls and 15 Opus, no model errors.

**Passed:** good passed 3 quests in 8 of 10 `mixed` games (pass mark: 5). The pilot only checks that the comparison can be measured.

| Seeds 0-9 | mixed, no Percival | mixed, with Percival | never, no Percival | never, with Percival |
|---|---|---|---|---|
| Good passes 3 quests | 8 | 9 | 7 | 7 |
| Informed observer finds Merlin | 4/8 | 2/9 | 3/7 | 1/7 |
| Good wins, informed observer | 4 | 7 | 4 | 6 |

- Ten deals can't answer the question. The gaps lean towards Percival helping Merlin hide, but they are two or three games wide.
- Even a Merlin with no secret should be found about 1 time in 3 here, since the observer has three equal suspects. With Percival it was
  found in 10 of 45 games. So part of any rise would be the lost decoy, not a leak of the secret; `never` is what separates the two.
- For the `never` Merlin, the observer called its pick a one-in-three guess in all 7 games.

**What 80 deals could show.** Test 1 compares about 64 shots with the 31 of 71 (44%) found with Percival. It would catch a rise to 70% about 9 times
in 10, to 65% 7 in 10, and to 60% only 4 in 10. A null result would rule out a large effect, not a small one.
