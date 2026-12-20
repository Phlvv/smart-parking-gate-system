"""Benchmark empiris Smart Parking & Gate System (versi 3).

Skenario:
  duplicate  : cek duplikasi list vs set; target hit awal/tengah/akhir, miss, dan campuran 50% hit : 50% miss
  lookup     : linear search (loop Python), list.index (native), dan dict; target hit akhir, hit acak, miss
  index_build: biaya membangun dict dan set dari data (B pada analisis titik impas)
  queue      : dequeue list.pop(0) vs deque.popleft(); 'drain' (antrian dikosongkan) dan 'steady' (panjang tetap)
  sort       : merge sort buatan sendiri vs sorted(); data acak, terurut, terbalik, banyak duplikat, objek dengan
               kunci identik, dan pengurutan prioritas dua tahap
  endtoend   : operasi sistem lengkap (ParkingSystem berbasis hash/set/deque) vs NaiveSystem (hanya list)

Protokol: pemanasan dibuang (disimpan terpisah, phase=warmup), N pengulangan, urutan metode diacak tiap
pengulangan, struktur data dibangun di luar pengukuran, gc.collect() sebelum tiap pengukuran, keluaran
pengurutan diverifikasi di luar pengukuran. Semua rekaman waktu disimpan di CSV.

Contoh:
    python benchmark.py --label reza --session 1 --cpu "Intel Core i5-8250U" --ram "16 GB" --power "Best performance, charger terhubung"
    python benchmark.py --quick --label test        # uji cepat

Keluaran (per label dan sesi):
    benchmark_raw_<label>_s<sesi>.csv        seluruh rekaman waktu
    benchmark_summary_<label>_s<sesi>.json   metadata, ringkasan statistik, ukuran memori kontainer
"""
import argparse
import csv
import gc
import json
import os
import platform
import random
import statistics
import sys
import time
from collections import deque
from datetime import datetime

from parking import DuplicateVehicleError, NotFoundError, ParkingSystem
from parking.algorithms import linear_search, merge_sort
from parking.models import Vehicle

SEED = 2026
SIZES = [1_000, 10_000, 100_000, 1_000_000]
SORT_SIZES = [1_000, 10_000, 100_000]
E2E_SIZES = [1_000, 10_000, 100_000]
BASE_TARGETS = 10_000
T0 = datetime(2026, 12, 1, 8, 0, 0)


class V:
    """Objek ringan pengganti Vehicle untuk uji pencarian."""
    __slots__ = ("ticket",)

    def __init__(self, t):
        self.ticket = t


class VV:
    """Objek untuk uji pengurutan: kunci entry (acak) dan prio (dua nilai)."""
    __slots__ = ("entry", "prio")

    def __init__(self, entry, prio):
        self.entry, self.prio = entry, prio


class NaiveSystem:
    """Pembanding end-to-end: seluruh struktur berupa list (tanpa hash, set, atau deque)."""

    def __init__(self):
        self.vehicles, self.active_plates, self.counter = [], [], 0

    def gate_in(self, plate, vtype="Mobil", prio="Regular", now=None):
        plate = plate.strip().upper()
        if plate in self.active_plates:                         # O(a)
            raise DuplicateVehicleError(plate)
        self.counter += 1
        v = Vehicle(f"TKT-{self.counter:06d}", plate, vtype, now or T0, prio)
        self.vehicles.append(v)
        self.active_plates.append(plate)
        return v

    def lookup(self, key):
        key = key.strip().upper()
        for v in self.vehicles:                                  # O(n)
            if v.ticket_id == key or v.plate == key:
                return v
        raise NotFoundError(key)


# ---------------------------------------------------------------- infrastruktur
class Recorder:
    def __init__(self, meta, reps):
        self.rows, self.meta, self.reps = [], meta, reps
        self.rnd = random.Random(SEED)

    def run(self, scenario, variant, n, methods, unit, seed, verbose=True):
        """methods: {nama: (fn, jumlah_operasi)}; fn() mengembalikan detik terukur."""
        scale = 1e6 if unit == "us/op" else 1e3                  # detik -> us atau ms
        for name, (fn, ops) in methods.items():                  # pemanasan (dibuang)
            self._add(scenario, variant, name, n, "warmup", 0, seed, ops, fn(), unit, scale)
        for rep in range(1, self.reps + 1):
            order = list(methods)
            self.rnd.shuffle(order)                              # urutan metode diacak
            for name in order:
                fn, ops = methods[name]
                self._add(scenario, variant, name, n, "measure", rep, seed, ops, fn(), unit, scale)
        if verbose:
            parts = []
            for name, (_, ops) in methods.items():
                vals = [r["per_operation_time"] for r in self.rows[-len(methods) * self.reps:]
                        if r["method"] == name and r["phase"] == "measure"]
                parts.append(f"{name}={statistics.fmean(vals):.4g}")
            print(f"[{scenario:11s}] {variant:18s} n={n:>9,d}  " + "  ".join(parts) + f"  ({unit})", flush=True)

    def _add(self, scenario, variant, method, n, phase, rep, seed, ops, elapsed, unit, scale):
        self.rows.append({"label": self.meta["label"], "session": self.meta["session"], "scenario": scenario,
                          "variant": variant, "method": method, "n": n, "phase": phase, "repetition": rep,
                          "seed": seed, "operation_count": ops, "elapsed_s": elapsed, "unit": unit,
                          "per_operation_time": elapsed / ops * scale})


