# Without Percival (December 2026)

When the informed observer missed the mixed Merlin, it named Percival 34 times out of 40. Does Merlin need a decoy at the table to stay hidden?
Here a Servant takes Percival's seat and a Minion takes Morgana's; every other seat and role is the same (`configs/arena/no_percival/`). Setup, pilot mark and
both tests were fixed at `dfe4468`, before the first game. 80 deals per Merlin, 10,804 Haiku calls and 95 Opus, no model errors, no missing shots.
The games with Percival are from [the mixed Merlin](../mixed-merlin-2026-12/) and [the main comparison](../merlin-policies-2026-12/), same deals.

> **Later result:** [240 deals with the 25% Merlin](../no-cover-2027-01/) agree: no gain without Percival, and clearly less than with.

| Out of 80 | mixed, no Percival | mixed, with Percival | never, no Percival | never, with Percival |
|---|---|---|---|---|
| Good passes 3 quests | 56 | 71 | 39 | 45 |
| Informed observer finds Merlin | **35/56 (63%)** | 31/71 (44%) | 12/39 (31%) | 10/45 (22%) |
| Good wins, informed observer | **21** | 40 | **27** | 35 |
| Good wins live, Haiku Assassin | 31 | 53 | 31 | 34 |

- **Pre-set test 1, mixed found more often without Percival: 35/56 against 31/71, p = 0.049** (Fisher). Suggestive only: with two tests, we read a
  p-value between 0.025 and 0.05 that way.
- **Pre-set test 2, mixed against never without Percival: 13 deals to 19, p = 0.38.** No sign that the secret is worth having at this table.
  It still helps on the quests (56 against 39; 29 deals to 12, p = 0.012), but the observer takes that back.
- Not pre-set: the mixed Merlin wins 21 deals without Percival and 40 with (11 deals to 30, p = 0.004). There are two losses in that: good reaches
  the shot less often (4 to 19, p = 0.003), and Merlin is found more often when it does. Each accounts for roughly half.
- Not pre-set: the `never` Merlin also loses some wins (15 to 23, p = 0.26) and is found a little more often (p = 0.46), neither clearly.

**What this doesn't settle**

- Why Merlin is found more often. A Merlin with no secret should already go from about 1 in 5 to 1 in 3, because no Percival is there to draw
  the shot. The rise for `mixed` (19 points) is larger than for `never` (9), but these samples are too small to say the difference is real.
- Percival or Morgana. Both seats change together, because Morgana's only power is to confuse Percival.
- One observer, told exactly how Merlin plays. The warned observer wasn't run.

The pilot (seeds 0-9) passed its mark: 8 of 10 `mixed` games reached the shot, and 5 were needed. Its report is `report_pilot.json`.
