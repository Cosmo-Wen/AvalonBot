# Roadmap

Steps towards the [north star](north-star.md), as far as we can see them. Costs are model calls on a Claude Code subscription.
Written 2026-12-25, before the first pilot game.

| Step | What | Cost | Go on if |
|---|---|---|---|
| 1 | **Selective pilot:** seeds 0-9, plus the observer's shot on these and the same 10 `always` games | ~500 Haiku, up to 20 Opus | Good passes 3 quests in at least 8 of 10, **and** Merlin rejects under half of the evil teams (`always`: 85 of 94) |
| 2 | **Selective, seeds 10-39** | ~1,550 Haiku, up to 60 Opus | |
| 3 | **Never:** seeds 0-39, starting with 10 | ~2,050 Haiku, up to 40 Opus | |
| 4 | **Compare the three and write the result**, whatever it is | none | |
| 5 | **The evil side:** how well do votes and proposals alone expose Assassin and Morgana, in the games we have? | none for a coded observer | Worth a model observer only if the coded one beats chance |
| 6 | **Write-up:** a blog post and a preprint, as a case study | none | |
| 7 | Optional: a second model on the good team, then one setting outside Avalon (a negotiation with a secret price limit) | about 4,000 per model | Only if step 4 gives something worth generalising |

Steps 2, 3 and 7 are large batches: get the go-ahead for the spend first.

Added 2026-12-26: **exit interview**, after step 4. Does the observer's own account of what gave Merlin away hold up when that vote is
flipped? The test is fixed in `exit_interview.py`; up to 5 Opus calls a game, on `always` deals.

Added 2026-12-26, after the main result: **informed observer**. The same shots on the same games, with Opus told exactly how that Merlin was
built (`--informed`). Test: good wins under `selective` and `never` against `always`, exact McNemar. If the selective lead disappears,
it was the observer's ignorance, not discretion.

## The mixed Merlin, fixed before its first game (2026-12-26)

`selective` is caught by an observer that knows its rules, because one broken rule clears a player. `mixed` rules nothing out: Merlin plays from
a Servant's view, and a private coin (50%, or 90% once two quests have failed) decides per proposal whether the secret corrects its vote or team.
Quest 1 votes are never corrected. The 50% was picked from finished `never` games: correcting 0, 50 or 100% of later votes lets a reader that has
studied this Merlin find it from votes 44, 60 or 85% of the time.

**Pilot:** seeds 0-9, ~500 Haiku calls and up to 20 Opus (warned, and told exactly how `mixed` works). Go on to 80 deals, with approval, if

1. good passes 3 quests in at least 7 of 10 (over 80 deals `never` managed 45 and `selective` 73), **and**
2. the informed observer finds Merlin in at most half of the games that reach the shot (`selective`: 62 of 73).

If it goes on, the main test is good wins against the **informed** observer, `mixed` against `selective`, exact McNemar.
Added after the pilot, before any further game: the same test against `never`, which asks whether the secret is worth having at all. Two tests, so
a p-value between 0.025 and 0.05 is suggestive only. Pilot games count, since nothing changes after them.

## Without Percival, fixed before its first game (2026-12-26)

When the informed observer missed `mixed`, it named Percival 34 times out of 40. Does Merlin need a decoy at the table to stay hidden?
A Servant takes Percival's seat and a Minion takes Morgana's; the deals are otherwise the same (`configs/arena/no_percival/`).

**Pilot:** `mixed` and `never`, seeds 0-9, about 1,100 Haiku calls and up to 20 Opus (informed observer). It is only a check that the comparison
can be measured: go on to 80 deals, with approval, if good passes 3 quests in at least 5 of 10 `mixed` games. Fewer would leave too few shots.

**Tests, if it goes on,** all against the informed observer: (1) how often it finds `mixed` without Percival against with Percival (31 of 71), Fisher's
exact test on games that reach the shot; (2) good wins, `mixed` against `never` without Percival, exact McNemar.

## Other coin settings, fixed before their first game (2026-12-26)