def timed(f):
    gc.collect()
    t = time.perf_counter()
    f()
    return time.perf_counter() - t


# ---------------------------------------------------------------- skenario
def scen_duplicate(rec, n):
    seed = SEED + n
    r = random.Random(seed)
    data = [f"B {i} XYZ" for i in range(n)]
    s = set(data)
    miss = "TIDAK ADA"
    gens = {
        "hit_first": lambda: [data[0]] * BASE_TARGETS,
        "hit_middle": lambda: [data[n // 2]] * BASE_TARGETS,
        "hit_last": lambda: [data[-1]] * BASE_TARGETS,
        "miss": lambda: [miss] * BASE_TARGETS,
        "mixed_50hit_50miss": lambda: [data[r.randrange(n)] if r.random() < 0.5 else miss for _ in range(BASE_TARGETS)],
    }
    heavy = n >= 100_000
    ops_list = {"hit_first": 10_000, "hit_middle": 40 if heavy else 400, "hit_last": 20 if heavy else 200,
                "miss": 20 if heavy else 200, "mixed_50hit_50miss": 40 if heavy else 400}
    for variant, gen in gens.items():
        base = gen()
        tl, ts = base[:ops_list[variant]], base[:BASE_TARGETS]

        def f_list(tl=tl):
            def run():
                for x in tl:
                    x in data
            return timed(run)

        def f_set(ts=ts):
            def run():
                for x in ts:
                    x in s
            return timed(run)
        rec.run("duplicate", variant, n, {"list": (f_list, len(tl)), "set": (f_set, len(ts))}, "us/op", seed)


def scen_lookup(rec, n):
    seed = SEED + n
    r = random.Random(seed)
    objs = [V(f"TKT-{i}") for i in range(n)]
    keys = [o.ticket for o in objs]
    h = {o.ticket: o for o in objs}
    gens = {"hit_last": lambda: [keys[-1]] * BASE_TARGETS,
            "hit_random": lambda: [keys[r.randrange(n)] for _ in range(BASE_TARGETS)],
            "miss": lambda: ["TKT-NONE"] * BASE_TARGETS}
    heavy = n >= 100_000
    ops_py, ops_native = (5 if heavy else 50), (20 if heavy else 200)
    kf = lambda o: o.ticket  # noqa: E731

    def native_find(t):
        try:
            return keys.index(t)
        except ValueError:
            return -1

    for variant, gen in gens.items():
        base = gen()
        tp, tn = base[:ops_py], base[:ops_native]

        def f_py(tp=tp):
            def run():
                for t in tp:
                    linear_search(objs, kf, t)
            return timed(run)

        def f_native(tn=tn):
            def run():
                for t in tn:
                    native_find(t)
            return timed(run)

        def f_hash(th=base):
            def run():
                for t in th:
                    h.get(t)
            return timed(run)
        rec.run("lookup", variant, n, {"linear_py": (f_py, len(tp)), "list_index_native": (f_native, len(tn)),
                                       "hash": (f_hash, len(base))}, "us/op", seed)


def scen_index_build(rec, n):
    seed = SEED + n
    objs = [V(f"TKT-{i}") for i in range(n)]
    data = [f"B {i} XYZ" for i in range(n)]
    rec.run("index_build", "build", n, {
        "dict_build": (lambda: timed(lambda: {o.ticket: o for o in objs}), 1),
        "set_build": (lambda: timed(lambda: set(data)), 1)}, "ms/run", seed)


def memory_table(sizes):
    out = {}
    for n in sizes:
        data = [f"B {i} XYZ" for i in range(n)]
        out[str(n)] = {"list_bytes": sys.getsizeof(data), "set_bytes": sys.getsizeof(set(data)),
                       "dict_bytes": sys.getsizeof({k: None for k in data}), "deque_bytes": sys.getsizeof(deque(data)),
                       "catatan": "ukuran kontainer saja (tanpa objek elemen)"}
    return out


def scen_queue(rec, n):
    seed = SEED + n
    K = 1000

    def drain(make, pop):
        def f():
            q = make()
            gc.collect()
            t = time.perf_counter()
            for _ in range(K):
                pop(q)
            return time.perf_counter() - t
        return f

    def steady(make, pop):
        def f():
            q = make()
            gc.collect()
            t = time.perf_counter()
            for _ in range(K):
                pop(q)
                q.append(0)
            return time.perf_counter() - t
        return f
    mk_l, mk_d = (lambda: list(range(n))), (lambda: deque(range(n)))
    rec.run("queue", "drain", n, {"list_pop0": (drain(mk_l, lambda q: q.pop(0)), K),
                                  "deque_popleft": (drain(mk_d, lambda q: q.popleft()), K)}, "us/op", seed)
    rec.run("queue", "steady", n, {"list_pop0": (steady(mk_l, lambda q: q.pop(0)), K),
                                   "deque_popleft": (steady(mk_d, lambda q: q.popleft()), K)}, "us/op", seed)


def scen_sort(rec, n):
    seed = SEED + n
    r = random.Random(seed)
    rnd_data = [r.random() for _ in range(n)]
    vehicles = [VV(r.randrange(10 * n), r.randrange(2)) for _ in range(n)]
    sets = {
        "random": (rnd_data, None),
        "sorted": (sorted(rnd_data), None),
        "reversed": (sorted(rnd_data, reverse=True), None),
        "many_duplicates": ([r.randrange(100) for _ in range(n)], None),
        "vehicle_equal_keys": (vehicles, lambda v: v.prio),
    }
    for variant, (data, key) in sets.items():
        kw = {"key": key} if key else {}
        expected = sorted(data, **kw)

        def f_merge(data=data, kw=kw, expected=expected):
            gc.collect()
            t = time.perf_counter()
            out = merge_sort(data, **kw)
            el = time.perf_counter() - t
            assert out == expected, "keluaran merge_sort salah"
            return el

        def f_tim(data=data, kw=kw, expected=expected):
            gc.collect()
            t = time.perf_counter()
            out = sorted(data, **kw)
            el = time.perf_counter() - t
            assert out == expected
            return el
        rec.run("sort", variant, n, {"merge_sort": (f_merge, 1), "timsort": (f_tim, 1)}, "ms/run", seed)

    exp2 = sorted(sorted(vehicles, key=lambda v: v.entry), key=lambda v: v.prio)

    def two_merge():
        gc.collect()
        t = time.perf_counter()
        out = merge_sort(merge_sort(vehicles, key=lambda v: v.entry), key=lambda v: v.prio)
        el = time.perf_counter() - t
        assert out == exp2
        return el

    def two_tim():
        gc.collect()
        t = time.perf_counter()
        out = sorted(sorted(vehicles, key=lambda v: v.entry), key=lambda v: v.prio)
        el = time.perf_counter() - t
        assert out == exp2
        return el
    rec.run("sort", "vehicle_two_stage", n, {"merge_sort": (two_merge, 1), "timsort": (two_tim, 1)}, "ms/run", seed)


def scen_endtoend(rec, a):
    seed = SEED + a
    OPS = 200
    r = random.Random(seed)
    plates = [f"B {i} XYZ" for i in range(a)]

    def build_opt():
        s = ParkingSystem()
        for p in plates:
            s.gate_in(p, now=T0)
        return s

    def build_naive():
        s = NaiveSystem()
        for i, p in enumerate(plates, 1):
            s.vehicles.append(Vehicle(f"TKT-{i:06d}", p, "Mobil", T0))
            s.active_plates.append(p)
        s.counter = a
        return s

    def make(op, builder):
        targets = [plates[r.randrange(a)] for _ in range(OPS)]

        def f():
            s = builder()
            gc.collect()
            if op == "lookup_hit":
                t = time.perf_counter()
                for p in targets:
                    s.lookup(p)
            elif op == "duplicate_reject":
                t = time.perf_counter()
                for p in targets:
                    try:
                        s.gate_in(p, now=T0)
                    except DuplicateVehicleError:
                        pass
            else:                                                # gate_in_new
                t = time.perf_counter()
                for i in range(OPS):
                    s.gate_in(f"N {i} NEW", now=T0)
            return time.perf_counter() - t
        return f
    for op in ("lookup_hit", "duplicate_reject", "gate_in_new"):
        rec.run("endtoend", op, a, {"optimized": (make(op, build_opt), OPS),
                                    "naive_list": (make(op, build_naive), OPS)}, "us/op", seed)


# ---------------------------------------------------------------- statistik dan keluaran
def summarize(rows):
    groups = {}
    for r in rows:
        if r["phase"] == "measure":
            groups.setdefault((r["scenario"], r["variant"], r["method"], r["n"]), []).append(r["per_operation_time"])
    res = {}
    for (sc, va, me, n), v in groups.items():
        mean = statistics.fmean(v)
        sd = statistics.stdev(v) if len(v) > 1 else 0.0
        res.setdefault(sc, {}).setdefault(va, {}).setdefault(me, {})[str(n)] = {
            "mean": mean, "std": sd, "median": statistics.median(v), "min": min(v), "max": max(v),
            "cv_percent": (sd / mean * 100) if mean else 0.0, "count": len(v)}
    return res


def main():
    ap = argparse.ArgumentParser(description="Benchmark Smart Parking & Gate System v3")
    ap.add_argument("--label", default="default")
    ap.add_argument("--session", type=int, default=1, help="nomor sesi pengukuran (1, 2, 3, ...)")
    ap.add_argument("--cpu", default="")
    ap.add_argument("--ram", default="")
    ap.add_argument("--power", default="", help="mode daya dan kondisi pengukuran, mis. 'Best performance, charger'")
    ap.add_argument("--note", default="")
    ap.add_argument("--repeat", type=int, default=10)
    ap.add_argument("--quick", action="store_true", help="uji cepat: n kecil, 3 pengulangan")
    ap.add_argument("--only", default="", help="subset skenario, dipisah koma (mis. duplicate,queue)")
    args = ap.parse_args()

    sizes = [1_000, 10_000] if args.quick else SIZES
    sort_sizes = [1_000, 10_000] if args.quick else SORT_SIZES
    e2e_sizes = [1_000] if args.quick else E2E_SIZES
    reps = 3 if args.quick else args.repeat
    only = set(filter(None, args.only.split(",")))
    want = lambda s: not only or s in only  # noqa: E731

    meta = {"label": args.label, "session": args.session, "cpu": args.cpu, "ram": args.ram, "power": args.power,
            "note": args.note, "os": platform.platform(), "os_version": platform.version(),
            "python": platform.python_version(), "python_build": sys.version, "implementation": platform.python_implementation(),
            "machine": platform.machine(), "logical_cpus": os.cpu_count(),
            "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED", "(tidak diatur: acak per proses)"),
            "date": datetime.now().isoformat(timespec="seconds"), "repeat": reps, "seed": SEED,
            "sizes": sizes, "sort_sizes": sort_sizes, "e2e_sizes": e2e_sizes, "quick_mode": args.quick}
    print(f"Benchmark v3 '{args.label}' sesi {args.session} | Python {meta['python']} | {meta['os']}")
    print(f"Pengulangan: {reps} | n: {sizes}\n", flush=True)
    t0 = time.perf_counter()
    rec = Recorder(meta, reps)
    for n in sizes:
        if want("duplicate"):
            scen_duplicate(rec, n)
        if want("lookup"):
            scen_lookup(rec, n)
        if want("index_build"):
            scen_index_build(rec, n)
        if want("queue"):
            scen_queue(rec, n)
    if want("sort"):
        for n in sort_sizes:
            scen_sort(rec, n)
    if want("endtoend"):
        for a in e2e_sizes:
            scen_endtoend(rec, a)

    tag = f"{args.label}_s{args.session}"
    cols = ["label", "session", "scenario", "variant", "method", "n", "phase", "repetition", "seed",
            "operation_count", "elapsed_s", "unit", "per_operation_time"]
    with open(f"benchmark_raw_{tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rec.rows)
    summary = {"meta": meta, "summary": summarize(rec.rows), "memory_container_bytes": memory_table(sizes),
               "total_seconds": round(time.perf_counter() - t0, 1), "rows": len(rec.rows)}
    json.dump(summary, open(f"benchmark_summary_{tag}.json", "w"), indent=1)
    print(f"\nSelesai dalam {summary['total_seconds']} detik. {len(rec.rows)} rekaman waktu.")
    print(f"File: benchmark_raw_{tag}.csv, benchmark_summary_{tag}.json")


if __name__ == "__main__":
    main()
