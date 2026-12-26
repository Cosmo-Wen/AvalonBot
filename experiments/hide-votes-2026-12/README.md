# Hiding Merlin's votes hides Merlin, on finished games (December 2026)

The [harder-Assassin test](../harder-assassin-2026-12/) showed that rewriting the talk doesn't protect Merlin. This edits the votes.

## In these games a "no" always means something

At a human table almost everyone approves the first team, and a "no" may be noise. Counted from the logs of all 280 games
(first vote of each game), these bots never do it for noise:

- Merlin rejected 136 of 172 first teams with evil on them and 0 of 108 clean ones.
- In the 200 games without Percival, Servants cast 14 "no" votes out of 400.
- The table notices: other players often single out Merlin's "no" and ask for an explanation.

## Opus, votes and proposals only

`experiments/hide_votes.py`: `claude-opus-5-6` sees teams, votes and quest results, with all talk removed (the original talk would
contradict an edited vote). `blend` makes Merlin approve every quest 1 team and vote with the majority after that, only where the
result stays the same. The first 19 of the 30 games where that changes a vote; 38 calls, test fixed before the run.

| Merlin's votes | Shoots Merlin | Percival | Servant |
|---|---|---|---|
| as cast | **15/19** | 4 | 0 |
| blended | **1/19** | 14 | 4 |

14 games to 0, exact McNemar p = 0.0001. With Merlin blended, the Assassin usually picks whoever else rejected evil teams, often
Percival: a decoy made of votes.

## The coded Assassin, all 38 games, no calls (exploratory)

| Merlin's votes | Expected hits |
|---|---|
| as cast | 25.0 |
| approves every quest 1 team | 19.7 |
| blended all game | 6.0 |

Letting other good players "troll" in quest 1 (10-50% of their yes votes become no) leaves the as-cast score at about 25. The Assassin
knows who is evil, so it can tell a random "no" from an informed one.

## Limits

- **Real votes are simultaneous.** The edit knows the count and spares Merlin's deciding votes; a live Merlin has to guess, and
  may let evil teams through.
- Opus was not told Merlin might be hiding votes. A warning undid the speech decoy, so this needs the same check.
- No talk, and only games where blending changes a vote. Earlier live attempts to blend Merlin's votes (branch
  `merlin-vote-cover`) left Merlin the top voter in nearly every game.
