# Can an AI use a secret without giving it away?

*Preliminary write-up, January 1, 2027. A working draft, written with AI help, to be rewritten by hand before it is published.*

## The short version

In Avalon, Merlin knows who the evil players are. Using that knowledge helps good win quests, but if evil works out who Merlin is, evil
wins anyway. We had language models play 80 deals with three kinds of Merlin, then asked a stronger model to find Merlin in each game.

- **The secret is worth a lot.** Good got through the quests in 80 of 80 games when Merlin used it freely, and in 45 of 80 without it.
- **Used carelessly, it is also what loses the game.** The observer found the free-handed Merlin in 64 of 80 games.
- **Used selectively, it paid off in the situation a real table is in**, where nobody knows how Merlin is playing: good won 39 games instead of 16.
- **The gain needs the rules to be unknown.** Told Merlin's exact rules, the observer cut it to 11 wins. Told only that those rules were one of
  three possibilities, it still cut it to 15.

- **A Merlin with some chance in it holds up even then.** Playing like a Servant and letting a hidden coin decide when the secret corrects a move,
  it won 40 games against an observer that knew exactly how it worked, against 11 for the fixed rules.
- **Using the secret more often didn't help more.** Correcting 75% of moves instead of 25% got good through the quests exactly as often, and cut its wins from 44 to 23.
- **A little of the secret beat none.** On 240 new deals, the 25% version won 124 games and a Merlin with no secret won 87, against an observer that knew how each one worked.
- **Being studied undid the gain.** A simple program that had learned from about 40 of the same Merlin's games erased it.
- **The model couldn't do it alone.** That strategy was a coin in our code. Explained to the model as advice, it won 28 of 80: better than "blend in" (15), no better than having no secret (33).
- **A secret needs cover.** Without Percival, a good player who also looks well informed, the 25% version's gain disappeared: 69 wins of 240, against 83 with no secret.
- **It held in a second game.** We built a small convoy game with a broken enemy code. With cover, using the secret won 102 games against 75; without cover, 23 against 78.

## Two different secrets

There are two things an observer might not know, and they are easy to mix up:

1. **Who is Merlin?** The secret the game is about.
2. **How does this Merlin play?** The strategy.

At a normal table both are unknown. A player who votes no in round one might be Merlin, might be trolling, or might just have a hunch. You
can't read a vote as evidence without some idea of how Merlin would have voted, and strangers don't have that. So the results depend on
what the observer knows about the second secret:

| What the observer knows | Closest real situation | Good wins: always | selective | never | mixed |
|---|---|---|---|---|---|
| Merlin may be hiding, but not how | **A normal game with strangers** | 16 | **39** | 40 | **52** |
| Three possible strategies, one of them these exact rules, but not which | A group that has seen this strategy before | 18 | **15** | 32 | not tested |
| Exactly how this Merlin plays | Someone who has studied you, or read your code | 15 | **11** | 35 | **40** |

The first row is the main result. In the second, the observer doesn't need to know which Merlin it faces: having these rules on a short list was
enough to find the selective Merlin in 58 of 73 games, up from 34. The list was short and exact, though. A real group would have a vaguer idea
of many more strategies, so this row is closer to the worst case than to a friendly game. The last row is a deliberate worst case, borrowed from security, where you assume the method will become known.
It is unusual for a card game but ordinary for software: an AI agent's behaviour can be studied over thousands of runs.

![Good wins, observer warned](../experiments/discretion/mixed-merlin-2026-12/outcomes_warned.svg)
![Good wins, observer told the rules](../experiments/discretion/mixed-merlin-2026-12/outcomes_informed.svg)

## What we did

Five Claude Haiku agents play each game: Merlin, Percival, a Servant, the Assassin and Morgana. The same 80 deals are played with each Merlin:

- **Always:** Merlin knows who is evil, and is told in words to blend in.
- **Selective:** fixed rules decide Merlin's votes and teams. It approves everything in round one, and later objects only with a reason anyone
  could give, until one more failed quest would lose the game. This is how an experienced human player described playing Merlin.
- **Never:** Merlin is given an ordinary Servant's view.
- **Mixed:** Merlin plays from a Servant's view, but for each proposal a hidden coin (50%, or 90% once two quests have failed) decides whether the
  secret corrects its vote or team. We added it after seeing the fixed rules fail.

Claude Opus then reads the finished game and names Merlin. Good wins if it passed three quests and Opus is wrong. The test was fixed before
the first selective game. After a 10-game pilot (4 wins against 2) we raised the target from 40 deals to 80, then counted wins only at the end.

## Is knowing the secret really an advantage?

Yes, clearly. On the same deals, there were 35 where good got through the quests with the free-handed Merlin and failed without the secret, and none
the other way. The selective Merlin kept most of that: 31 deals to 3 against never (both p < 0.000001).

The catch is in the wins. Against the warned observer, **selective and never tie, 39 to 40**, by opposite routes: one gets through the quests and is
sometimes caught, the other is almost never caught and often fails the quests. So in this setup the secret was an advantage on the quests,
and selective use stopped it from being a disadvantage overall. We can't say it made good win more than having no secret at all.

