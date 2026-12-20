import os
import random
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from matrix import MatrixCase, outcome  # noqa: E402
from parking import (ParkingSystem, Tariff, DuplicateVehicleError, NotFoundError,  # noqa: E402
                     NothingToUndoError, EmptyQueueError)
from parking.algorithms import merge_sort, linear_search  # noqa: E402

T0 = datetime(2026, 12, 1, 8, 0, 0)
M = timedelta(minutes=1)


def state(s):
    return (sorted(s.active_tickets), {t: v.status for t, v in s.vehicles.items()}, dict(s.plate_index))


class TestGateIn(MatrixCase):
    def setUp(self):
        self.s = ParkingSystem()

    def test_gate_in_baru(self):
        v = self.s.gate_in("B 1234 XYZ", "Mobil", now=T0)
        self.check("TC-01", "Gate In plat baru", 'gate_in("B 1234 XYZ","Mobil")',
                   ("TKT-000001", "In"), (v.ticket_id, v.status))

    def test_plat_duplikat(self):
        self.s.gate_in("B 1234 XYZ", now=T0)
        self.check("TC-02", "Plat duplikat (huruf kecil dan spasi tepi) ditolak", 'gate_in(" b 1234 xyz ")',
                   "DuplicateVehicleError", outcome(lambda: self.s.gate_in(" b 1234 xyz ", now=T0)))

    def test_plat_kosong(self):
        self.check("TC-03", "Plat kosong ditolak", 'gate_in("   ")',
                   "ValueError", outcome(lambda: self.s.gate_in("   ", now=T0)))

    def test_jenis_tidak_valid(self):
        self.check("TC-04", "Jenis kendaraan tidak valid ditolak", 'gate_in("B 1 A","Truk")',
                   "ValueError", outcome(lambda: self.s.gate_in("B 1 A", "Truk", now=T0)))

    def test_prioritas_tidak_valid(self):
        self.check("TC-05", "Prioritas tidak valid ditolak", 'gate_in("B 1 A","Mobil","Gold")',
                   "ValueError", outcome(lambda: self.s.gate_in("B 1 A", "Mobil", "Gold", now=T0)))

    def test_id_unik(self):
        ids = [self.s.gate_in(f"B {i} A", now=T0).ticket_id for i in range(5)]
        self.check("TC-06", "Lima Gate In menghasilkan ID unik berurutan", "5x gate_in plat berbeda",
                   [f"TKT-{i:06d}" for i in range(1, 6)], ids)

    def test_normalisasi_plat(self):
        v = self.s.gate_in(" b 9 a ", now=T0)
        self.check("TC-07", "Plat dinormalisasi (strip + huruf besar)", 'gate_in(" b 9 a ")', "B 9 A", v.plate)


class TestLookup(MatrixCase):
    def setUp(self):
        self.s = ParkingSystem()
        self.v = self.s.gate_in("B 1 A", now=T0)

    def test_lookup_ticket(self):
        self.check("TC-08", "Lookup via Ticket ID", 'lookup("TKT-000001")', "B 1 A", self.s.lookup("TKT-000001").plate)

    def test_lookup_plat(self):
        self.check("TC-09", "Lookup via plat (huruf kecil, spasi tepi)", 'lookup(" b 1 a ")',
                   "TKT-000001", self.s.lookup(" b 1 a ").ticket_id)

    def test_tiket_tidak_dikenal(self):
        self.check("TC-10", "Tiket tidak dikenal", 'lookup("TKT-999999")',
                   "NotFoundError", outcome(lambda: self.s.lookup("TKT-999999")))

    def test_sistem_kosong(self):
        self.check("TC-11", "Lookup pada sistem kosong", 'ParkingSystem().lookup("X")',
                   "NotFoundError", outcome(lambda: ParkingSystem().lookup("X")))


