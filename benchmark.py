"""Benchmark empiris Smart Parking & Gate System (versi 2).

Membandingkan struktur data pilihan dengan pembandingnya pada beberapa ukuran data (n),
dengan pengulangan, lalu menyimpan ringkasan (rata-rata, simpangan baku, median, min, maks)
dan data mentah (raw data) setiap pengulangan.

Contoh penggunaan (jalankan dari folder yang berisi main.py):
    python benchmark.py --label reza --cpu "Intel Core i5-8250U" --ram "16 GB"
    python benchmark.py --quick        # uji cepat: n kecil, 3 pengulangan

Keluaran:
    benchmark_summary_<label>.json   ringkasan statistik
    benchmark_raw_<label>.json       data mentah + metadata perangkat
    benchmark_raw_<label>.csv        data mentah dalam format tabel
"""
import argparse
import csv
import gc
import json
import platform
import random
import statistics
import time
from collections import deque
from datetime import datetime

from parking.algorithms import linear_search, merge_sort

SIZES_FULL = [1_000, 10_000, 100_000, 1_000_000]
SORT_MAX_N = 100_000          # merge sort Python murni pada 1.000.000 tidak praktis
DEQUEUE_OPS = 1_000           # jumlah dequeue berturut-turut per pengulangan
SEED = 2026                   # agar data acak dapat direproduksi

# Skenario: (nama, {metode: satuan})
SCENARIOS = {
    "duplicate": {"list": "us/op", "set": "us/op"},
    "lookup": {"linear": "us/op", "hash": "us/op"},
    "queue": {"list_pop0": "us/op", "deque_popleft": "us/op"},
    "sort": {"merge_sort": "ms/sort", "timsort": "ms/sort"},
}


class V:
    """Objek ringan pengganti Vehicle untuk uji pencarian."""
    __slots__ = ("ticket",)

    def __init__(self, t):
        self.ticket = t


def per_op_us(fn, ops):
    """Jalankan fn sekali (berisi `ops` operasi) lalu kembalikan mikrodetik per operasi."""
    gc.collect()
    t = time.perf_counter()
    fn()
    return (time.perf_counter() - t) / ops * 1e6


def repeat(fn, times):
    fn()  # pemanasan, hasil dibuang
    return [fn() for _ in range(times)]


def bench_duplicate(n, reps):
    data = [f"B {i} XYZ" for i in range(n)]
    s = set(data)
    target = "TIDAK ADA"                       # kasus terburuk: tidak ditemukan
    ops_list = 20 if n >= 100_000 else 200
    ops_set = 10_000

    def run_list():
        def f():
            for _ in range(ops_list):
                target in data
        return per_op_us(f, ops_list)

    def run_set():
        def f():
            for _ in range(ops_set):
                target in s
        return per_op_us(f, ops_set)

    return {"list": repeat(run_list, reps), "set": repeat(run_set, reps)}


def bench_lookup(n, reps):
    vs = [V(f"TKT-{i}") for i in range(n)]
    h = {v.ticket: v for v in vs}
    target = f"TKT-{n - 1}"                    # kasus terburuk linear: elemen terakhir
    ops_lin = 5 if n >= 100_000 else 50
    ops_hash = 10_000
    key = lambda x: x.ticket

    def run_linear():
        def f():
            for _ in range(ops_lin):
                linear_search(vs, key, target)
        return per_op_us(f, ops_lin)

    def run_hash():
        def f():
            for _ in range(ops_hash):
                h.get(target)
        return per_op_us(f, ops_hash)

    return {"linear": repeat(run_linear, reps), "hash": repeat(run_hash, reps)}


def bench_queue(n, reps):
    def run_list():
        a = list(range(n))
        gc.collect()
        t = time.perf_counter()
        for _ in range(DEQUEUE_OPS):
            a.pop(0)
        return (time.perf_counter() - t) / DEQUEUE_OPS * 1e6

    def run_deque():
        d = deque(range(n))
        gc.collect()
        t = time.perf_counter()
        for _ in range(DEQUEUE_OPS):
            d.popleft()
        return (time.perf_counter() - t) / DEQUEUE_OPS * 1e6

    return {"list_pop0": repeat(run_list, reps), "deque_popleft": repeat(run_deque, reps)}