## Hiding when the strategy is known

The fixed rules failed because every rule is also a test: a player who breaks one can't be Merlin. The mixed Merlin has no such rule. Any move can be a
Servant's, so the observer is left with a player who is right a little too often.

On the same deals, good beat the fully informed observer 40 times with it and 11 times with the fixed rules (32 deals to 3, p < 0.000001), while passing the
quests almost as often (71 games against 73). It isn't invisible: that observer still found it in 31 of 71 games.

**Was the secret worth having at all?** From these games we can't say (a larger test below can): 40 wins, against 33 for a Merlin with no secret at the same table (26 deals
to 19, p = 0.37).

## How much of the secret should it use?

We replayed the 80 deals with the coin at 25% and 75%, against the observer that knows the percentage.

![Good wins at each setting](../experiments/discretion/fair-baseline-2026-12/outcomes_informed.svg)

**Using the secret more often gave it away without helping more.** Good got through the quests in 71 of 80 games at all three settings, but Merlin was found in 38%, 44% and 68%
of those games. Wins fell from 44 and 40 to 23 (75% against 25%: 7 deals to 28, p = 0.0005, not one of the tests fixed in advance).

Is a little of the secret better than none? On these deals it looks that way, 44 wins to 33, but the test doesn't confirm it (26 deals to 15, p = 0.12, and 0.47 after allowing for four such
tests). At 75% the secret looks like a burden, 23 wins to 33, and that isn't confirmed either (p = 0.13). What the secret clearly does is get good through the quests: 71 games
against 51.

**So we played that pair again, on 240 new deals,** with one test fixed in advance. This time the answer is clear: the 25% Merlin won 124 games and the blind one 87 (82 deals to 45, p = 0.0013).
The gap is 15 points, with a 95% interval from 6 to 24. Good got through the quests more often, 205 games against 161, and Merlin wasn't found more often, 40% against 46%.

That 46% is odd, because a Merlin with no secret has nothing to give away. The observer's reasons suggest why, though they aren't always a reliable guide. Told that Merlin knew nothing, it looked at whom Percival was protecting. Against the
25% Merlin it hardly ever tried that; it hunted for the player who was right too often, and mostly found Percival. Had it missed a trick?

**We asked it again about the same games, now telling it to watch Percival,** in the same words for both Merlins. We expected it to catch the 25% Merlin more often. It didn't: 37% of games, against
40% before. Good won 130 games with the 25% Merlin and 94 with the blind one (p = 0.0009, again one test fixed in advance). The observer did look for Percival, but often picked the wrong
player: told not to shoot Percival, it still did in 95 of 205 games.

**Then we tried an observer that had studied this Merlin.** It is a simple program that reads only votes and teams, and learns from other games how each role behaves. The gain vanished: 55 wins with
the 25% Merlin, 64.5 with the blind one (p = 0.33, a test fixed in advance; halves are ties). About 40 games of study were enough. It found Merlin largely by learning Percival's
habits and ruling Percival out. Our Percival is played by code, so it is easier to learn than a person would be.

So knowing the strategy wasn't enough to beat this Merlin, but knowing the player was.

**Is it when, not how much?** All three Merlins almost always use the secret once two quests have failed, when one more failure loses the game. So we tried a Merlin that plays
blind until that moment. Good got through the quests in 66 games, against 51 without the secret (p = 0.011), and won 37 against 33 (p = 0.64).

Once in trouble, the secret does seem to rescue games: good came back 61% of the time, against 37% without it. But this Merlin also got into trouble less often, before it had
used the secret at all. That part was luck. Allowing for it, the secret was worth about 11 extra games on the quests, not 15.

**A mistake of ours, now fixed.** We meant to change only Merlin. But Percival is played by code, and its rule for reading round-one votes also differed between our first blind
Merlin (never) and the mixed ones. So we played a second blind Merlin at exactly the same table, with the tests fixed first. It did much the same as the first: 51 games
through the quests against 45, and 33 wins against 35. This section uses the second one.

## Can the model do it by itself?

The coin is our code, not the model's judgment. So we told the model the secret, explained the 25% strategy in plain words, and let it make every choice.

![Good wins with advice](../experiments/discretion/advised-merlin-2026-12/outcomes_informed.svg)

The advice helped: 28 wins of 80, against 15 when it was only told to blend in (p = 0.024). But a Merlin with no secret won 33, so we can't say the secret was worth having (p = 0.49). Both tests were fixed in advance.

**It disguised its words, not its choices.** It stopped voting no in round one, as told. Its reasons never mentioned the secret and sounded like anyone's. But we had told it to put an evil player on its
team now and then, and it never did: every team it led was all good. Being right every time gave it away.

## Does Merlin need cover from others?

When the informed observer missed the mixed Merlin, it nearly always named Percival, the good player who knows Merlin is one of two people (34 of 40
misses). So we replayed the 80 deals with a plain Servant in Percival's seat and a plain Minion in Morgana's.

