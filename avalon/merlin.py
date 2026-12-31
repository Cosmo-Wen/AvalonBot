r"""How much of the secret Merlin uses (`merlin_policy` in the arena config).

    always      the model decides everything knowing who is evil. It is told to blend in, but nothing makes it.
    selective   the rules below decide votes and teams; the model does the talking.
    never       Merlin is dealt a Servant's view of the game, so nothing it does can carry the secret.
    mixed       Merlin is dealt a Servant's view, and a private coin decides when the secret corrects its next move.
    advised     like always, plus the mixed Merlin's strategy as advice in words (`MERLIN_ADVICE` in llm_agent.py). Nothing enforces it.

The selective rules (docs/north-star.md):
- Quest 1: approve every team, as people do. A "no" there needs a reason, and nobody has one yet.
- Later: reject an evil team only with a reason anyone could give (`public_reason`); otherwise go along.
- Leading a pair: take a clean one. Half of all pairs with Merlin on them are clean, so it says little.
- Leading a three: only one three is all good and it names every good player, so float a team with one evil player,
  invite objections, and switch if a good player gives a reason. If nobody does, send it while good has lost no quest.
- One more failed quest loses the game: use the secret fully.

The mixed Merlin has one dial, the chance that a move is corrected: CORRECT unless `merlin_correct` sets it, or CORRECT_LAST once one more failed quest loses the game
(`merlin_correct_last` sets that one). With both at 0 it is a blind Merlin at the same table as the other mixed Merlins.
- One coin per proposal, hidden from the model. Tails: whatever a Servant would do. Heads: vote the truth, or lead a clean team.
- Votes in quest 1 are never corrected. An early "no" says too much.
- Heads also tells the model what to say, so that its words fit its vote.
- Nothing is certain, so no single move proves a player is not Merlin.
"""
import random
import re
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

POLICIES = ("always", "selective", "never", "mixed", "advised")
CORRECT = 0.5
CORRECT_LAST = 0.9


@dataclass(frozen=True)
class TeamPlan:
    clean: Tuple[int, ...]
    floated: Optional[Tuple[int, ...]] = None  # announced first, with one evil player on it
    swap_out: Optional[int] = None             # that evil player
    swap_in: Optional[int] = None              # the good player who replaces them
    may_send_floated: bool = False


class SelectiveMerlin:
    def __init__(self, owner: int, evil: Sequence[int], num_players: int = 5):
        self.owner = owner
        self.evil = frozenset(evil)
        self.good_others = [p for p in range(num_players) if p != owner and p not in self.evil]

    @staticmethod
    def _quests(log, success):
        return [e for e in log if e.kind == "quest_result" and bool(e.success) == success]

    def last_chance(self, log) -> bool:
        return len(self._quests(log, False)) >= 2

    def _failed_with(self, player, log) -> int:
        return sum(player in e.members for e in self._quests(log, False))

    def public_reason(self, team, log) -> Optional[str]:
        r"""A reason against this evil team that needs no secret, or None."""
        failed = [p for p in team if p in self.evil and self._failed_with(p, log)]
        if failed:
            return f"Player {failed[0]} was on a failed quest"
        if len(team) == 3 and self.owner not in team:
            return "I'm good and not on it, so a team of three must include an evil player"
        return None

    def vote(self, team, quest: int, log) -> Tuple[bool, str]:
        if not self.evil.intersection(team):
            return True, "clean team"
        if self.last_chance(log):
            return False, "one more failed quest loses the game"
        if quest == 1:
            return True, "everyone approves in quest 1"
        reason = self.public_reason(team, log)
        return (False, reason) if reason else (True, "no public reason against it")

    def plan(self, team_size: int, log) -> TeamPlan:
        def record(p):  # most passed quests, then fewest failed ones, then lowest seat
            return (-sum(p in e.members for e in self._quests(log, True)), self._failed_with(p, log), p)
        partner, other = sorted(self.good_others, key=record)
        if team_size == 2:
            return TeamPlan(clean=tuple(sorted((self.owner, partner))))
        clean = tuple(sorted((self.owner, partner, other)))
        unmarked = sorted((p for p in self.evil if not self._failed_with(p, log)), key=record)
        if self.last_chance(log) or not unmarked:
            return TeamPlan(clean=clean)
        return TeamPlan(clean=clean, floated=tuple(sorted((self.owner, partner, unmarked[0]))), swap_out=unmarked[0], swap_in=other,
                        may_send_floated=not self._quests(log, False))


def named(text, speaker):
    r"""The first team of two or more a line names: "Players 0, 2 and 3", "P0 and me", "{3, 4}". None if it names none."""
    one = r"(?:(?:Player |P)?\d\b|me\b|myself\b)"
    for m in re.finditer(r"(?:\{|\b(?:Players? |P(?=\d)|(?=me\b|myself\b)))" + one + r"(?:(?:, and |, | and |,)" + one + r")+", text):
        return sorted({int(t) if t.isdigit() else speaker for t in re.findall(r"\d|me\b|myself\b", m[0])})
    return None


class MixedMerlin(SelectiveMerlin):
    def __init__(self, owner: int, evil: Sequence[int], seed: Optional[int], num_players: int = 5, correct: float = CORRECT,
                 correct_last: float = CORRECT_LAST):
        super().__init__(owner, evil, num_players)
        self.seed = seed
        self.correct = correct
        self.correct_last = correct_last

    def corrects(self, quest: int, attempt: int, log) -> bool:
        r"""The coin for this proposal: the same answer for the talk, the team and the vote."""
        return random.Random(f"{self.seed}:{quest}:{attempt}").random() < (self.correct_last if self.last_chance(log) else self.correct)

    def truth(self, team) -> bool:
        return not self.evil.intersection(team)

    def clean_team(self, team_size: int, log) -> Tuple[int, ...]:
        return self.plan(team_size, log).clean