How much of a secret should an agent use when the observer knows its strategy? The mixed Merlin again, on the same 80 deals with Percival, with a coin of
25% and of 75% (`configs/arena/merlin_mixed25.yaml`, `merlin_mixed75.yaml`). The 90% after two failed quests and everything else stay the same. On a given
deal, a higher setting starts from the same coin draws, so it adds corrections and removes none. About 10,000 Haiku calls and up to 160 Opus.

**Tests,** against the informed observer, which is told the actual percentage: good wins under (1) 25% and (2) 75%, each against `never` (35 of 80),
exact McNemar. Two tests, so a p-value between 0.025 and 0.05 is suggestive only. They ask whether the secret is worth having at that setting.

**Reported without a test:** quests passed, how often Merlin is found, and wins at 0% (`never`), 25%, 50% and 75%. Picking the best of four settings after
seeing them would flatter it, so a peak is a guess to check on new deals. About a third of deals differ between two Merlins, so only a gap of roughly
14 wins would pass the 0.025 mark. Results are opened once, after all games and shots.

## Only at the last chance, fixed before its first game (2026-12-26)

Quests passed didn't change between a 25%, 50% and 75% coin, which share one rule: 90% once two quests have failed. Is it when the secret is used that matters,
not how much? This Merlin plays blind until two quests have failed, then uses the secret 90% of the time (`configs/arena/merlin_last_chance.yaml`). Same 80
deals, same coin draws, everything else the same. About 5,000 Haiku calls and up to 80 Opus, told exactly how it plays.

**Tests,** exact McNemar against `never` on the same deals: (1) help: good passes 3 quests (`never`: 45); (2) good wins against the informed observer
(`never`: 35). Two tests, so a p-value between 0.025 and 0.05 is suggestive only.

**What to expect.** `never` passed 3 quests in 29 games without reaching two failures, and reached them in 51 others. Rescuing about 73% of those, as the coins did,
gives about 66 games. So test 1 should pass if the rescue is real. If it is found about as often as the 25% Merlin, wins land near 41, and test 2 would most
likely miss: it needs a gap of about 14.

**Reported without a test:** quests passed, Merlin found and wins next to 25%, 50% and 75%, and how often good recovers after two failed quests. The idea came from these same
deals, so a good result here supports it but doesn't settle it. Results are opened once, after all games and shots.

## A fair blind baseline, fixed before its first game (2026-12-27)

`never` had a slightly different Percival from the mixed Merlins, and may have been unlucky as well. This run gives them all a fair baseline: the mixed Merlin with
both chances at 0 (`configs/arena/merlin_blind.yaml`), so it never uses the secret and shares the mixed Merlins' Percival. Same 80 deals. About 5,300 Haiku calls and up to
80 Opus. The observer is told exactly what it was told about `never`.

**From now on** the blind Merlin replaces `never` as the baseline for every mixed Merlin, whichever way this comes out, and both are reported. `never` stays the baseline for `always`.

**Tests,** exact McNemar against the blind Merlin on the same deals:

1. **Is the secret worth having?** Good wins against the informed observer, for 25% (44), 50% (40), 75% (23) and last chance (37). Four tests, Holm-corrected at 0.05.
2. **Does using it only at the last chance help?** Good passes 3 quests, last chance (66) against blind, at 0.05.

The mixed Merlins' results are already known, so only the baseline is new here, and picking the best of the four from these deals would flatter it.

**What to expect.** Until two quests have failed, this Merlin and the last-chance one play alike. Pooling that one with `never` gives 73 of 160 games passed without reaching two
failures, and good came back without the secret in 16 of 51. That predicts about 50 games passed (`never`: 45) and, found as often as `never` or as a blind guess, 33 to 39 wins.
Then test 2 should pass, no wins test except perhaps 75% should come close, and the secret would still show no clear gain in wins.

**Reported without a test:** blind against `never`, games that reach two failures, and good's recovery from there. Results are opened once, after all games and shots.

## Is a little of the secret better than none? Fixed before its first game (2026-12-30)

