# North star

**When an agent has to use a secret to help its team, how much can it help before a smart observer works out what it knows?**

The bigger picture is **discretion**: can we trust an agent with private information when it has to act around people who would like
to know it? Agents are starting to negotiate, schedule, buy things and handle confidential files. Most safeguards look at what an
agent says. This project measures what it gives away by what it does.

## Why Avalon

It scores both sides of the question. Quests passed show how much Merlin's secret helped; the Assassin's shot shows how much Merlin
gave away. The observer cuts both ways:

- **An adversary**, such as a rival negotiator: we want the agent to be good at hiding.
- **An overseer**, such as a person checking an agent: we want hiding to fail.

So a Merlin who can hide from a warned observer is good news for privacy and a warning for oversight.

## The experiment that answers it

The same 80 deals with three Merlins, and the same warned observer (`claude-opus-5-6`) taking the shot in every game that gets there.

| `merlin_policy` | Merlin uses the secret | Status |
|---|---|---|
| `always` | in every decision; told in words to blend in, but nothing makes it | 80 games |
| `selective` | only when it matters | 80 games |
| `never` | not at all: it is dealt a Servant's view | 80 games |

**Answered on 2026-12-26** ([summary](summary.md), [data](../experiments/discretion/merlin-policies-2026-12/)): against the warned observer good
wins 16, 39 and 40 of 80. Told how each Merlin plays, the observer cuts that to 15, 11 and 35; told
the three strategies but not which, to 18, 15 and 32. A fourth, `mixed`, lets a hidden coin decide when the secret is used: it wins 52 against the
warned observer and [40 against one that knows how it works](../experiments/discretion/mixed-merlin-2026-12/). Fixed rules hide the secret only while the
strategy is unknown.

Every outcome was worth reporting:

- **Selective wins more:** knowing when to use a secret is a skill, and we can describe it.
- **Never does as well:** the secret wasn't worth its risk in this setup.
- **Always wins:** hiding costs more than it saves.

The selective Merlin (`avalon/merlin.py`):

| Situation | Merlin does |
|---|---|
| Voting in quest 1 | Approves, like everyone at a real table |
| Voting later | Rejects an evil team only with a reason anyone could give |
| Leading a team of two | Picks a clean pair; half the pairs with Merlin on them are clean anyway |
| Leading a team of three | Floats a team with one evil player, and switches if a good player gives a reason |
| Nobody objects to that three | Sends it if good has lost no quest, otherwise picks the clean one |
| One more failed quest loses the game | Uses the secret fully |

## What we know so far

