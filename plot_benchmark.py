"""Membuat grafik dari benchmark_summary_<label>.json (rata-rata dengan batang simpangan baku).

    python plot_benchmark.py --label reza
"""
import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--label", default="default")
args = ap.parse_args()

d = json.load(open(f"benchmark_summary_{args.label}.json"))
R = d["results"]
rep = d["meta"]["repeat"]

panels = [
    ("duplicate", "(a) Cek duplikasi", "µs / operasi", {"list": "List", "set": "Set"}),
    ("lookup", "(b) Pencarian (lookup)", "µs / operasi", {"linear": "Linear search", "hash": "Tabel hash"}),
    ("queue", "(c) Dequeue antrian", "µs / operasi", {"list_pop0": "list.pop(0)", "deque_popleft": "deque.popleft()"}),
    ("sort", "(d) Pengurutan", "ms / pengurutan", {"merge_sort": "Merge sort (buatan sendiri)", "timsort": "Timsort (sorted)"}),
]
plt.rcParams.update({"font.family": "serif", "font.size": 8})
fig, ax = plt.subplots(2, 2, figsize=(6.4, 5.0))
for a, (k, title, ylab, names) in zip(ax.flat, panels):
    for i, (m, label) in enumerate(names.items()):
        s = R[k][m]
        a.errorbar(s["n"], s["mean"], yerr=s["std"], marker="os"[i], ms=4, lw=1.2, capsize=2, label=label)
    a.set_xscale("log"); a.set_yscale("log"); a.set_title(title, fontsize=9)
    a.set_xlabel("n (jumlah data)"); a.set_ylabel(ylab)
    a.grid(True, which="both", alpha=0.3); a.legend(fontsize=7)
fig.suptitle(f"Rata-rata ± simpangan baku dari {rep} pengulangan ({d['meta']['label']})", fontsize=8)
plt.tight_layout()
out = f"benchmark_chart_{args.label}.png"
plt.savefig(out, dpi=200)
print("Grafik dibuat:", out)