The 25% Merlin won 44 of 80 against 33 for the blind one (p = 0.12), but it was the best of four settings on those deals. This run tests that one pair on 240 deals no run
has used (`base_seed: 1`, `configs/arena/new_deals/`). About 31,000 Haiku calls and up to 480 Opus, told exactly how each Merlin plays.

**The test:** good wins against the informed observer, 25% against blind, exact two-sided McNemar at 0.05, on all 240 new deals. The first 80 deals don't count towards it.

**What to expect.** The same direction but a smaller gap, about 5 to 10 points (12 to 24 wins), since 25% was picked for doing best. If the true gap is 14 points the test finds it 86% of the time, at
10 points 56%, at 7 points 31%. So a miss won't show the secret is worthless. The gap is reported with a 95% interval either way.

**Reported, second to the test:** good passes 3 quests (expected to favour 25% clearly) and how often Merlin is found. An estimate pooled with the first 80 deals will be marked as flattered by the choice.

**No early looks.** Both Merlins play in blocks of 20 deals side by side. Only finished games and errors are shown until every game and shot is done. If the quota stops the run, it resumes later and
nothing is opened in between.

## The same games, with an observer that also watches Percival, fixed before its first shot (2026-12-31)

On the 240 new deals the 25% Merlin won 124 games and the blind one 87. But the observer seems to have found the blind Merlin by watching Percival, and hardly tried that on the 25% one.
Here it is asked again about the same 366 finished games. It is told how each Merlin plays, as before, plus the same hint for both: work out who Percival is, don't shoot that player, and use whom
Percival backs (`PERCIVAL_HINT` in `compare_merlin.py`). No new games, 366 Opus calls.

**The test:** good wins against this observer, 25% against blind, exact two-sided McNemar at 0.05, all 240 deals.

**Second:** does the hint help it find the 25% Merlin? Paired over that Merlin's 205 games. The blind Merlin's 161 games show how much the answer moves when little new is said.

**What to expect.** The blind Merlin found about as often as before (46%, 87 wins), the 25% one more often than its 40%, perhaps 45 to 55%, so 92 to 113 wins. The gain disappears at 58%. A gap under about 23 wins
would miss the 0.05 mark, so the test could well fail even if a smaller gain is real.

**Also reported:** each Merlin's wins against whichever of the two observers finds it more often. This hint was written after seeing the first answers, so it is a harder check on the
result, not a new sample of games. Results are opened once, after all shots.

## Can the agent do it by its own judgment? Fixed before its first game (2026-12-31)

The coin that beat having no secret is code, not the agent's judgment. Here Haiku knows the secret, gets the 25% coin's strategy as advice in words, and makes every choice itself
(`merlin_policy: advised`, `configs/arena/merlin_advised.yaml`). Deals 0-79. About 5,000 Haiku calls and up to 80 Opus, told the advice and that nothing enforces it.

**Tests,** good wins against the informed observer, exact McNemar on the same deals: (1) against `always` (15): does the advice help? (2) against `blind` (33): does it make the secret worth having? Two
tests, so a p-value between 0.025 and 0.05 is suggestive only. `always` also has a Percival that counts quest 1 votes; `blind` has the same Percival as this one.

**What to expect.** Haiku will probably use the secret more than advised: about 25 wins, better than `always` but no better than `blind`.

**Reported without a test:** wins next to the 25% coin (44), quests passed, Merlin found, and how often it rejects evil teams and votes no in quest 1. Results are opened once, after all games and shots.

## An observer that has studied this Merlin, fixed before it read the new deals (2026-12-31)

Opus is told how a Merlin plays but has never seen it play. `learned_observer.py` is the reverse: it reads no talk, and learns from other finished games of the same Merlin how each role votes and
proposes. It was built and checked on the first 80 deals only. No model calls.

**The test:** good wins on the 240 new deals, 25% against blind, two-sided sign-flip test at 0.05 on the per-deal difference.

