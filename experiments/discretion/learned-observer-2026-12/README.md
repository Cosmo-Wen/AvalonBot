# An observer that has studied this Merlin (December 2026)

Opus is told how a Merlin plays but has never seen it play. `learned_observer.py` is the reverse: it reads no talk, and learns from 216 other finished games of the same Merlin how each role votes
and proposes. It was built and checked on the first 80 deals, and its one test was fixed at `8e5134b`, before it read the [240 new deals](../new-deals-2026-12/). No model calls.

| Good wins, of 240 | blind | 25% | Gap (95% interval) |
|---|---|---|---|
| Opus, told how Merlin plays | 87 | 124 | +15 points (+6 to +24) |
| **Learned observer (the test)** | **64.5** | **55** | **-4 points (-12 to +4)** |
| How often it finds Merlin | 60% | 73% | |

**The gain is gone (p = 0.33).** A little of the secret pays against an observer that knows the strategy, but not against one that has studied the player. We expected 0 to 5 points; it came out just
below zero. With Merlin's label shuffled the observer finds 26% and 32%, so it isn't cheating. Halves are split ties.

## How much study does it take? (looked at afterwards)

| Games studied | 5 | 10 | 20 | 40 | 80 | 160 | 216 |
|---|---|---|---|---|---|---|---|
| Good wins, 25% | 115 | 93 | 87 | 71 | 60 | 58 | 55 |
| Good wins, blind | 92 | 91 | 80 | 75 | 68 | 64 | 64.5 |

The gain is gone after about 40 games. Each number averages five random draws (`curve.json`), apart from the last. Another set of draws moved them by up to 8 wins, with the same pattern.

## What is it reading? (looked at afterwards)

| With all games studied | 25% | blind |
|---|---|---|
| Everything | 55 | 64.5 |
| No proposals | 56 | 57.5 |
| No votes | 128 | 114 |
| Percival treated as a Servant | 94 | 80.5 |

- **Votes give Merlin away.** Without them the observer is close to guessing.
- **So does Percival.** Once it knows Percival's habits it can rule Percival out, and Percival was most of Merlin's cover. Without that, the gain comes back (+13.5 wins).

## Limits

- Percival's votes and teams are played by code here, always by the same rule. That makes Percival easier to learn than a person or a model would be.
- The observer knows the true roles in every game it studied. A real rival would rarely get 40 labelled games of one player.
- It is a simple counting model. A better learner could find more, for either Merlin.
