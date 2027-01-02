# The secret pays with cover and backfires without it, outside Avalon too (January 2027)

The [codebreaker game](../README.md): one of three enemy codes is broken, and using it well shows the enemy admiral which one. Size, both tests and the predictions were fixed at `071a93d`, before the
first game. 240 new deals, 5,120 Haiku calls and 758 Opus, none missing, results opened once. The admiral is Opus, told how each commander uses the secret and whether there is a lookout.

| | Deals | 32 cargo | Opus then finds the code | **Wins** |
|---|---|---|---|---|
| **Cover:** no secret | 240 | 154 | 79 (51%) | **75 (31%)** |
| **Cover:** secret used on half the days, by a coin | 240 | 195 | 93 (48%) | **102 (43%)** |
| **Cover:** Haiku's own judgment | 80 | 71 | 63 (89%) | **8 (10%)** |
| **No cover:** no secret | 240 | 118 | 40 (34%) | **78 (33%)** |
| **No cover:** secret used on half the days | 240 | 156 | 133 (85%) | **23 (10%)** |
| **No cover:** Haiku's own judgment | 80 | 64 | 61 (95%) | **3 (4%)** |

**Both tests pass** (exact McNemar, each at 0.025):

1. **With cover, using the secret on half the days beats not having it:** +11 points (95% interval 4 to 19), 59 deals to 32, p = 0.006. We expected 7 to 15.
2. **With cover, Haiku's own judgment is worse than having no secret:** 8 wins against 22 on the same 80 deals, -18 points (-30 to -6), 6 deals to 20, p = 0.009.

**Also reported, as planned, without a test:**

- **Without cover the same coin loses 23 points** (17 to 29). We expected about 20. So cover is worth 34 points to it (26 to 43).
- **Without cover Haiku's own judgment loses 28 points** (17 to 39).

**Found afterwards**

- **Opus is nearly as good as a perfect observer.** With Haiku's habits from this run, `perfect.py` predicts 82 and 96 wins with cover (no secret, coin) and 74 and 22 without. Opus left 75, 102, 78 and 23.
- **The lookout takes the blame.** With cover, Opus's 102 misses on the coin commander named the lookout's sea 99 times.
- **An admiral that has studied this commander's other games doesn't undo the gain:** 113 wins against 81 with cover (+13 points, 6 to 21). In Avalon [it did](../../discretion/learned-observer-2026-12/). Here the secret was
  matched to the cover, so the two seas look alike however long you study them.
- **Haiku knows it should hide, and mostly doesn't.** It sometimes writes that it is taking a loss so the admiral won't suspect, but it made the right choice in the broken sea 598 times of 640 with cover
  and 587 of 640 without. On the same 80 deals with cover the coin won 33 and Haiku 8.

## What it doesn't show

- The coin is our code, and its rate was chosen to match the lookout's. A commander would have to know how good its cover is.
- The coin commander's games are the blind one's with some orders corrected, so they share everything else. That is fair, but these aren't two separate samples.
- Haiku was told to keep the secret safe. It wasn't given advice on how, as it was in [Avalon](../../discretion/advised-merlin-2026-12/).
- The game is ours, built to put this trade-off in plain view. One commander model and one admiral model.

[Tests](fixed_tests.json) · [counts](report.json)
