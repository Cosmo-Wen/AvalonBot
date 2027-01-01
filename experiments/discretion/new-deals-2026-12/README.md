# Is a little of the secret better than none? 240 new deals (December 2026)

The 25% Merlin had the most wins of four settings on the first 80 deals, without clearly beating a Merlin with no secret. Here the two meet again on 240 deals no run had used
(`base_seed: 1`). Setup, the one test and the predictions were fixed at `fd48733`, before the first game. 30,352 Haiku calls and 366 Opus, no model errors, no missing shots, results opened
once. The observer is Opus, told exactly how each Merlin plays.

> **Later result:** the gain disappears against a [coded observer that has studied this Merlin](../learned-observer-2026-12/).

| Out of 240 | blind | **25%** | Gap (95% interval) |
|---|---|---|---|
| **Good wins, informed observer (the test)** | 87 (36%) | **124 (52%)** | **+15 points (+6 to +24)** |
| Good passes 3 quests | 161 (67%) | 205 (85%) | +18 points (+11 to +26) |
| Informed observer finds Merlin | 74/161 (46%) | 81/205 (40%) | |
| Good wins live, Haiku Assassin | 124 (52%) | 155 (65%) | +13 points (+5 to +21) |

![Good wins, observer told how each Merlin plays](outcomes_informed.svg)

- **The test passes: 82 deals to 45, p = 0.0013.** At this table, using a little of the secret beats having none, even when the observer knows how Merlin plays.
- **The gap was bigger than predicted.** We expected it to shrink to 5 to 10 points; it was 15, against 14 on the first 80 deals. The 25% Merlin led in each third of the deals (46 to 33, 44 to 28, 34 to 26).
- **The gain comes from the quests** (p < 0.000001). Good reached two failed quests less often (102 games against 127) and recovered more often (66% against 38%). Merlin was not found more often.
- With the first 80 deals added, it is 168 wins to 120 of 320. That is flattered by how 25% was chosen, so the 240 new deals are the number to quote.

## A caution: the observer looked for the two Merlins in different ways (found afterwards)

A Merlin with no secret has nothing to give away, so a blind guess among three good players should find it a third of the time. Opus found it 46% of the time (p = 0.0006). Its reasons suggest
how. Told that Merlin knows nothing, it stopped looking for the best-informed player and asked whom **Percival** was watching or protecting: 157 of its 161 reasons mention Percival. For the 25%
Merlin, 3 of 205 do. There it looked for the player who was right too often, and that was often Percival: 108 of its 124 misses.

Its picks fit that: it named Percival in 39 of 161 shots at the blind Merlin and 108 of 205 at the 25% one. Still, its explanations [aren't always a reliable guide](../exit-interview-2026-12/), so this needs a test.

If it was right, the observer had used a clue on only one of the two Merlins, and the 25% one might be found more often by an observer told to use it. To bring its wins down to the blind
Merlin's 87, that observer would have to find it in 58% of games instead of 40%. So we tested it.

## The same games, with an observer told to watch Percival

Opus was asked again about the same 366 finished games. It was told how each Merlin plays, as before, plus the same hint for both: work out who Percival is, don't shoot that player, and use whom
Percival backs. Hint, test and predictions were fixed at `5103c52`, before the first shot. 366 Opus calls, none missing, results opened once.

| Out of 240 | blind | **25%** | Gap (95% interval) |
|---|---|---|---|
| **Good wins, observer with the hint (the test)** | 94 (39%) | **130 (54%)** | **+15 points (+7 to +23)** |
| Observer with the hint finds Merlin | 67/161 (42%) | 75/205 (37%) | |
| Without the hint, from above | 74/161 (46%) | 81/205 (40%) | |

- **The test passes: 74 deals to 38, p = 0.0009.** The gain doesn't come from the observer overlooking Percival.
- **The hint didn't help, which we got wrong.** We expected it to find the 25% Merlin in 45 to 55% of games. It found it in 37%: 17 games gained, 23 lost (p = 0.43). For the blind Merlin, 15 gained, 22 lost (p = 0.32).
- **It did try.** 193 of its 205 reasons for the 25% Merlin now mention Percival, up from 3. It just couldn't tell which player Percival was: told not to shoot Percival, it still shot Percival 95 times.
- **Each Merlin against whichever observer finds it more often:** the one without the hint for both, so 124 wins to 87 stands.

This is a harder check on the same games, not a new sample. It rules out one better observer, not every possible one.

## What it doesn't show

- It holds only at a table with Percival and Morgana. [Without them](../no-cover-2027-01/), on the same deals, the gain is gone: 69 wins against 83.
- It doesn't show that 25% is the best setting. 50% wasn't replayed, and the two couldn't be told apart before.
- "25%" also means 90% once two quests have failed, so this isn't a test of rare use alone.
