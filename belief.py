"""Day-4 challenge: robot only knows it is at one of k junctions."""
import random
from collections import deque

GRID = ["D...#..",
        ".##....",
        "...#.#.",
        "#......",
        "..##.#.",
        ".....#."]
CELLS = [(r, c) for r, row in enumerate(GRID) for c, x in enumerate(row) if x != "#"]
FREE = set(CELLS)
DOCK = frozenset([(0, 0)])
MOVES = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}


def step(p, a):
    q = (p[0] + MOVES[a][0], p[1] + MOVES[a][1])
    return q if q in FREE else p              # bumping a wall = stay


def percept(p):
    return tuple(step(p, a) == p for a in MOVES)   # which sides are walls


def no_sensor(start):
    """BFS over belief states -> one fixed action sequence."""
    parent = {start: None}
    q = deque([start])
    while q:
        b = q.popleft()
        if b == DOCK:
            n = 0
            while parent[b] is not None:
                b, n = parent[b], n + 1
            return n, len(parent)
        for a in MOVES:
            nb = frozenset(step(p, a) for p in b)
            if nb not in parent:
                parent[nb] = b
                q.append(nb)
    return None, len(parent)


def split(b):
    groups = {}
    for p in b:
        groups.setdefault(percept(p), set()).add(p)
    return [frozenset(g) for g in groups.values()]


def with_sensor(start):
    """AND-OR search with increasing depth -> conditional plan (worst-case length)."""
    seen, fail = set(), {}

    def solve(b, limit):
        seen.add(b)
        if b == DOCK:
            return True
        if limit == 0 or fail.get(b, -1) >= limit:
            return False
        for a in MOVES:                                   # OR: choose an action
            nxt = frozenset(step(p, a) for p in b)
            if all(solve(o, limit - 1) for o in split(nxt)):  # AND: every percept
                return True
        fail[b] = limit
        return False

    first = split(start)
    for limit in range(0, 80):
        fail.clear()
        if all(solve(o, limit) for o in first):
            return limit, len(seen)
    return None, len(seen)


if __name__ == "__main__":
    rng = random.Random(42)
    print(f"free junctions={len(CELLS)} seed=42, 10 trials per k")
    print("k | no-sensor plan, beliefs | sensor plan, beliefs")
    for k in (2, 4, 8):
        a = []
        for _ in range(10):
            s = frozenset(rng.sample(CELLS, k))
            a.append((*no_sensor(s), *with_sensor(s)))
        assert all(x[2] <= x[0] for x in a)  # sensing never lengthens a plan
        m = [sum(col) / len(a) for col in zip(*a)]
        print(f"{k} | {m[0]:.1f}, {m[1]:.1f} | {m[2]:.1f}, {m[3]:.1f}")
