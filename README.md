# shortest-path-solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/dagedao/shortest-path-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/dagedao/shortest-path-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fast single-source shortest-path solver for the make.fun bounty
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).

`main.py` (Python 3.13, standard library only) reads one case from
`/input/<id>.in` and writes the answers to `/output/<id>.out`: for each
query `(s, t)`, the least total weight of a directed path from `s` to `t`,
or `-1` if unreachable. Weights are non-negative integers up to 10^12 and
path totals reach ~10^16, so all arithmetic is exact Python integers —
no floats anywhere.

## Algorithm

Dijkstra once per distinct query source, stopping as soon as every target
asked from that source is settled; repeated `(s, t)` pairs are answered
from a single run. Two engines, chosen by the edge weights:

- **Weights all in {0, 1, 2}: Dial's algorithm** with a 3-slot circular
  bucket deque (a 0-1-2 BFS). Any distance relaxed while the pointer is
  at `cur` lies in `[cur, cur+2]`, so three buckets suffice and nodes
  leave in nondecreasing distance order, exactly like Dijkstra — but
  far cheaper per edge than a heap (measured ~2–10x faster than heapq
  on a synthetic 12,345-node / 35,249-edge ties graph).
- **Otherwise: binary-heap Dijkstra** (`heapq`) with a fresh distance
  list per source, lazy deletion, and a single-target fast path
  (direct comparison instead of a set probe) for the many-sources case.

Also: an `M == 0` fast path (only `s == t` is reachable, distance 0),
fast parsing via `map(int, data.split())`, and exact-integer output.

## Local verification

All 4 public dev examples pass byte-identically against the kit's
reference outputs, and both engines were checked against a naive
per-query Dijkstra on 600 randomized graphs (weights 0, 1, 2, 10 and
10^12, self-loops, parallel edges, zero-weight cycles included) with
0 failures.

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=hbm07qwe&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
