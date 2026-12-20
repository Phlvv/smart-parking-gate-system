"""Menghasilkan ulang tabel dan grafik naskah dari data mentah benchmark.

    python analyze_benchmark.py                          # memakai semua benchmark_raw_*.csv di folder ini
    python analyze_benchmark.py --glob "benchmark_raw_reza_s*.csv"

Rumus (semua dihitung dari nilai presisi penuh, bukan dari angka yang dibulatkan di tabel):
    mean    = rata-rata per_operation_time seluruh pengulangan (phase = measure)
    SD      = simpangan baku SAMPEL (penyebut N-1) dari pengulangan tersebut
    CV      = SD / mean x 100%
    speedup = mean(pembanding) / mean(struktur data terpilih)
    titik impas indeks  q* = B / (L - H), dengan B = waktu membangun dict, L = waktu linear search per kueri,
                         H = waktu pencarian hash per kueri (kueri hit acak); valid bila L > H
Keluaran di folder analysis/: benchmark_stats.csv, benchmark_tables.md, benchmark_chart_main.png,
benchmark_chart_variants.png
"""
import argparse
import csv
import glob
import json
import math
import os
import statistics
from collections import defaultdict

PAIRS = {  # scenario: [(pembanding, terpilih)]
    "duplicate": [("list", "set")],
    "lookup": [("linear_py", "hash"), ("list_index_native", "hash")],
    "queue": [("list_pop0", "deque_popleft")],
    "sort": [("merge_sort", "timsort")],
    "endtoend": [("naive_list", "optimized")],
}


def fid(x, sig=4):
    """Format angka gaya Indonesia (titik ribuan, koma desimal) dengan sig digit signifikan."""
    if x == 0:
        return "0"
    mag = math.floor(math.log10(abs(x)))
    dec = max(0, sig - 1 - mag)
    s = f"{x:.{dec}f}"
    a, _, b = s.partition(".")
    a = f"{int(a):,}".replace(",", ".")
    return a + ("," + b if b else "")


def fint(n):
    return f"{int(n):,}".replace(",", ".")


def fratio(x):
    return (fid(x, 3) if x < 10 else fid(round(x), 6)) + "x"


