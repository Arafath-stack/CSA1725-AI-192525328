"""How often is the fewest-moves route (BFS/IDDFS) also the fastest (UCS)?"""
import random
from search import *

adj = build_hospital(10_000, 42)
comp = components(adj)
rng = random.Random(7)
bad = {"BFS": [], "IDDFS": []}
T = 200
for _ in range(T):
    s, g = rng.sample(range(10_000), 2)
    best = path_cost(adj, ucs(adj, s, g)[0])
    for name in bad:
        c = path_cost(adj, ALGOS[name](adj, s, g, comp)[0])
        assert c >= best
        if c > best:
            bad[name].append(100 * (c - best) / best)
for name, x in bad.items():
    print(f"{name}: sub-optimal in {len(x)}/{T} random pairs, mean extra time "
          f"{sum(x) / max(len(x), 1):.1f}%, max {max(x, default=0):.1f}%")
