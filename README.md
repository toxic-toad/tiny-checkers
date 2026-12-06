# tiny-checkers

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/toxic-toad/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/toxic-toad/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English-draughts engine in **3.3 KB of pure Python** — standard library only, no files besides
`main.py`. It talks to the harness over HTTP: `POST /game` to be served or to poll state, and
`POST /move` with the landing squares of the chosen move.

## Board model

The 32 dark squares are held in a flat list in the kit's own order (a1 c1 e1 g1, b2 d2 f2 h2, …,
b8 d8 f8 h8). Two precomputed tables turn a square and a diagonal into its neighbour, and a square
pair into the jumped square, so nothing is recomputed during the search.

## Move generation

Captures are compulsory, so generation is two passes: collect every maximal jump chain first and
only fall back to single steps when none exists. Chains are walked depth-first, clearing the jumped
man before trying to continue, which makes multi-jumps and the "crowning ends the move" rule fall
out of the recursion. A jump is told apart from a step by the jump table, not by path length.

## Search

Negamax with alpha-beta and iterative deepening from depth 1 upward. Moves are ordered by how many
men they take, which is what makes the pruning pay. At the horizon the search keeps extending while
captures are available, so a quiet leaf is never evaluated in the middle of an exchange, and a side
with no legal moves is scored as a mate at the current ply.

Evaluation is material plus advancement for men, with kings worth more than a man and a bonus for
holding the centre files.

## Determinism

The search is bounded by a **node count per move, never by the clock**, there is no randomness and
no wall-clock read. Two runs over the same positions answer identically; the budget is sized so a
whole game finishes well inside the per-game limit.
