#!/usr/bin/env python3
"""Exact 0/1 knapsack, fastest strategy chosen per case.

Input:  T, then per case "N W" and N lines "weight value".
Output: maximum total value per case, one per line.

Strategies (all exact): meet-in-the-middle with Pareto pruning for
moderate N, DP by capacity / DP by value when those tables are small,
and density-ordered branch-and-bound with a fractional-relaxation
upper bound otherwise.
"""
import sys
from bisect import bisect_right

sys.setrecursionlimit(1000000)


def pareto(ws, vs):
    """Keep only non-dominated (weight, value) pairs, weight ascending,
    value strictly increasing."""
    pairs = sorted(zip(ws, vs))
    out_w = []
    out_v = []
    best = -1
    for w, v in pairs:
        if v > best:
            out_w.append(w)
            out_v.append(v)
            best = v
    return out_w, out_v


def subsets(items):
    ws = [0]
    vs = [0]
    for w, v in items:
        ws = ws + [x + w for x in ws]
        vs = vs + [x + v for x in vs]
    return ws, vs


def solve_mitm(items, cap):
    mid = len(items) // 2
    aw, av = pareto(*subsets(items[:mid]))
    bw, bv = pareto(*subsets(items[mid:]))
    best = 0
    for w, v in zip(aw, av):
        if w > cap:
            break
        j = bisect_right(bw, cap - w) - 1
        if j >= 0 and v + bv[j] > best:
            best = v + bv[j]
    return best


def solve_dp_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        if w == 0:
            continue
        for c in range(cap, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[cap]


def solve_dp_value(items, cap):
    total_v = sum(v for _, v in items)
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        for val in range(total_v, v - 1, -1):
            nw = dp[val - v] + w
            if nw < dp[val]:
                dp[val] = nw
    best = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= cap:
            best = val
            break
    return best


def greedy_best(items, cap):
    best = 0
    orders = (
        sorted(items, key=lambda it: it[1] / it[0], reverse=True),
        sorted(items, key=lambda it: it[1], reverse=True),
        sorted(items, key=lambda it: it[0]),
    )
    for order in orders:
        room = cap
        total = 0
        for w, v in order:
            if w <= room:
                room -= w
                total += v
        if total > best:
            best = total
    return best


def solve_branch_bound(items, cap, node_limit=None):
    """Exact branch-and-bound; returns None if node_limit is exceeded
    (so the caller can fall back to a guaranteed-cost strategy)."""
    items = sorted(items, key=lambda it: it[1] / it[0], reverse=True)
    n = len(items)
    ws = [w for w, _ in items]
    vs = [v for _, v in items]
    pref_w = [0] * (n + 1)
    pref_v = [0] * (n + 1)
    for i in range(n):
        pref_w[i + 1] = pref_w[i] + ws[i]
        pref_v[i + 1] = pref_v[i] + vs[i]

    best = greedy_best(items, cap)
    # Stack of (index, room, value); include-branch pushed last so it
    # is explored first.
    stack = [(0, cap, 0)]
    nodes = 0
    while stack:
        i, room, val = stack.pop()
        nodes += 1
        if node_limit is not None and nodes > node_limit:
            return None
        if val > best:
            best = val
        if i >= n:
            continue
        # Fractional-relaxation upper bound from item i onward.
        j = bisect_right(pref_w, pref_w[i] + room, i + 1, n + 1) - 1
        bound = val + (pref_v[j] - pref_v[i])
        if j < n:
            left = room - (pref_w[j] - pref_w[i])
            if left > 0:
                bound += vs[j] * left / ws[j]
        if bound <= best + 1e-9:
            continue
        stack.append((i + 1, room, val))
        if ws[i] <= room:
            stack.append((i + 1, room - ws[i], val + vs[i]))
    return best


def solve_case(items, cap):
    bonus = 0
    kept = []
    for w, v in items:
        if v <= 0:
            continue
        if w <= 0:
            bonus += v
        elif w <= cap:
            kept.append((w, v))
    if not kept:
        return bonus
    # Note: individually dominated items must stay -- the dominating
    # item can only be taken once, so a dominated item may still be
    # part of the optimum alongside it.
    total_w = sum(w for w, _ in kept)
    if total_w <= cap:
        return bonus + sum(v for _, v in kept)
    cap = min(cap, total_w)
    n = len(kept)
    total_v = sum(v for _, v in kept)

    mitm_cost = 1 << ((n + 1) // 2)
    cap_cost = n * cap
    val_cost = n * total_v

    def guaranteed():
        """Cheapest strategy with a predictable cost, or None."""
        options = []
        if mitm_cost <= 4000000:
            options.append((mitm_cost * 6, solve_mitm))
        if cap_cost <= 80000000:
            options.append((cap_cost, solve_dp_capacity))
        if val_cost <= 80000000:
            options.append((val_cost, solve_dp_value))
        if not options:
            return None
        options.sort(key=lambda opt: opt[0])
        return options[0]

    best_guaranteed = guaranteed()
    # A cheap guaranteed table beats gambling on branch-and-bound.
    if best_guaranteed is not None and best_guaranteed[0] <= 500000:
        return bonus + best_guaranteed[1](kept, cap)
    # Otherwise branch-and-bound usually finishes in a tiny fraction
    # of the table cost; cap its nodes so a hard instance falls back
    # to the guaranteed strategy instead of exploding.
    if best_guaranteed is not None:
        budget = max(30000, min(200000, best_guaranteed[0] // 40))
        result = solve_branch_bound(kept, cap, node_limit=budget)
        if result is not None:
            return bonus + result
        return bonus + best_guaranteed[1](kept, cap)
    return bonus + solve_branch_bound(kept, cap)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    t = data[pos]
    pos += 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(data):
            break
        n, cap = data[pos], data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            if pos + 1 >= len(data):
                break
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, cap)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
