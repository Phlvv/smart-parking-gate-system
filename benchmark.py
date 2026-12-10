"""Benchmark empiris: struktur data pilihan vs pembanding."""
import json, random, time
from collections import deque
from parking.algorithms import merge_sort, linear_search

SIZES = [1_000, 10_000, 100_000, 1_000_000]
results = {}


def timeit(fn, repeat=5):
    best = []
    for _ in range(repeat):
        t = time.perf_counter(); fn(); best.append(time.perf_counter() - t)
    return sum(best) / len(best)


def per_op(total, ops):
    return total / ops * 1e6   # mikrodetik per operasi

# 1. Cek duplikasi (kasus terburuk: elemen tidak ada): list vs set
r = {"list": [], "set": []}
for n in SIZES:
    data = [f"B {i} XYZ" for i in range(n)]
    s = set(data); target = "TIDAK ADA"
    ops_l = 20 if n >= 100_000 else 200
    r["list"].append(per_op(timeit(lambda: [target in data for _ in range(ops_l)], 3), ops_l))
    r["set"].append(per_op(timeit(lambda: [target in s for _ in range(10_000)]), 10_000))
results["duplicate"] = r

# 2. Lookup: linear search vs hash table (kasus terburuk linear: elemen terakhir)
class V:
    __slots__ = ("ticket",)
    def __init__(self, t): self.ticket = t

r = {"linear": [], "hash": []}
for n in SIZES:
    vs = [V(f"TKT-{i}") for i in range(n)]
    h = {v.ticket: v for v in vs}; target = f"TKT-{n-1}"
    ops_l = 5 if n >= 100_000 else 50
    r["linear"].append(per_op(timeit(lambda: [linear_search(vs, lambda x: x.ticket, target) for _ in range(ops_l)], 3), ops_l))
    r["hash"].append(per_op(timeit(lambda: [h.get(target) for _ in range(10_000)]), 10_000))
results["lookup"] = r

# 3. Dequeue: list.pop(0) vs deque.popleft (1000 operasi per ukuran)
r = {"list_pop0": [], "deque_popleft": []}
K = 1000
for n in SIZES:
    def run_list():
        a = list(range(n))
        t = time.perf_counter()
        for _ in range(K): a.pop(0)
        return time.perf_counter() - t
    def run_deque():
        d = deque(range(n))
        t = time.perf_counter()
        for _ in range(K): d.popleft()
        return time.perf_counter() - t
    r["list_pop0"].append(per_op(sum(run_list() for _ in range(3)) / 3, K))
    r["deque_popleft"].append(per_op(sum(run_deque() for _ in range(3)) / 3, K))
results["queue"] = r

# 4. Sorting: merge sort buatan sendiri vs sorted() (Timsort), data acak
r = {"merge_sort": [], "timsort": []}
for n in SIZES[:3]:  # 1 juta untuk merge sort Python murni terlalu lambat; dicatat di laporan
    data = [random.random() for _ in range(n)]
    r["merge_sort"].append(timeit(lambda: merge_sort(data), 3) * 1000)
    r["timsort"].append(timeit(lambda: sorted(data), 3) * 1000)
results["sort"] = r

json.dump({"sizes": SIZES, "results": results}, open("benchmark_results.json", "w"), indent=1)
print(json.dumps(results, indent=1))
