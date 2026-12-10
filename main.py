"""Shortest Path Blitz — fast single-source shortest-path solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.

Contract (from the kit's RULES.txt):
  * Input: N M Q, then M lines "u v w" (directed edge u -> v, weight w),
    then Q lines "s t" (query). Nodes 0..N-1, 0 <= w <= 10**12.
  * Output: Q lines, the least total weight from s to t, or -1 if
    unreachable. s == t answers 0. Exact integers (paths reach ~10**16,
    past 2**53, so no floats anywhere).
  * Standard input/output are not used; the program exits immediately.

Algorithm: Dijkstra once per distinct query source, stopping as soon as
every target asked from that source is settled; repeated (s, t) pairs are
answered from one run. Two engines, chosen by the edge weights:
  * weights all in {0, 1, 2}: Dial's algorithm with a 3-slot circular
    bucket deque (a 0-1-2 BFS). Any distance newly relaxed while the
    pointer is at `cur` lies in [cur, cur+2], so three buckets suffice,
    and nodes leave the buckets in nondecreasing distance order exactly
    like Dijkstra. This is far cheaper per edge than a heap.
  * otherwise: binary-heap Dijkstra (heapq) with a fresh distance list
    per source and lazy deletion.
"""

import os
from collections import deque
from heapq import heappop, heappush

INF = 1 << 62


def dijkstra_heap(adj, n, s, targets):
    """Heap Dijkstra from s; returns {target: distance} for settled targets.

    Stops once every target in `targets` is popped (settled).
    """
    dist = [INF] * n
    dist[s] = 0
    heap = [(0, s)]
    push = heappush
    pop = heappop
    if len(targets) == 1:
        # Single target (the common case in the many-sources test, where
        # most sources ask one or two queries): compare directly instead
        # of building and probing a set on every pop.
        t = next(iter(targets))
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if u == t:
                return {t: d}
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        return {}
    need = set(targets)
    found = {}
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if u in need:
            found[u] = d
            need.discard(u)
            if not need:
                return found
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd, v))
    return found


def dijkstra_dial(adj, n, s, targets):
    """Dial's algorithm for edge weights in {0, 1, 2}.

    Three circular buckets hold nodes at distances cur, cur+1, cur+2.
    A node relaxed while the pointer is at `cur` gets distance at most
    cur+2 and at least cur, so it always lands in a live bucket, and a
    bucket is only emptied when the pointer equals its distance, which
    makes extraction order nondecreasing -- Dijkstra's invariant.
    """
    dist = [INF] * n
    dist[s] = 0
    buckets = (deque([s]), deque(), deque())
    cur = 0
    queued = 1
    need = set(targets)
    found = {}
    while queued:
        bucket = buckets[cur % 3]
        while bucket:
            u = bucket.popleft()
            queued -= 1
            if dist[u] != cur:
                continue  # stale entry, relaxed to a smaller distance
            if u in need:
                found[u] = cur
                need.discard(u)
                if not need:
                    return found
            for v, w in adj[u]:
                nd = cur + w
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd % 3].append(v)
                    queued += 1
        if not queued:
            break
        if buckets[(cur + 1) % 3]:
            cur += 1
        elif buckets[(cur + 2) % 3]:
            cur += 2
        else:
            break
    return found


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    case_id = names[0][:-3] if names[0].endswith(".in") else names[0]
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    answers = [-1] * q
    if m == 0:
        # No edges: only s == t is reachable, with distance 0.
        idx = 3
        for qi in range(q):
            if nums[idx] == nums[idx + 1]:
                answers[qi] = 0
            idx += 2
    else:
        adj = [[] for _ in range(n)]
        max_w = 0
        idx = 3
        for _ in range(m):
            u = nums[idx]
            v = nums[idx + 1]
            w = nums[idx + 2]
            idx += 3
            if w > max_w:
                max_w = w
            adj[u].append((v, w))

        # Group queries by source, then by target (dedupe repeated pairs).
        by_source = {}
        for qi in range(q):
            s = nums[idx]
            t = nums[idx + 1]
            idx += 2
            per_src = by_source.get(s)
            if per_src is None:
                by_source[s] = {t: [qi]}
            else:
                lst = per_src.get(t)
                if lst is None:
                    per_src[t] = [qi]
                else:
                    lst.append(qi)

        solve = dijkstra_dial if max_w <= 2 else dijkstra_heap
        for s, per_src in by_source.items():
            found = solve(adj, n, s, per_src.keys())
            for t, d in found.items():
                for qi in per_src[t]:
                    answers[qi] = d

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, case_id + ".out")
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, answers)))
        f.write("\n")


if __name__ == "__main__":
    main()