class TestQueue(MatrixCase):
    def setUp(self):
        self.s = ParkingSystem()

    def test_fifo(self):
        self.s.enqueue_in("A 1"); self.s.enqueue_in("A 2")
        got = [self.s.process_gate_in(T0).plate, self.s.process_gate_in(T0).plate]
        self.check("TC-12", "Urutan FIFO antrian masuk", "enqueue A 1, A 2; process 2x", ["A 1", "A 2"], got)

    def test_antrian_masuk_kosong(self):
        self.check("TC-13", "Proses antrian masuk kosong", "process_gate_in() pada antrian kosong",
                   "EmptyQueueError", outcome(lambda: self.s.process_gate_in(T0)))

    def test_antrian_keluar_kosong(self):
        self.check("TC-14", "Proses antrian keluar kosong", "process_gate_out() pada antrian kosong",
                   "EmptyQueueError", outcome(lambda: self.s.process_gate_out(T0)))

    def test_antrian_keluar(self):
        self.s.gate_in("B 5 A", now=T0)
        self.s.enqueue_out("b 5 a")
        v = self.s.process_gate_out(T0 + 30 * M)
        self.check("TC-15", "Antrian keluar memproses kendaraan", 'enqueue_out("b 5 a"); process_gate_out()',
                   ("Out", 5000), (v.status, v.fee))

    def test_enqueue_invalid(self):
        self.check("TC-16", "Enqueue jenis tidak valid", 'enqueue_in("A 1","Truk")',
                   "ValueError", outcome(lambda: self.s.enqueue_in("A 1", "Truk")))

    def test_duplikat_dalam_antrian(self):
        self.s.enqueue_in("A 1"); self.s.enqueue_in("A 1")
        self.s.process_gate_in(T0)
        res = outcome(lambda: self.s.process_gate_in(T0))
        self.check("TC-17", "Plat sama dua kali di antrian: kedua ditolak dan antrian terkonsumsi",
                   "enqueue A 1 dua kali; process 2x", ("DuplicateVehicleError", 0), (res, len(self.s.gate_in_queue)))


class TestTarif(MatrixCase):
    def hitung(self, vtype, delta):
        return Tariff().compute(vtype, T0, T0 + delta)

    def test_batas_motor(self):
        cases = [("TC-18", "0 menit (minimum 1 jam)", timedelta(0), 2000),
                 ("TC-19", "60 menit", 60 * M, 2000),
                 ("TC-20", "61 menit", 61 * M, 4000),
                 ("TC-21", "23 jam 59 menit (belum 24 jam penuh, tanpa tarif malam)", 23 * 60 * M + 59 * M, 48000),
                 ("TC-22", "24 jam 00 menit (satu malam)", 24 * 60 * M, 58000),
                 ("TC-23", "24 jam 01 menit", 24 * 60 * M + M, 60000),
                 ("TC-24", "48 jam (dua malam)", 48 * 60 * M, 116000)]
        for cid, desc, delta, exp in cases:
            self.check(cid, "Tarif Motor: " + desc, f"compute(Motor, durasi={delta})", exp, self.hitung("Motor", delta))

    def test_mobil(self):
        self.check("TC-25", "Tarif Mobil 25 jam", "compute(Mobil, 25 jam)", 145000, self.hitung("Mobil", timedelta(hours=25)))
        self.check("TC-26", "Tarif Mobil 26 jam", "compute(Mobil, 26 jam)", 150000, self.hitung("Mobil", timedelta(hours=26)))
        self.check("TC-27", "Tarif Motor 2 jam 15 menit (dibulatkan 3 jam)", "compute(Motor, 2:15)", 6000,
                   self.hitung("Motor", timedelta(hours=2, minutes=15)))

    def test_negatif(self):
        self.check("TC-28", "Durasi negatif ditolak", "compute(Motor, keluar < masuk)",
                   "ValueError", outcome(lambda: self.hitung("Motor", -M)))
        self.check("TC-29", "Jenis kendaraan tidak dikenal pada tarif", "compute(Truk, 1 jam)",
                   "ValueError", outcome(lambda: self.hitung("Truk", 60 * M)))

    def test_gate_out_waktu_negatif_tidak_mengubah_state(self):
        s = ParkingSystem()
        s.gate_in("B 1 A", "Motor", now=T0)
        res = outcome(lambda: s.gate_out("B 1 A", now=T0 - M))
        v = s.lookup("B 1 A")
        self.check("TC-30", "Gate Out dengan waktu keluar sebelum masuk ditolak dan state tidak berubah",
                   "gate_out(waktu < entry)", ("ValueError", "In", 0, True),
                   (res, v.status, v.fee, "B 1 A" in s.active_plates))


