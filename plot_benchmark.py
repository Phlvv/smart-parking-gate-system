import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open("benchmark_results.json")); S = d["sizes"]; R = d["results"]
fig, ax = plt.subplots(2, 2, figsize=(11, 8))
panels = [
    ("duplicate", "Cek Duplikasi: List vs Set", "µs / operasi", {"list": "List (in)", "set": "Set (in)"}),
    ("lookup", "Lookup: Linear Search vs Hash Table", "µs / operasi", {"linear": "Linear Search", "hash": "Hash Table"}),
    ("queue", "Dequeue: list.pop(0) vs deque.popleft()", "µs / operasi", {"list_pop0": "list.pop(0)", "deque_popleft": "deque.popleft()"}),
    ("sort", "Sorting: Merge Sort vs Timsort", "ms / pengurutan", {"merge_sort": "Merge Sort (buatan sendiri)", "timsort": "Timsort (sorted)"}),
]
for a, (k, title, yl, names) in zip(ax.flat, panels):
    for series, label in names.items():
        y = R[k][series]; a.plot(S[:len(y)], y, marker="o", label=label)
    a.set_xscale("log"); a.set_yscale("log"); a.set_title(title)
    a.set_xlabel("n (jumlah data)"); a.set_ylabel(yl); a.grid(True, which="both", alpha=.3); a.legend()
plt.tight_layout(); plt.savefig("benchmark_chart.png", dpi=150)
