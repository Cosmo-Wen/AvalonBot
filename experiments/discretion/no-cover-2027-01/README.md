# Without cover, a little of the secret doesn't pay: 240 deals without Percival (January 2027)

Most agents with a secret won't have a Percival beside them to draw suspicion. This replays the [240 new deals](../new-deals-2026-12/) with a Servant in Percival's seat and a Minion in Morgana's.
Setup, the one test and the predictions were fixed at `8e5134b`, before the first game. 33,133 Haiku calls and 289 Opus, no model errors, no missing shots, results opened once. The observer is
Opus, told exactly how each Merlin plays.

| Out of 240 | No Percival: blind | No Percival: **25%** | Gap (95% interval) | With Percival: blind | With Percival: 25% | Gap |
|---|---|---|---|---|---|---|
| **Good wins, informed observer** | 83 (35%) | **69 (29%)** | **-6 points (-14 to +2)** | 87 | 124 | +15 (+6 to +24) |
| Good passes 3 quests | 132 (55%) | 157 (65%) | +10 (+2 to +19) | 161 | 205 | +18 (+11 to +26) |
| Informed observer finds Merlin | 49/132 (37%) | 88/157 (56%) | | 74/161 (46%) | 81/205 (40%) | |
| Good wins live, Haiku Assassin | 82 | 95 | +5 (-3 to +14) | 124 | 155 | +13 (+5 to +21) |

![Good wins without Percival](outcomes_informed.svg)

- **The test: no gain.** 42 deals to the 25% Merlin, 56 to the blind one, p = 0.19. A gain of more than about 2 points would be surprising given these games. They don't show that the secret does harm.
- **Second, fixed in advance: cover is worth 21 points to the secret** (95% interval 9 to 34). That is the 25% Merlin's lead with Percival, +15, minus its lead without, -6, on the same deals.
- **The secret still helps and now it also leaks.** Good got through the quests more often (p = 0.021). But the observer found the 25% Merlin in 56% of games against 37% for the blind one
  (Fisher p = 0.001, not pre-set). With Percival there was no such rise.
- **With nothing to give away, finding Merlin is a guess.** 37% for the blind Merlin is close to one in three (p = 0.20).

**Against the predictions.** We expected no clear gain, which held. The blind Merlin landed in the expected range (75 to 85 wins). The 25% Merlin did a little worse than expected: 69 wins against
75 to 85, and a gap of -6 against -5 to +8.

**The coded observer that has studied these games** (no test planned): 84 wins for blind, 81 for 25% (-1 point, -10 to +7). It finds the 25% Merlin less often than Opus does, 48% against 56%, because it
reads only votes and teams. With Merlin's label handed to a random good player it is right 34% of the time, as it should be (12 shuffles). [Data](learned_observer.json).

## What it doesn't show

- **Percival does two jobs.** He explains why someone looks well informed, and he also helps good on the quests. The 25% Merlin lost on both: it reached the shot in 157 games instead of 205, and
  was found in 56% of them instead of 40%. Each loss alone would have left it with about 90 to 95 wins instead of 124.
- Both seats change together, because Morgana's only power is to confuse Percival.
- One strategy (25%, and 90% once two quests have failed), one player model, one observer that knows the strategy.

It fits [the 80-deal run](../no-percival-2026-12/) with the 50% coin: 21 wins, against 27 for a Merlin that never uses the secret. It also matches what a perfect observer allows in
[the codebreaker game](../../codebreaker/README.md): without cover, no strategy we tried beat leaving the secret alone.