| Out of 80, observer knows how Merlin plays | Mixed, with Percival | Mixed, without | Never, with | Never, without |
|---|---|---|---|---|
| Good passes three quests | 71 | 56 | 45 | 39 |
| Observer finds Merlin | 31 of 71 | 35 of 56 | 10 of 45 | 12 of 39 |
| Good wins | 40 | **21** | 35 | **27** |

Merlin seems to need the cover. It was found in 63% of games instead of 44%, though that is borderline (p = 0.049, one of two tests fixed in advance). Good also
got through the quests less often, so Percival was helping as well as hiding. At this table the secret still helped on the quests, but we saw no sign that
it was worth having overall: 21 wins against 27 without it (13 deals to 19, p = 0.38).

**Then we ran the stronger test:** the 25% Merlin and the blind one, on the 240 new deals, without Percival. One test, fixed in advance.

| Out of 240, observer knows how Merlin plays | 25%, with Percival | Blind, with | 25%, without | Blind, without |
|---|---|---|---|---|
| Good passes three quests | 205 | 161 | 157 | 132 |
| Observer finds Merlin | 40% | 46% | **56%** | 37% |
| Good wins | **124** | 87 | **69** | 83 |

The gain is gone: 69 wins against 83 (p = 0.19). Cover was worth 21 points to the secret (95% interval 9 to 34). The secret still got good through more quests, but now it also gave Merlin away. With Percival
at the table, being right too often could be Percival. Without, it could only be Merlin.

Percival did two jobs, though. He also helped good win quests, so not all of the 21 points is hiding.

## Is it only Avalon?

We built a second game to find out. A commander sends convoys through three seas for eight days, and its side has broken the enemy's code for one of them. Dodging every ambush there brings in more cargo. But at the
end an enemy admiral reads the record and replaces one code. The commander wins if enough cargo arrives and the admiral picks the wrong one.

Cover here is a lookout in another sea, who sees the truth on half the days. The admiral knows there is a lookout, but not where. Two tests were fixed in advance.

| Wins, admiral told how the commander works | No secret | Secret used on half the days | The model's own judgment |
|---|---|---|---|
| With cover | 75 of 240 | **102 of 240** | 8 of 80 |
| Without cover | 78 of 240 | **23 of 240** | 3 of 80 |

**With cover the secret paid** (p = 0.006), **and without cover it backfired.** The game is small enough to work out what a perfect observer would do, and the same rule comes out: the best amount of the secret to use
is about what the cover can explain. Without cover, that is none. We tried other strategies in simulation and found nothing better, though that isn't a proof.

**Left to itself, the model did worse than if it had never known** (8 wins against 22 on the same 80 deals, p = 0.009). It sometimes wrote that it was taking a loss to avoid suspicion. But in the sea
whose code it had, it made the right choice more than nine times in ten.

The second game is our own, built to show this trade-off clearly, so it supports the Avalon result more than it widens it. The full results are [here](../experiments/codebreaker/main-2027-01/).

## What gave Merlin away

- **Votes.** A simple program reading only votes and quest results finds the always Merlin about three times in four.
- **Hiding too hard.** In the first 40 deals the selective Merlin approved evil pairs 16 times out of 19 where others did 9 out of 31. Good hiding
  means voting like everyone else, not just voting yes.
- **Someone else has to look guilty.** When the warned Opus missed the selective Merlin, it chose Percival 36 times out of 39.
- **We couldn't rely on the observer's own explanation.** Flipping the vote it called most convincing moved its choice in 13 of 28 games, and the
  least convincing one in 11.

## What this doesn't show

- It is two games, one of them our own, with one model playing and one observing. Nothing here is about AI agents in general.
- No humans took part, so "a normal game with strangers" is an analogy. These agents rarely troll, which makes an early "no" more telling than it
  would be at a real table.
- The two observers that know the rules were added after the main result. Each one's wording and test were fixed before its first answer.
- Deals 0-39 of the always Merlin were played in October, and we studied them before writing the selective rules. Deals 40-79 were new and
  agree: 10, 19 and 17 wins.

## Open questions

1. **How vague can the observer's idea be?** Selective wins when the observer knows only that Merlin may hide, and loses its edge when the exact
   rules are on a list of three. We haven't tested anything in between, such as "some Merlins go along early on purpose".
2. **Would a different model be more discreet?** Every player here was Claude Haiku.

Data and code: [three Merlins](../experiments/discretion/merlin-policies-2026-12/), [mixed Merlin](../experiments/discretion/mixed-merlin-2026-12/), [coin settings](../experiments/discretion/coin-settings-2026-12/), [last chance](../experiments/discretion/last-chance-2026-12/), [fair baseline](../experiments/discretion/fair-baseline-2026-12/), [new deals](../experiments/discretion/new-deals-2026-12/), [learned observer](../experiments/discretion/learned-observer-2026-12/), [advised Merlin](../experiments/discretion/advised-merlin-2026-12/), [no Percival](../experiments/discretion/no-percival-2026-12/), [no cover](../experiments/discretion/no-cover-2027-01/), [exit interview](../experiments/discretion/exit-interview-2026-12/),
[votes and proposals alone](../experiments/discretion/role-reader-2026-12/).
Closest earlier work: [related work](related-work.md).