class TestGateOut(MatrixCase):
    def setUp(self):
        self.s = ParkingSystem()
        self.s.gate_in("B 1 A", "Mobil", now=T0)

    def test_gate_out(self):
        v = self.s.gate_out("TKT-000001", now=T0 + 90 * M)
        self.check("TC-31", "Gate Out via Ticket ID menetapkan status dan biaya", "gate_out(TKT-000001, +90 menit)",
                   ("Out", 10000, False), (v.status, v.fee, "B 1 A" in self.s.active_plates))

    def test_gate_out_via_plat(self):
        v = self.s.gate_out(" b 1 a ", now=T0 + 30 * M)
        self.check("TC-32", "Gate Out via plat", 'gate_out(" b 1 a ")', "Out", v.status)

    def test_keluar_ganda(self):
        self.s.gate_out("B 1 A", now=T0 + 30 * M)
        self.check("TC-33", "Keluar ganda ditolak", "gate_out dua kali",
                   "NotFoundError", outcome(lambda: self.s.gate_out("B 1 A", now=T0 + 40 * M)))

    def test_tidak_dikenal(self):
        self.check("TC-34", "Gate Out tiket tidak dikenal", 'gate_out("TKT-424242")',
                   "NotFoundError", outcome(lambda: self.s.gate_out("TKT-424242", now=T0)))

    def test_masuk_kembali(self):
        self.s.gate_out("B 1 A", now=T0 + 30 * M)
        v = self.s.gate_in("B 1 A", now=T0 + 60 * M)
        self.check("TC-35", "Masuk kembali setelah keluar menerbitkan tiket baru", "gate_in plat yang sama setelah Out",
                   ("TKT-000002", "TKT-000002"), (v.ticket_id, self.s.lookup("B 1 A").ticket_id))


class TestUndo(MatrixCase):
    def setUp(self):
        self.s = ParkingSystem()

    def test_undo_kosong(self):
        self.check("TC-36", "Undo pada stack kosong", "undo()", "NothingToUndoError", outcome(self.s.undo))

    def test_undo_gate_in_id_tidak_dipakai_ulang(self):
        self.s.gate_in("B 1 A", now=T0)
        self.s.undo()
        v = self.s.gate_in("B 1 A", now=T0)
        self.check("TC-37", "Setelah Undo Gate In, plat dapat masuk lagi dan ID lama tidak dipakai ulang",
                   "gate_in, undo, gate_in", "TKT-000002", v.ticket_id)

    def test_undo_gate_out(self):
        self.s.gate_in("B 7 A", now=T0)
        self.s.gate_out("B 7 A", now=T0 + 3 * 60 * M)
        self.s.undo()
        v = self.s.lookup("B 7 A")
        self.check("TC-38", "Undo Gate Out memulihkan status, biaya, dan waktu keluar", "gate_in, gate_out, undo",
                   ("In", 0, None, True), (v.status, v.fee, v.exit_time, "B 7 A" in self.s.active_plates))

    def test_rangkaian_undo(self):
        s = self.s
        steps = []
        s.gate_in("A", now=T0); s.check_invariants(); steps.append(state(s))
        s.gate_out("A", now=T0 + 60 * M); s.check_invariants(); steps.append(state(s))
        s.gate_in("A", now=T0 + 120 * M); s.check_invariants(); steps.append(state(s))
        s.undo(); s.check_invariants(); steps.append(state(s))
        s.undo(); s.check_invariants(); steps.append(state(s))
        exp = [
            (["TKT-000001"], {"TKT-000001": "In"}, {"A": "TKT-000001"}),
            ([], {"TKT-000001": "Out"}, {"A": "TKT-000001"}),
            (["TKT-000002"], {"TKT-000001": "Out", "TKT-000002": "In"}, {"A": "TKT-000002"}),
            ([], {"TKT-000001": "Out"}, {"A": "TKT-000001"}),
            (["TKT-000001"], {"TKT-000001": "In"}, {"A": "TKT-000001"}),
        ]
        names = ["Gate In A", "Gate Out A", "Gate In A kembali", "Undo In", "Undo Out"]
        for i, (n, e, a) in enumerate(zip(names, exp, steps), 1):
            self.check(f"TC-39{chr(96 + i)}", f"Rangkaian undo langkah {i}: {n} (state dan invarian konsisten)",
                       "In A, Out A, In A, Undo, Undo", e, a)
        nxt = s.gate_in("B", now=T0 + 200 * M)
        self.check("TC-40", "ID tiket berikutnya setelah rangkaian undo tetap unik (tidak memakai ulang TKT-000002)",
                   'gate_in("B")', "TKT-000003", nxt.ticket_id)

    def test_undo_tidak_memulihkan_antrian(self):
        self.s.enqueue_in("A 1")
        self.s.process_gate_in(T0)
        self.s.undo()
        self.check("TC-41", "Undo hanya memulihkan state transaksi, bukan isi antrian",
                   "enqueue, process_gate_in, undo", (0, False), (len(self.s.gate_in_queue), "A 1" in self.s.active_plates))

    def test_undo_lifo(self):
        for p in ("A", "B", "C"):
            self.s.gate_in(p, now=T0)
        self.s.undo()
        self.check("TC-42", "Undo bersifat LIFO: aksi terakhir dibatalkan lebih dulu", "3x gate_in; undo 1x",
                   {"A", "B"}, set(self.s.active_plates))


