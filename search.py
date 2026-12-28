"""CSA17 Assignment 1 - uninformed search for a hospital medicine-delivery robot.
Register No: 192525328"""
import heapq, random, sys
from collections import deque

B = 4  # each junction opens into 4 new locations


def build_hospital(n, seed=42, link_p=0.10):
    """4-ary corridor tree + 10% side links (lifts/shortcuts) + 1 isolated room (id n)."""
    rng = random.Random(seed)
    adj = [[] for _ in range(n + 1)]

    def link(u, v):
        c = rng.randint(1, 10)          # travel time
        adj[u].append((v, c))
        adj[v].append((u, c))

    for v in range(1, n):
        link((v - 1) // B, v)
    for v in range(1, n - 1):
        if rng.random() < link_p:
            link(v, v + 1)
    return adj


def components(adj):
    """Preprocessing for DFS/IDDFS: label connected components, O(V+E)."""
    comp = [-1] * len(adj)
    for s in range(len(adj)):
        if comp[s] < 0:
            comp[s] = s
            stack = [s]
            while stack:
                u = stack.pop()
                for v, _ in adj[u]:
                    if comp[v] < 0:
                        comp[v] = s
                        stack.append(v)
    return comp


def path_from(parent, g):
    p = []
    while g is not None:
        p.append(g)
        g = parent[g]
    return p[::-1]


def path_cost(adj, path):
    return sum(min(c for w, c in adj[u] if w == v) for u, v in zip(path, path[1:]))


def bfs(adj, s, g, comp=None):
    st = dict(generated=1, expanded=0, frontier=1)
    if s == g:
        return [s], st
    parent = {s: None}
    q = deque([s])
    while q:
        u = q.popleft()
        st["expanded"] += 1
        for v, _ in adj[u]:
            if v not in parent:
                parent[v] = u
                st["generated"] += 1
                if v == g:
                    return path_from(parent, g), st
                q.append(v)
        if len(q) > st["frontier"]:
            st["frontier"] = len(q)
    return None, st


def ucs(adj, s, g, comp=None):
    st = dict(generated=1, expanded=0, frontier=1)
    best, parent = {s: 0}, {s: None}
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > best[u]:
            continue                      # stale entry
        if u == g:                        # goal test on expansion keeps it optimal
            return path_from(parent, g), st
        st["expanded"] += 1
        for v, c in adj[u]:
            nd = d + c
            if nd < best.get(v, float("inf")):
                best[v], parent[v] = nd, u
                heapq.heappush(pq, (nd, v))
                st["generated"] += 1
        if len(pq) > st["frontier"]:
            st["frontier"] = len(pq)
    return None, st


def iddfs(adj, s, g, comp):
    """Recursive depth-limited DFS repeated for limit = 0,1,2,..."""
    st = dict(generated=1, expanded=0, frontier=1)
    if comp[s] != comp[g]:
        return None, st                   # unreachable: answered by preprocessing
    path, on_path = [s], {s}

    def dls(u, limit):
        if u == g:
            return True, False
        if limit == 0:
            return False, True            # cut off
        st["expanded"] += 1
        cut = False
        for v, _ in adj[u]:
            if v in on_path:
                continue                  # no cycles on the current path
            st["generated"] += 1
            path.append(v)
            on_path.add(v)
            if len(path) > st["frontier"]:
                st["frontier"] = len(path)
            found, c = dls(v, limit - 1)
            if found:
                return True, False
            cut = cut or c
            path.pop()
            on_path.discard(v)
        return False, cut

    limit = 0
    while True:
        found, cut = dls(s, limit)
        if found:
            return path, st
        if not cut:
            return None, st
        limit += 1


ALGOS = {"BFS": bfs, "UCS": ucs, "IDDFS": iddfs}
