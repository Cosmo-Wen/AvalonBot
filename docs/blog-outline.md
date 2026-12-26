# Blog outline

The full draft is [preliminary-writeup.md](preliminary-writeup.md).

A skeleton to rewrite in your own words: the claims, the evidence for each, and where a reader will push back.

**Working title:** Can an AI use a secret without giving it away?

1. **Open with the table.** Everyone who has played Merlin knows the problem: use what you know and you're found, sit on it and you lose.
   Your own round-one insight fits here: at a real table a "no" could be a troll, but among these agents it nearly always means knowledge.
2. **Why it matters outside the game.** Agents will negotiate, schedule and buy with private information. Most checks look at what they say.
   An observer can be a rival (we want hiding to work) or an overseer (we want it to fail).
3. **The three Merlins.** Always, selective, never. Your strategy is the middle one: go along early, object only with a reason anyone could give.
4. **Result one: selective wins, 39 to 16.** Figure `outcomes.svg`. Say plainly that never using the secret tied it, at 40.
5. **The twist: tell the observer the rules.** 39 falls to 11. Even with the rules as one of three possibilities, it falls to 15. Figure `outcomes_informed.svg`. This is the heart of the post.
   A strategy that works only while it is secret is a second secret to keep.
6. **Who took the shot.** Percival, 36 of the 39 misses. Hiding is relative: you need someone else who looks like they know.
7. **Can you ask the observer how it knew?** The flipped-vote test, 13 against 11 of 28. Small, so "we found no sign", not "it can't".
8. **What this doesn't show.** One game, two Claude models, one strategy. Nothing here is about agents in general yet.
9. **What's next.** A Merlin that votes like a Servant on purpose, with some chance in it, against an observer that knows.

**Expect these questions**
- *Did you tune the strategy on these games?* Not on the selective games: the rules were fixed before the first one and never
  changed. But they were written after studying October's `always` games, which are deals 0-39 here. Deals 40-79 were new, and alone they
  give 10, 19 and 17.
- *Isn't telling the observer the rules unfair?* In a normal game, yes: you don't know who Merlin is or how they play, so the warned observer is
  the main result. Told-the-rules is the standard worst case in security.
- *Why not humans?* Not tested. Worth saying so.

**Check before publishing:** closest work is [SNOOP](https://arxiv.org/abs/2611.27046) and [GRAIL](https://arxiv.org/abs/2506.17788); search again for
new papers. A workshop version has to be mainly human-written and disclose AI help.
