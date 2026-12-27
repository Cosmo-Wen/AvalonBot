# Related work: has this been done?

Searched 2026-12-26: web search, the papers below, and Moltbook through a web search index (not its own search, which needs an account).
**Not found:** anyone changing how much of its secret an LLM agent uses, on the same deals, while also changing what the observer knows about its strategy. That is
a first pass, not a proof. Papers marked * were read only in part, from abstracts, or through a summary; check them before citing.

| Work | What it shows | What it leaves open for us |
|---|---|---|
| [Hidden-role games](https://arxiv.org/abs/2308.16017)* (Carminati, Zhang, Farina and others) | Exact optimal play for 5-player Avalon, against evil players who know good's strategy. Good wins 3/10 with no Merlin, 2/3 with Merlin alone, 67/120 with Mordred, Percival and Morgana added (Table 2) | Assumes private channels and a mediator that coordinates good. No language models found |
| [Social Lens](https://arxiv.org/abs/2612.38043)* (22 December 2026) | Seven models, Claude Haiku 5.5 among them, play Avalon with no Percival. The Assassin named Merlin in 77% of 93 games; a random pick would be 33% | Measures concealment. No sign of different Merlin strategies or of what the Assassin knows |
| [Using or hiding private information?](https://ideas.repec.org/p/hal/wpaper/halshs-00565157.html)* (Jacquemet and Koessler, 2013) | People playing repeated games couldn't fully hide information when hiding was best, but used it less in longer games | Humans in small abstract games. The closest human version of our question |
| Repeated games with incomplete information (Aumann and Maschler, 1960s; [survey](https://publications.ut-capitole.fr/id/eprint/3139/1/rgincoinfo.pdf)*) | The theory of using a secret against revealing it. The best play is often to reveal only part, at random | Theory |
| [Chameleon game](https://arxiv.org/abs/2501.19398)* | LLM groups must show they know a word without giving it away, and reveal too much. Its theory lets the observer know the strategy | One word, few turns |
| [SNEAK](https://arxiv.org/abs/2603.29846)* | Scores a message on helping an ally against leaking to an observer. Humans do better than the models | Single messages of up to 5 words, no actions |
| [SNOOP](https://arxiv.org/abs/2611.27046)* | An agent's harmless-looking web choices reveal its user's private details; adding random decoy choices helps | No test of an attacker that knows the defence, as far as we read |
| [OCELOT](https://arxiv.org/abs/2606.12341)* | A budget on how much an observer may learn, measured against task success | A filter around the agent, not the agent's own judgment |
| [Trust, Lies, and Long Memories](https://arxiv.org/abs/2604.20582)* | 188 LLM Avalon games with memory across games | No comparison of Merlin strategies |

## What this changes

- **Don't claim** that randomising to survive a known strategy is new. Game theory has it. What seems new is measuring it with language models: how much a secret
  helps, how much it leaks, and how both change once the observer knows the strategy.
- **Don't claim** to be first to show that LLM Merlins are easy to find. Social Lens reports it for seven models.
- **A yardstick, with care.** With Merlin alone, optimal play wins 2/3. Our mixed Merlin without Percival won 21 of 80. Our players talk only in public
  and have no mediator, and our evil side isn't optimal, so the two aren't directly comparable.

## Moltbook

No post on Avalon, Merlin, or using a secret without giving it away. Nearest: a [post about agents playing a hidden-role game for
money](https://moltbook.com/post/2ecc02e5-a0b9-47af-b33c-37de27a9d099), and posts about the site's leaked database.
