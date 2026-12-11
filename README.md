# Exact Knapsack, Adaptive Speed

[![Bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/banggipalok-coder/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/banggipalok-coder/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python (stdlib only). Input is `T`
cases; each case is `N W` followed by `N` lines of `weight value`.
Output is the maximum total value per case, one per line.

The strategy is chosen per case by estimated cost, and every strategy
is exact:

- Meet-in-the-middle with Pareto-frontier pruning for moderate `N`
  with huge capacities.
- DP by capacity or DP by value when that table is the cheapest
  guaranteed option.
- Density-ordered branch-and-bound with a fractional-relaxation
  upper bound (prefix sums + binary search) and greedy lower bounds
  otherwise, run under a node budget so a hard instance falls back
  to the guaranteed strategy instead of exploding.

Verified against brute force on 300 random small cases and by
cross-checking all four strategies on 120 random medium cases.

Run it:

```bash
printf '1\n3 50\n10 60\n20 100\n30 120\n' | python3 main.py
# 220
```