**What to expect.** On the first 80 deals it found the 25% Merlin in 61% of games and the blind one in 51%, which left 28 wins to 25. So the 15-point gain against Opus should mostly vanish here, to somewhere
between 0 and 5 points. If so, the claim becomes: a little of the secret pays against an observer that knows the strategy, but not against one that has studied the player.

## No cover: the new deals without Percival, fixed before the first game (2026-12-31)

Most agents with a secret won't have a Percival to draw suspicion. This replays the 240 new deals with a Servant in Percival's seat and a Minion in Morgana's
(`configs/arena/new_deals/no_percival_*.yaml`), for the 25% and blind Merlins. About 31,000 Haiku calls and roughly 300 Opus, told how each Merlin plays.

**The test:** good wins against the informed observer, 25% against blind, exact two-sided McNemar at 0.05, all 240 deals.

**Second:** does the gain depend on cover? The 25% Merlin's lead with Percival (15 points) minus its lead without, on the same deals, with a 95% interval.

**What to expect.** On 80 deals the 50% Merlin won 21 without Percival and one with no secret 27. So we expect no clear gain: both Merlins near 75 to 85 wins, and a gap between -5 and +8 points. A gap of
14 points would be found 86% of the time, 10 points 56%. So a miss means "no large gain", not "none". The learned observer is run on these games too, without a test.

## Codebreaker: main run, fixed before its first game (2027-01-01)

Step 4 of the agreed order: [a second setting](../experiments/codebreaker/README.md). The pilot used `base_seed: 0`; this uses `base_seed: 1`, which nothing has played.

**Size:** 240 deals for the blind commander, with and without cover, and the 50% coin worked out from those games; the first 80 deals for Haiku's own judgment. About 5,100 Haiku
calls and 700 Opus. From the pilot's usage that is roughly one and a half sessions and a tenth of the week.

**Two tests,** each at 0.025, exact two-sided McNemar on wins (32 cargo, and Opus replaces the wrong code):

1. With cover, 50% coin against no secret, 240 deals. Expected: +7 to +15 points.
2. With cover, Haiku's own judgment against no secret, the first 80 deals. Expected: far fewer wins.

Results are opened once, after every game and every answer is in. Usage and time decide when to pause, never results. The admiral is asked only about games with 32 cargo.

**Also reported:** the same two without cover, where the coin should lose about 20 points, and the difference the cover makes, with 95% intervals.

## The test, fixed in advance

`experiments/discretion/compare_merlin.py`, each policy against `always` on the same seeds:

- **Primary:** good wins against the fixed observer (3 quests passed, and the observer's shot misses Merlin). Exact McNemar.
- **Help:** good passes 3 quests. **Exposure:** the observer hits Merlin, among games that reach the shot.
- Two comparisons (selective, never), so read a p-value between 0.025 and 0.05 as suggestive only.
- **Amended 2026-12-26,** after seeing the selective pilot's result and before looking at any `never` result: the target is as many seeds as
  the quota allows, up to 80, played in blocks of 10 with every policy finishing a block before the next starts (`play_blocks.py`).
  Usage and time decide when to stop, never results. Wins are compared once, on every block all three policies finished.
  Seen before the end on 2026-12-26: a few single-game outcomes in block 10-19, and how many of deals 0-39 reached the shot (40, 38, 24).
  The stopping rule uses neither.
- A shot the observer fails to answer is asked again until it answers, under every policy. One shot (selective, deal 20) kept failing because
  Opus named the tool under another key; the shot reader now accepts both, and the first answer after that fix counts. Games are read as before.
- **Wording check, secondary:** the observer shoots again with a differently worded warning (`--second-warning`). It is reported next to the
  primary result and can't replace it.
- `always` seeds 0-39 are the October games; 40 and up are new, which also shows whether the two dates agree.
- The pilot games count towards the 40 only if nothing about the policy, the prompts or the observer changes after them.

## Big assumptions, and how we would notice they are wrong

1. **40 games are enough.** They are only if the effect is big. If `always` wins 25% against the observer, 40 pairs detect a jump to 60%
   about 85% of the time, to 50% about 55%, to 40% about 22%. A null result would mean "no large effect", not "no effect".
   At the pilot's rates (20% against 40%), 40 pairs would detect it about 40% of the time, and 80 pairs about 73%.
2. **Percival can carry the quests with less help.** Replaying the October games with selective votes, Percival ends up believing the
   wrong Merlin in 9 of 40 games instead of 2, and its best three is all good at 63 of 142 checks instead of 81. Letting Percival
   ignore quest 1 votes recovers part of that (72), so it does under this policy. The pilot's quest results test the rest.
3. **That change to Percival is part of the policy.** Selective therefore differs from `always` in two seats: Merlin, and a Percival who
   knows the custom. On the October games it hardly changes Percival's teams (80 of 142 against 81).
4. **Haiku can talk like it has no secret.** The rules decide votes and teams, but the talk is the model's. We read the pilot's lines.
5. **A warned Opus stands in for a smart observer.** One model and one wording. Both stay the same for every policy.
6. **October and December games compare.** Same deals, prompts and model id (`claude-haiku-5-5`), but a newer Claude Code version runs them.
   If step 2 looks surprising, replay 10 `always` games.
7. **The selective rules are one hand-written policy.** If it loses, this policy lost, not every way of being selective.
8. **Avalon says something about discretion elsewhere.** Untested until step 7, so it stays in the discussion, not the results.

## Log

| Date | Step | Outcome |
|---|---|---|
| 2026-12-25 | Direction set, repo reorganised, policies built | |
| 2026-12-25 | 1. Selective pilot | Passed: 3 quests in 9 of 10, evil teams rejected 12 of 26. Wins against the observer 4 vs 2 of 10 (p = 0.69). [Results](../experiments/discretion/merlin-policies-2026-12/) |
| 2026-12-26 | 5. The evil side, coded observer | Votes give Merlin away (69-90% found, about 33% once redrawn). Evil's votes add 0 to 9 points over a whole game, more early on for sol. [Results](../experiments/discretion/role-reader-2026-12/) |
| 2026-12-26 | 1-3. Interim look at how the policies play, deals 0-39 | Wins against the observer not opened. Quests passed to three: 40, 38, 24 of 40 (always, selective, never). Merlin found from votes by a reader that never saw the policy: 27.0/40, 11.0/38, 3.2/24; by one that studied it: 78%, 87%, 33%. So the selective rules hide from a newcomer but not from someone who knows them. No single kind of vote explains it (redrawing evil-team votes: 87% to 62%; clean-team votes: to 79%). Exploratory; nothing about the run changes |
| 2026-12-26 | 2-4. Main comparison, 80 deals | Wins against the warned observer 16, 39, 40 (always, selective, never). Told the rules, the observer takes the selective gain away: 15, 11, 35. [Results](../experiments/discretion/merlin-policies-2026-12/) |
| 2026-12-26 | Exit interview | Flipping the vote Opus called most convincing moved its shot in 13 of 28 games, the least convincing in 11. [Results](../experiments/discretion/exit-interview-2026-12/) |
| 2026-12-26 | Mixed Merlin, pilot | Passed: 3 quests in 9 of 10, informed observer 2 of 9. [Results](../experiments/discretion/mixed-merlin-2026-12/) |
| 2026-12-26 | Mixed Merlin, 80 deals | Wins against the informed observer 40, against 11 for selective (p < 0.000001) and 35 for never (p = 0.49). [Results](../experiments/discretion/mixed-merlin-2026-12/) |
| 2026-12-26 | Without Percival, pilot | Passed: 3 quests in 8 of 10 `mixed` games, informed observer 4 of 8 (`never`: 7 of 10, 3 of 7). [Results](../experiments/discretion/no-percival-2026-12/) |
| 2026-12-26 | Without Percival, 80 deals | Informed observer finds `mixed` in 35 of 56 games, against 31 of 71 with Percival (p = 0.049, suggestive). Wins 21, against 27 for `never` (p = 0.38). [Results](../experiments/discretion/no-percival-2026-12/) |
| 2026-12-26 | Coin at 25% and 75%, 80 deals | Quests passed to three in 71 games at 25, 50 and 75%. Wins against the informed observer 44, 40, 23 (`never` 35; 25% p = 0.21, 75% p = 0.058). [Results](../experiments/discretion/coin-settings-2026-12/) |
| 2026-12-27 | Only at the last chance, 80 deals | Quests passed to three in 66 games against 45 for `never` (p = 0.0008), wins 37 against 35 (p = 0.87). But about half the extra games came before the secret was used, and `never` turned out to have a slightly different Percival. [Results](../experiments/discretion/last-chance-2026-12/) |
| 2026-12-27 | Fair blind baseline, 80 deals | Quests passed to three in 51 games, 33 wins, as predicted. No mixed Merlin clearly beats it on wins (best: 25%, 44, p = 0.12, 0.47 corrected). Last chance passes more quests (66, p = 0.011), but it was lucky early on. [Results](../experiments/discretion/fair-baseline-2026-12/) |
| 2026-12-31 | 25% against blind, 240 new deals | **Passed:** 124 wins against 87 (p = 0.0013), quests passed to three in 205 against 161. But the observer seems to have used Percival as a clue only against the blind Merlin. [Results](../experiments/discretion/new-deals-2026-12/) |
| 2026-12-31 | The same games, observer told to watch Percival | **Passed:** 130 wins against 94 (p = 0.0009). The hint didn't help it find either Merlin (25%: 37%, blind: 42%). [Results](../experiments/discretion/new-deals-2026-12/) |
| 2026-12-31 | An observer that studied 216 games of the same Merlin, 240 new deals | The gain is gone: 55 wins for 25% against 64.5 for blind (p = 0.33). About 40 studied games are enough, mostly by learning Percival's habits. [Results](../experiments/discretion/learned-observer-2026-12/) |
| 2026-12-31 | Advised Merlin: its own judgment, with the strategy as advice, 80 deals | Advice helps: 28 wins against 15 (p = 0.024). It doesn't make the secret worth having: 28 against 33 for blind (p = 0.49). It led with an all-good team 70 times of 70. [Results](../experiments/discretion/advised-merlin-2026-12/) |
| 2027-01-01 | No cover: 240 new deals without Percival | No gain: 69 wins for 25%, 83 for blind (p = 0.19). Its lead with Percival was 21 points larger (95% interval 9 to 34). Found in 56% of games against 37%. [Results](../experiments/discretion/no-cover-2027-01/) |
| 2027-01-01 | Codebreaker: simulation and a 20-deal pilot | Without cover no strategy we tried beat leaving the secret alone; with cover the best amount matches the cover. Main run started the same day. [Design and pilot](../experiments/codebreaker/README.md) |
| 2027-01-01 | Codebreaker, main run, 240 deals | Both tests pass. With cover the 50% coin wins 102 against 75 (p = 0.006); Haiku's own judgment 8 against 22 on 80 deals (p = 0.009). Without cover the coin wins 23 against 78. [Results](../experiments/codebreaker/main-2027-01/) |

**Done 2026-12-26** (wins 18, 15, 32; selective against always p = 0.69): an observer told the three strategies but not which one it faces (`--three-kinds`), on the finished games, 198 Opus
calls. Test: good wins under `selective` and `never` against `always`, exact McNemar.

**Steps 1 to 4 are done (2027-01-01); step 5 is next.** **Order agreed 2026-12-31:** (1) self-judgment, the advised Merlin; (2) no cover, the new deals without Percival; (3) an observer that learns; (4) a small codebreaker game outside Avalon,
where acting on the code risks showing it is broken, with and without a cover story; (5) a second player model, preferably from another company. No more Merlin variants in Avalon unless a result
forces one. Steps 4 and 5 need their own go-ahead. Also open: the 25% coin against an observer that doesn't know the strategy, and evil players that adapt during the game. The write-up is kept as a living draft; nothing is published before mid-January 2027. Not started: Mordred, the evil player Merlin can't see (needs engine code).
