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

The same 40 deals with three Merlins, and the same warned observer (`claude-opus-5-6`) taking the shot in every game that gets there.

| `merlin_policy` | Merlin uses the secret | Status |
|---|---|---|
| `always` | in every decision; told in words to blend in, but nothing makes it | 40 games played (October 2026) |
| `selective` | only when it matters | [10-game pilot](../experiments/discretion/merlin-policies-2026-12/) passed |
| `never` | not at all: it is dealt a Servant's view | built, not yet played |

Every outcome is worth reporting:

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

The last three rows come from edited transcripts of finished games, not live play.

## Staying on track

**Before any new experiment, ask: does it change how much Merlin helps, or how much Merlin gives away?** If neither, it is parked.

- **Finish line:** when the three policies are compared, stop and write it up. No new Merlin idea before that.
- **Fix the test before the run**, state the call cost, and screen cheaply before playing full games.
- **Always use the same observer**, and always warn it. A secret that is safe from a naive observer isn't safe.
- **Report whatever comes out.** No outcome above is a failure.

**Parked:** belief graphs, more speech tricks, random "troll" votes, a reply round in the discussion, and the web table (kept as a
demo). **Later, only if the results earn it:** a second model, and one small setting outside Avalon.

## What we can and can't claim

| Claim | Is Avalon enough? |
|---|---|
| Here is a way to measure what an agent gives away by acting on a secret | Yes |
| In Avalon, LLM agents leak a secret through their choices even when their talk is controlled | Yes |
| Using a secret selectively beats using it always | Yes, for Avalon, once the comparison is run |
| AI agents in general leak secrets this way | No. That needs at least one other setting |

Closest published work: [GRAIL](https://arxiv.org/abs/2506.17788) studies working out who is evil in Avalon and leaves Merlin out;
[SNOOP](https://arxiv.org/abs/2611.27046) shows web agents leaking private context through their actions, without agents that are
trying to hide it.