class TestSorting(MatrixCase):
    def setUp(self):
        self.s = ParkingSystem()

    def test_menurut_entry(self):
        self.s.gate_in("B", now=T0 + 10 * M); self.s.gate_in("A", now=T0); self.s.gate_in("C", now=T0 + 20 * M)
        self.check("TC-43", "Urut menurut Entry Time menaik", "3 kendaraan acak urutan masuk", ["A", "B", "C"],
                   [v.plate for v in self.s.sorted_by_entry()])

    def test_prioritas_stabil(self):
        self.s.gate_in("R1", priority="Regular", now=T0)
        self.s.gate_in("V1", priority="VIP", now=T0 + M)
        self.s.gate_in("R2", priority="Regular", now=T0 + 2 * M)
        self.s.gate_in("V2", priority="VIP", now=T0 + 3 * M)
        self.check("TC-44", "Urut prioritas: VIP dulu, kronologis terjaga", "R1,V1,R2,V2", ["V1", "V2", "R1", "R2"],
                   [v.plate for v in self.s.sorted_by_priority()])

    def test_key_identik_stabil(self):
        for p, pr in (("R1", "Regular"), ("V1", "VIP"), ("R2", "Regular"), ("V2", "VIP")):
            self.s.gate_in(p, priority=pr, now=T0)  # waktu masuk identik
        self.check("TC-45", "Entry Time identik: urutan penerbitan tiket dipertahankan (stabil)",
                   "4 kendaraan, now sama", ["R1", "V1", "R2", "V2"], [v.plate for v in self.s.sorted_by_entry()])
        self.check("TC-46", "Prioritas dengan Entry Time identik tetap stabil", "4 kendaraan, now sama",
                   ["V1", "V2", "R1", "R2"], [v.plate for v in self.s.sorted_by_priority()])

    def test_kosong_dan_satu(self):
        self.check("TC-47", "Pengurutan sistem kosong", "sorted_by_priority() kosong", [], self.s.sorted_by_priority())
        self.s.gate_in("A", now=T0)
        self.check("TC-48", "Pengurutan satu elemen", "satu kendaraan", ["A"], [v.plate for v in self.s.sorted_by_priority()])

    def test_hanya_aktif(self):
        self.s.gate_in("A", now=T0); self.s.gate_in("B", now=T0 + M)
        self.s.gate_out("A", now=T0 + 5 * M)
        self.check("TC-49", "Daftar terurut hanya memuat kendaraan aktif", "A keluar", ["B"],
                   [v.plate for v in self.s.sorted_by_entry()])


class TestAlgoritma(MatrixCase):
    def test_merge_sort_sama_dengan_sorted(self):
        rnd = random.Random(7)
        data = [(rnd.randint(0, 5), i) for i in range(500)]
        self.check("TC-50", "merge_sort identik dengan sorted() (termasuk kestabilan) pada 500 data dengan kunci berulang",
                   "500 pasangan (kunci 0..5, indeks)", sorted(data, key=lambda x: x[0]), merge_sort(data, key=lambda x: x[0]))

    def test_merge_sort_tepi(self):
        self.check("TC-51", "merge_sort data kosong", "[]", [], merge_sort([]))
        self.check("TC-52", "merge_sort satu elemen", "[1]", [1], merge_sort([1]))

    def test_linear_search(self):
        self.check("TC-53", "linear_search menemukan elemen", "[3,4,5] cari 5", 2, linear_search([3, 4, 5], lambda x: x, 5))
        self.check("TC-54", "linear_search tidak menemukan elemen", "[3,4,5] cari 9", -1, linear_search([3, 4, 5], lambda x: x, 9))


if __name__ == "__main__":
    unittest.main()