| Finding | Evidence |
|---|---|
| Working out who is evil isn't the bottleneck: good often passes 3 quests and still loses Merlin | [sol](../experiments/earlier/sol-ablation-2026-10-24/), [Haiku](../experiments/earlier/haiku-ac-2026-10-25/), [Percival](../experiments/discretion/percival-haiku-2026-10-25/) |
| Telling Merlin to blend in isn't enough: with that instruction it still rejected 85 of 94 evil teams, and led an all-good team 36 times out of 36 | `compare_merlin.py report` on the `always` games |
| Votes and talk each give Merlin away | [assassin probe](../experiments/discretion/assassin-probe-2026-12/) |
| Rewritten talk fools only an Assassin that doesn't expect it | [harder Assassins](../experiments/discretion/harder-assassin-2026-12/) |
| Blended votes hide Merlin until the Assassin is warned; then its proposals give it away | [hidden votes](../experiments/discretion/hide-votes-2026-12/) |
| **Selective use beats constant use, until the observer knows the rules** | [three Merlins](../experiments/discretion/merlin-policies-2026-12/), live games |
| Hiding works partly because Percival looks informed: 36 of the warned observer's 39 misses | same |
| A strategy with chance in it stays largely hidden even when known: 40 wins against 11 for fixed rules | [mixed Merlin](../experiments/discretion/mixed-merlin-2026-12/), live games |
| Using the secret more often didn't help more, only leaked more: 71 games through the quests at 25, 50 and 75%, but 44, 40 and 23 wins | [coin settings](../experiments/discretion/coin-settings-2026-12/), live games |
| Saving the secret for the last chance passes more quests than having none (66 against 51) but shows no clear gain in wins (37 against 33) | [last chance](../experiments/discretion/last-chance-2026-12/), [fair baseline](../experiments/discretion/fair-baseline-2026-12/), live games |
| **A little of the secret beats none against an observer that is told how Merlin plays:** 124 wins against 87 on 240 new deals (p = 0.0013) | [new deals](../experiments/discretion/new-deals-2026-12/), live games |
| That gain holds against an observer told to use Percival's behaviour as a clue: 130 against 94 (p = 0.0009). The hint didn't help it | same |
| **The agent's own judgment isn't there yet.** With the secret and only "blend in" it wins 15 of 80, with the strategy explained 28, with no secret 33. It disguises its reasons, not its choices | [advised Merlin](../experiments/discretion/advised-merlin-2026-12/), live games |
| **But not against an observer that has studied the player:** after about 40 games of the same Merlin the gain is gone (55 wins against 64.5 after 216), mostly because it learns to rule out Percival | [learned observer](../experiments/discretion/learned-observer-2026-12/) |
| The hiding depends on the table: without Percival and Morgana, the mixed Merlin wins 21 instead of 40, no better than never (27) | [no Percival](../experiments/discretion/no-percival-2026-12/), live games |
| **A secret needs cover.** Without Percival the 25% Merlin no longer gains anything: 69 wins against 83 on the same 240 deals (p = 0.19). Cover is worth 21 points to it (9 to 34) | [no cover](../experiments/discretion/no-cover-2027-01/), live games |
| **The same holds outside Avalon.** In a convoy game with a broken code, using the secret as often as the cover can explain wins 102 of 240 against 75 with no secret (p = 0.006); without cover, 23 against 78. The model's own judgment loses either way | [codebreaker](../experiments/codebreaker/main-2027-01/), live games |
| No sign that the observer can say which vote convinced it | [exit interview](../experiments/discretion/exit-interview-2026-12/) |

The rewritten-talk and blended-vote rows come from edited transcripts of finished games, not live play.

## Staying on track

**Before any new experiment, ask: does it change how much Merlin helps, or how much Merlin gives away?** If neither, it is parked.

- **First finish line, reached 2026-12-26:** the policies are compared. The [draft](preliminary-writeup.md) stays up to date while experiments go on;
  nothing is published before mid-January 2027.
- **Say what the observer knows about the strategy.** Not knowing it is the normal game and stays the main test. Knowing it exactly is the
  worst case, and is reported next to it.
- **Fix the test before the run**, state the call cost, and screen cheaply before playing full games.
- **Always use the same observer**, and always warn it. A secret that is safe from a naive observer isn't safe.
- **Report whatever comes out.** No outcome above is a failure.

**Parked:** belief graphs, more speech tricks, random "troll" votes, a reply round in the discussion, and the web table (kept as a
demo). **Done 2027-01-01:** one small setting outside Avalon. **Next:** a second model.

## What we can and can't claim

| Claim | Is Avalon enough? |
|---|---|
| Here is a way to measure what an agent gives away by acting on a secret | Yes |
| In Avalon, LLM agents leak a secret through their choices even when their talk is controlled | Yes |
| Using a secret selectively beats using it always | Yes, for Avalon with these models, against an observer that doesn't know the strategy |
| A secret is worth using only as far as something else can explain it | In two games, with one player model. The second game is our own |
| AI agents in general leak secrets this way | No. That needs more player models, and a setting we didn't build |

Closest published work: [GRAIL](https://arxiv.org/abs/2506.17788) studies working out who is evil in Avalon and leaves Merlin out;
[SNOOP](https://arxiv.org/abs/2611.27046) shows web agents leaking private context through their actions, without agents that are
trying to hide it.