def load(pattern):
    files = sorted(glob.glob(pattern))
    if not files:
        raise SystemExit(f"Tidak ada berkas yang cocok dengan {pattern!r}")
    rows = []
    for fn in files:
        with open(fn, newline="") as f:
            for r in csv.DictReader(f):
                r["n"] = int(r["n"])
                r["per_operation_time"] = float(r["per_operation_time"])
                r["_file"] = os.path.basename(fn)
                rows.append(r)
    return files, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default="benchmark_raw_*.csv")
    ap.add_argument("--out", default="analysis")
    args = ap.parse_args()
    files, rows = load(args.glob)
    os.makedirs(args.out, exist_ok=True)
    meas = [r for r in rows if r["phase"] == "measure"]
    warm = [r for r in rows if r["phase"] == "warmup"]

    groups = defaultdict(list)
    sess = defaultdict(lambda: defaultdict(list))
    for r in meas:
        k = (r["scenario"], r["variant"], r["method"], r["n"])
        groups[k].append(r["per_operation_time"])
        sess[k][(r["label"], r["session"])].append(r["per_operation_time"])
    stats = {}
    for k, v in groups.items():
        m = statistics.fmean(v)
        sd = statistics.stdev(v) if len(v) > 1 else 0.0
        stats[k] = {"count": len(v), "mean": m, "sd": sd, "median": statistics.median(v), "min": min(v),
                    "max": max(v), "cv": sd / m * 100 if m else 0.0,
                    "session_means": {f"{a}_s{b}": statistics.fmean(x) for (a, b), x in sess[k].items()}}

    units = {(r["scenario"], r["variant"]): r["unit"] for r in rows}
    with open(os.path.join(args.out, "benchmark_stats.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "variant", "method", "n", "unit", "count", "mean", "sample_sd", "median", "min", "max", "cv_percent", "session_means"])
        for k in sorted(stats):
            s = stats[k]
            w.writerow([*k[:3], k[3], units[(k[0], k[1])], s["count"], s["mean"], s["sd"], s["median"], s["min"], s["max"], s["cv"],
                        json.dumps({a: round(b, 6) for a, b in s["session_means"].items()})])

    md = []
    sessions = sorted({(r["label"], r["session"]) for r in rows})
    md.append(f"# Tabel hasil benchmark (dibangkitkan otomatis)\n\nBerkas data: {', '.join(os.path.basename(x) for x in files)}\n")
    md.append(f"Sesi: {len(sessions)} ({', '.join(f'{a}-s{b}' for a, b in sessions)}). Rekaman pengukuran: {len(meas)}; "
              f"rekaman pemanasan (dibuang): {len(warm)}.\n")
    md.append("Format sel: rata-rata ± simpangan baku sampel (n pengulangan di kolom 'N'). Selisih = rata-rata pembanding / rata-rata terpilih "
              "(presisi penuh). CV = SD/mean. Error bar pada grafik = simpangan baku, bukan selang kepercayaan.\n")
    scen_order = ["duplicate", "lookup", "index_build", "queue", "sort", "endtoend"]
    for sc in scen_order:
        variants = sorted({k[1] for k in stats if k[0] == sc})
        for va in variants:
            methods = []
            for k in stats:
                if k[0] == sc and k[1] == va and k[2] not in methods:
                    methods.append(k[2])
            canon = ["list", "set", "linear_py", "list_index_native", "hash", "list_pop0", "deque_popleft",
                     "merge_sort", "timsort", "naive_list", "optimized", "dict_build", "set_build"]
            methods.sort(key=lambda m: canon.index(m) if m in canon else 99)
            ns = sorted({k[3] for k in stats if k[0] == sc and k[1] == va})
            unit = units[(sc, va)]
            md.append(f"\n## {sc} / {va} ({unit})\n")
            pairs = [p for p in PAIRS.get(sc, []) if p[0] in methods and p[1] in methods]
            head = ["n", "N"] + [f"{m} (mean ± SD)" for m in methods] + [f"selisih {a}/{b}" for a, b in pairs] + [f"CV% {m}" for m in methods]
            md.append("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
            for n in ns:
                cells = [fint(n), str(stats[(sc, va, methods[0], n)]["count"])]
                for m in methods:
                    s = stats[(sc, va, m, n)]
                    cells.append(f"{fid(s['mean'])} ± {fid(s['sd'], 3)}")
                for a, b in pairs:
                    cells.append(fratio(stats[(sc, va, a, n)]["mean"] / stats[(sc, va, b, n)]["mean"]))
                for m in methods:
                    cells.append(fid(stats[(sc, va, m, n)]['cv'], 3))
                md.append("| " + " | ".join(cells) + " |")
            md.append("\nMedian / min / maks per metode ada di benchmark_stats.csv.\n")

    # titik impas indeks
    md.append("\n## Titik impas pembangunan indeks (q* = B / (L - H))\n")
    md.append("| n | B dict (ms) | L linear (µs/kueri) | H hash (µs/kueri) | q* (kueri) |\n|---|---|---|---|---|")
    for n in sorted({k[3] for k in stats if k[0] == "index_build"}):
        try:
            B = stats[("index_build", "build", "dict_build", n)]["mean"] * 1000      # ms -> us
            L = stats[("lookup", "hit_random", "linear_py", n)]["mean"]
            H = stats[("lookup", "hit_random", "hash", n)]["mean"]
            qs = B / (L - H) if L > H else float("nan")
            md.append(f"| {fint(n)} | {fid(B / 1000)} | {fid(L)} | {fid(H)} | {fid(qs, 3)} |")
        except KeyError:
            pass

    # memori
    for fn in sorted(glob.glob(args.glob.replace("raw", "summary").replace(".csv", ".json")))[:1]:
        mem = json.load(open(fn)).get("memory_container_bytes", {})
        if mem:
            md.append("\n## Ukuran kontainer (byte, tanpa objek elemen)\n")
            md.append("| n | list | set | dict | deque | set / list |\n|---|---|---|---|---|---|")
            for n, d in mem.items():
                md.append(f"| {fint(n)} | {fint(d['list_bytes'])} | {fint(d['set_bytes'])} | {fint(d['dict_bytes'])} | "
                          f"{fint(d['deque_bytes'])} | {fid(d['set_bytes'] / d['list_bytes'], 2)}x |")
    open(os.path.join(args.out, "benchmark_tables.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib tidak terpasang: grafik dilewati (pip install matplotlib).")
        plt = None
    if plt:
        plt.rcParams.update({"font.family": "serif", "font.size": 8})

        def series(sc, va, m):
            ns = sorted(k[3] for k in stats if k[:3] == (sc, va, m))
            return ns, [stats[(sc, va, m, n)]["mean"] for n in ns], [stats[(sc, va, m, n)]["sd"] for n in ns]

        def draw(ax, title, ylab, items):
            for i, (sc, va, m, lab) in enumerate(items):
                ns, mu, sd = series(sc, va, m)
                if ns:
                    ax.errorbar(ns, mu, yerr=sd, marker="osD^v<>"[i % 7], ms=3.5, lw=1.1, capsize=2, label=lab)
            ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(title, fontsize=9)
            ax.set_xlabel("n"); ax.set_ylabel(ylab); ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=6)

        fig, ax = plt.subplots(2, 2, figsize=(6.4, 5.0))
        draw(ax[0, 0], "(a) Cek duplikasi (miss)", "µs / operasi", [("duplicate", "miss", "list", "List"), ("duplicate", "miss", "set", "Set")])
        draw(ax[0, 1], "(b) Pencarian (hit acak)", "µs / operasi", [("lookup", "hit_random", "linear_py", "Linear search (loop Python)"),
                                                                    ("lookup", "hit_random", "list_index_native", "list.index (native)"),
                                                                    ("lookup", "hit_random", "hash", "Tabel hash")])
        draw(ax[1, 0], "(c) Dequeue (steady-state)", "µs / pasangan", [("queue", "steady", "list_pop0", "list.pop(0)+append"),
                                                                        ("queue", "steady", "deque_popleft", "deque.popleft()+append")])
        draw(ax[1, 1], "(d) Pengurutan (data acak)", "ms / pengurutan", [("sort", "random", "merge_sort", "Merge sort"), ("sort", "random", "timsort", "Timsort")])
        plt.tight_layout(); plt.savefig(os.path.join(args.out, "benchmark_chart_main.png"), dpi=220); plt.close(fig)

        fig, ax = plt.subplots(2, 3, figsize=(9.0, 5.4))
        draw(ax[0, 0], "Cek duplikasi: list per varian target", "µs / operasi",
             [("duplicate", v, "list", v) for v in ("hit_first", "hit_middle", "hit_last", "miss", "mixed_50hit_50miss")])
        draw(ax[0, 1], "Pencarian: linear (Python) per varian", "µs / operasi",
             [("lookup", v, "linear_py", v) for v in ("hit_last", "hit_random", "miss")])
        draw(ax[0, 2], "Dequeue: drain vs steady", "µs / operasi",
             [("queue", "drain", "list_pop0", "list drain"), ("queue", "steady", "list_pop0", "list steady"),
              ("queue", "drain", "deque_popleft", "deque drain"), ("queue", "steady", "deque_popleft", "deque steady")])
        draw(ax[1, 0], "Merge sort per distribusi", "ms / pengurutan",
             [("sort", v, "merge_sort", v) for v in ("random", "sorted", "reversed", "many_duplicates", "vehicle_equal_keys", "vehicle_two_stage")])
        draw(ax[1, 1], "Timsort per distribusi", "ms / pengurutan",
             [("sort", v, "timsort", v) for v in ("random", "sorted", "reversed", "many_duplicates", "vehicle_equal_keys", "vehicle_two_stage")])
        draw(ax[1, 2], "End-to-end: lookup_hit", "µs / operasi",
             [("endtoend", "lookup_hit", "optimized", "optimized"), ("endtoend", "lookup_hit", "naive_list", "naive_list"),
              ("endtoend", "duplicate_reject", "optimized", "dup. optimized"), ("endtoend", "duplicate_reject", "naive_list", "dup. naive")])
        plt.tight_layout(); plt.savefig(os.path.join(args.out, "benchmark_chart_variants.png"), dpi=200); plt.close(fig)
    print(f"Selesai. Hasil di folder: {args.out}/  ({len(meas)} rekaman pengukuran, {len(warm)} pemanasan)")


if __name__ == "__main__":
    main()