def bench_sort(n, reps):
    rnd = random.Random(SEED)
    data = [rnd.random() for _ in range(n)]

    def run_merge():
        gc.collect()
        t = time.perf_counter()
        merge_sort(data)
        return (time.perf_counter() - t) * 1000

    def run_tim():
        gc.collect()
        t = time.perf_counter()
        sorted(data)
        return (time.perf_counter() - t) * 1000

    return {"merge_sort": repeat(run_merge, reps), "timsort": repeat(run_tim, reps)}


BENCHES = {"duplicate": bench_duplicate, "lookup": bench_lookup, "queue": bench_queue, "sort": bench_sort}


def stats(values):
    return {
        "mean": statistics.fmean(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0.0,
        "median": statistics.median(values),
        "min": min(values),
        "max": max(values),
    }


def main():
    ap = argparse.ArgumentParser(description="Benchmark Smart Parking & Gate System")
    ap.add_argument("--label", default="default", help="nama pendek perangkat, mis. reza atau amriza")
    ap.add_argument("--cpu", default="", help="nama prosesor, mis. 'Intel Core i5-8250U'")
    ap.add_argument("--ram", default="", help="kapasitas RAM, mis. '16 GB'")
    ap.add_argument("--repeat", type=int, default=10, help="jumlah pengulangan (default 10)")
    ap.add_argument("--quick", action="store_true", help="uji cepat (n kecil, 3 pengulangan)")
    args = ap.parse_args()

    sizes = [1_000, 10_000] if args.quick else SIZES_FULL
    reps = 3 if args.quick else args.repeat
    meta = {
        "label": args.label, "cpu": args.cpu, "ram": args.ram,
        "os": platform.platform(), "python": platform.python_version(),
        "machine": platform.machine(), "date": datetime.now().isoformat(timespec="seconds"),
        "repeat": reps, "sizes": sizes, "sort_max_n": SORT_MAX_N, "dequeue_ops": DEQUEUE_OPS,
        "seed": SEED, "quick_mode": args.quick,
    }
    print(f"Benchmark '{args.label}' | Python {meta['python']} | {meta['os']}")
    print(f"Ukuran n: {sizes} | pengulangan: {reps}\n")
    t0 = time.perf_counter()

    raw = {sc: {m: {} for m in methods} for sc, methods in SCENARIOS.items()}
    for sc, fn in BENCHES.items():
        for n in sizes:
            if sc == "sort" and n > SORT_MAX_N:
                continue
            res = fn(n, reps)
            for m, vals in res.items():
                raw[sc][m][str(n)] = vals
            line = "  ".join(f"{m}={statistics.fmean(v):.4g}" for m, v in res.items())
            print(f"[{sc:9s}] n={n:>9,d}  {line}  ({SCENARIOS[sc][next(iter(res))]})")

    summary = {"meta": meta, "sizes": sizes, "results": {}}
    for sc, methods in raw.items():
        summary["results"][sc] = {}
        for m, per_n in methods.items():
            ns = [n for n in sizes if str(n) in per_n]
            st = [stats(per_n[str(n)]) for n in ns]
            summary["results"][sc][m] = {
                "unit": SCENARIOS[sc][m], "n": ns,
                **{k: [s[k] for s in st] for k in ("mean", "std", "median", "min", "max")},
            }

    lab = args.label
    json.dump(summary, open(f"benchmark_summary_{lab}.json", "w"), indent=1)
    json.dump({"meta": meta, "raw": raw}, open(f"benchmark_raw_{lab}.json", "w"), indent=1)
    with open(f"benchmark_raw_{lab}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "method", "unit", "n", "repetition", "value"])
        for sc, methods in raw.items():
            for m, per_n in methods.items():
                for n, vals in per_n.items():
                    for i, v in enumerate(vals, 1):
                        w.writerow([sc, m, SCENARIOS[sc][m], n, i, v])

    print(f"\nSelesai dalam {time.perf_counter() - t0:.1f} detik.")
    print(f"File dibuat: benchmark_summary_{lab}.json, benchmark_raw_{lab}.json, benchmark_raw_{lab}.csv")


if __name__ == "__main__":
    main()
