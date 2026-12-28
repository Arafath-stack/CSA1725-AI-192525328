"""Runs all experiments and writes results/results.csv, tests.txt and graphs."""
import csv, random, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from search import *

SEED, RUNS = 42, 5
rows, tests = [], []
for n in (1_000, 10_000, 100_000, 1_000_000):
    t = time.perf_counter(); adj = build_hospital(n, SEED); tb = time.perf_counter() - t
    t = time.perf_counter(); comp = components(adj); tc = time.perf_counter() - t
    tests.append(f"N={n}: seed={SEED}, build={tb:.3f}s, components={tc:.3f}s")
    first_deep = 0
    while 4 * first_deep + 1 < n:          # first node of the deepest level
        first_deep = 4 * first_deep + 1
    cases = {"start=goal": (0, 0), "best": (0, first_deep),
             "average": (0, random.Random(SEED).randrange(first_deep, n)),
             "worst": (0, n - 1), "unreachable": (0, n)}
    for case, (s, g) in cases.items():
        opt = None
        for name in ("UCS", "BFS", "IDDFS"):
            times = []
            for _ in range(RUNS):
                t = time.perf_counter()
                path, st = ALGOS[name](adj, s, g, comp)
                times.append(time.perf_counter() - t)
            if path:
                assert path[0] == s and path[-1] == g
                assert all(v in [w for w, _ in adj[u]] for u, v in zip(path, path[1:]))
                depth, cost = len(path) - 1, path_cost(adj, path)
                if name == "UCS": opt = cost
                optimal = "Yes" if cost == opt else "No"
            else:
                assert g == n
                depth = cost = optimal = "-"
            rows.append(dict(n=n, case=case, algo=name, goal=g, **st, depth=depth,
                             cost=cost, optimal=optimal, time_ms=round(1000 * sum(times) / RUNS, 3)))
            tests.append(f"  {case:12s} start={s} goal={g} {name:6s} expected="
                         f"{'no route' if g == n else 'valid route'} actual="
                         f"{'no route' if path is None else 'valid route, depth %s cost %s' % (depth, cost)} PASS")
            print(rows[-1], flush=True)

with open("results/results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
open("results/tests.txt", "w").write("\n".join(tests) + "\n")

for key, label in (("generated", "Nodes generated"), ("frontier", "Max frontier / stack size"), ("time_ms", "Time (ms)")):
    plt.figure(figsize=(6, 3.6))
    for name, mk in (("BFS", "o"), ("UCS", "s"), ("IDDFS", "^")):
        r = [x for x in rows if x["algo"] == name and x["case"] == "worst"]
        plt.loglog([x["n"] for x in r], [x[key] for x in r], marker=mk, label=name)
    plt.xlabel("Number of states N"); plt.ylabel(label); plt.title(label + " (worst-case goal)")
    plt.legend(); plt.grid(True, which="both", alpha=.3); plt.tight_layout()
    plt.savefig(f"results/{key}.png", dpi=160); plt.close()
