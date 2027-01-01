# Can the agent do it by its own judgment? (December 2026)

The 25% coin that beat having no secret is code. Here Haiku knows the secret, gets that coin's strategy as advice in words (`MERLIN_ADVICE` in `avalon/llm_agent.py`), and makes every choice itself. Deals
0-79. Setup, tests and prediction were fixed at `c61016f`, before the first game. 4,281 Haiku calls and 79 Opus, no model errors, no missing shots. The observer is Opus, told how each Merlin
plays; here, told the advice and that nothing enforces it.

| Out of 80 | always (told to blend in) | **advised** | blind (no secret) | 25% coin |
|---|---|---|---|---|
| Good passes 3 quests | 80 | **79** | 51 | 71 |
| Informed observer finds Merlin | 65/80 (81%) | **51/79 (65%)** | 18/51 (35%) | 27/71 (38%) |
| Good wins, informed observer | 15 | **28** | 33 | 44 |
| Good wins live, Haiku Assassin | 37 | 48 | 38 | 51 |

![Good wins, observer told how each Merlin plays](outcomes_informed.svg)

- **Test 1, does the advice help? Yes:** 28 wins against 15 (21 deals to 8, p = 0.024, under the 0.025 mark).
- **Test 2, does it make the secret worth having? Not shown:** 28 wins against 33 (14 deals to 19, p = 0.49).
- We predicted about 25 wins: better than `always`, no better than `blind`.
- Not pre-set: the coin does better with the same strategy, 44 wins against 28 (31 deals to 15, p = 0.026).

## It disguised its words, not its choices (looked at afterwards)

| What Merlin did | always | advised | 25% coin | blind |
|---|---|---|---|---|
| Voted no on an evil team in quest 1 (advice: never) | 30 of 51 | **3 of 54** | 4 of 52 | 3 of 52 |
| Voted no on an evil team later, before two failures | 124 of 125 | **102 of 137** | 99 of 163 | 91 of 158 |
| Led with an all-good team before two failures (advice: not always) | 66 of 66 | **70 of 70** | 28 of 65 | 22 of 65 |

It followed the clear rule about quest 1, and held back on some later votes. But it never once led with an evil player on the team, although the advice says to do so sometimes. Its words give
nothing away: none of its 193 reasons for a team or a "no" vote mentions the secret, and the ones we read sound like ordinary public reasoning. What gives it away is being right every time.

## Limits

- One wording of the advice, one model, 80 deals. Better advice or a stronger model might do better.
- `always` has a Percival that counts quest 1 votes. The other three share one that ignores them.
- The [learned observer](../learned-observer-2026-12/) cuts this Merlin to 8 wins of 80 (`always` 16, 25% coin 28, `blind` 25).
