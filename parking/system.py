"""Inti Smart Parking & Gate System.

Notasi kompleksitas: n = jumlah rekaman riwayat (seluruh tiket), a = kendaraan aktif,
q = panjang antrian, k = jumlah aksi pada Undo Stack.

Cakupan Undo: pemulihan STATE TRANSAKSI DI MEMORI (tabel tiket, indeks plat, set aktif,
status/biaya kendaraan). Undo TIDAK memulihkan isi antrian gerbang, tidak membatalkan
pembayaran di sistem lain, dan tidak mengembalikan penomoran tiket (ID yang sudah
diterbitkan tidak dipakai ulang).
"""
from collections import deque
from datetime import datetime
from typing import Optional

from .algorithms import merge_sort
from .models import Vehicle, Tariff, VEHICLE_TYPES, PRIORITIES


class DuplicateVehicleError(Exception): pass
class NotFoundError(Exception): pass
class NothingToUndoError(Exception): pass
class EmptyQueueError(IndexError): pass
class InvariantError(AssertionError): pass


class ParkingSystem:
    def __init__(self, tariff: Optional[Tariff] = None):
        self.tariff = tariff or Tariff()
        self.vehicles = {}            # Hash Table: ticket_id -> Vehicle (urutan sisip = urutan penerbitan)
        self.plate_index = {}         # Hash Table: plate -> ticket_id terbaru
        self.active_tickets = set()   # Set: ticket aktif
        self.active_plates = set()    # Set: plat aktif
        self.gate_in_queue = deque()  # FIFO
        self.gate_out_queue = deque() # FIFO
        self.undo_stack = []          # LIFO
        self._counter = 0

    # ---------- Antrian (FIFO) ----------
    def enqueue_in(self, plate, vehicle_type="Mobil", priority="Regular"):
        self._validate(plate, vehicle_type, priority)
        self.gate_in_queue.append((plate.strip().upper(), vehicle_type, priority))

    def enqueue_out(self, key):
        if not key or not key.strip():
            raise ValueError("Ticket ID / plat tidak boleh kosong")
        self.gate_out_queue.append(key.strip().upper())

    def process_gate_in(self, now: Optional[datetime] = None) -> Vehicle:
        if not self.gate_in_queue:
            raise EmptyQueueError("Antrian gerbang masuk kosong")
        plate, vtype, prio = self.gate_in_queue.popleft()  # O(1)
        return self.gate_in(plate, vtype, prio, now)

    def process_gate_out(self, now: Optional[datetime] = None) -> Vehicle:
        if not self.gate_out_queue:
            raise EmptyQueueError("Antrian gerbang keluar kosong")
        key = self.gate_out_queue.popleft()                # O(1)
        return self.gate_out(key, now)

    @staticmethod
    def _validate(plate, vehicle_type, priority):
        if not plate or not plate.strip():
            raise ValueError("Plat tidak boleh kosong")
        if vehicle_type not in VEHICLE_TYPES or priority not in PRIORITIES:
            raise ValueError("Jenis kendaraan atau prioritas tidak valid")

    # ---------- Gate In ----------
    def gate_in(self, plate, vehicle_type="Mobil", priority="Regular", now=None) -> Vehicle:
        self._validate(plate, vehicle_type, priority)
        now = now or datetime.now()
        plate = plate.strip().upper()
        if plate in self.active_plates:                    # O(1) rata-rata
            raise DuplicateVehicleError(f"Plat {plate} masih aktif di dalam area parkir")
        self._counter += 1                                 # ID tidak pernah dipakai ulang
        tid = f"TKT-{self._counter:06d}"
        if tid in self.active_tickets:
            raise DuplicateVehicleError(f"Ticket {tid} sudah aktif")
        v = Vehicle(tid, plate, vehicle_type, now, priority)
        prev_ticket = self.plate_index.get(plate)
        self.vehicles[tid] = v
        self.plate_index[plate] = tid
        self.active_tickets.add(tid)
        self.active_plates.add(plate)
        self.undo_stack.append(("IN", tid, plate, prev_ticket))
        return v

    # ---------- Lookup ----------
    def lookup(self, key) -> Vehicle:
        """Cari via Ticket ID atau Plate Number. O(1) rata-rata."""
        key = key.strip().upper()
        v = self.vehicles.get(key)
        if v is None:
            tid = self.plate_index.get(key)
            v = self.vehicles.get(tid) if tid else None
        if v is None:
            raise NotFoundError(f"Data '{key}' tidak ditemukan")
        return v

    # ---------- Gate Out ----------
    def gate_out(self, key, now=None) -> Vehicle:
        now = now or datetime.now()
        v = self.lookup(key)
        if v.status != "In":
            raise NotFoundError(f"Kendaraan {v.plate} sudah keluar")
        fee = self.tariff.compute(v.vehicle_type, v.entry_time, now)  # dihitung dulu: jika galat, state tidak berubah
        before = v.snapshot()
        v.exit_time = now
        v.fee = fee
        v.status = "Out"
        self.active_tickets.discard(v.ticket_id)
        self.active_plates.discard(v.plate)
        self.undo_stack.append(("OUT", v.ticket_id, before))
        return v

    # ---------- Undo (LIFO) ----------
    def undo(self) -> str:
        """Memulihkan state transaksi terakhir. Hanya menyentuh sejumlah tetap entri
        (satu tiket, satu plat, dua set), sehingga O(1) rata-rata."""
        if not self.undo_stack:
            raise NothingToUndoError("Tidak ada aksi untuk dibatalkan")
        action = self.undo_stack.pop()                     # O(1)
        if action[0] == "IN":
            _, tid, plate, prev_ticket = action
            del self.vehicles[tid]
            self.active_tickets.discard(tid)
            self.active_plates.discard(plate)
            if prev_ticket is None:
                self.plate_index.pop(plate, None)
            else:
                self.plate_index[plate] = prev_ticket
            return f"Undo Gate In {tid} ({plate})"
        _, tid, before = action
        self.vehicles[tid] = before                        # kunci sudah ada: urutan sisip tetap
        self.active_tickets.add(tid)
        self.active_plates.add(before.plate)
        return f"Undo Gate Out {tid} ({before.plate})"

    # ---------- Sorting ----------
    def active_vehicles(self):
        """Kendaraan aktif menurut urutan penerbitan tiket (deterministik). O(n) memindai tabel tiket."""
        return [v for v in self.vehicles.values() if v.status == "In"]

    def sorted_by_entry(self, use_builtin=False):
        vs = self.active_vehicles()
        if use_builtin:
            return sorted(vs, key=lambda v: v.entry_time)
        return merge_sort(vs, key=lambda v: v.entry_time)

    def sorted_by_priority(self):
        """VIP dulu; urutan Entry Time di dalam grup dipertahankan (stable).
        VIP hanya prioritas TAMPILAN daftar, bukan prioritas pelayanan antrian (antrian tetap FIFO)."""
        by_time = self.sorted_by_entry()
        return merge_sort(by_time, key=lambda v: 0 if v.priority == "VIP" else 1)

    # ---------- Pemeriksaan invarian ----------
    def check_invariants(self):
        """Memeriksa konsistensi struktur internal. Melempar InvariantError bila ada pelanggaran."""
        def need(cond, msg):
            if not cond:
                raise InvariantError(msg)
        active = [v for v in self.vehicles.values() if v.status == "In"]
        need(all(k == v.ticket_id for k, v in self.vehicles.items()), "kunci tabel tiket != ticket_id")
        need(self.active_tickets == {v.ticket_id for v in active}, "set tiket aktif tidak cocok dengan status In")
        need(self.active_plates == {v.plate for v in active}, "set plat aktif tidak cocok dengan status In")
        need(len(self.active_plates) == len(active), "ada plat aktif ganda")
        latest = {}
        for tid, v in self.vehicles.items():
            latest[v.plate] = tid
        need(self.plate_index == latest, "indeks plat tidak menunjuk ke tiket terbaru")
        need(all(v.status in ("In", "Out") for v in self.vehicles.values()), "status tidak valid")
        need(all((v.status == "Out") == (v.exit_time is not None) for v in self.vehicles.values()),
             "exit_time tidak konsisten dengan status")
        need(all(int(t.split("-")[1]) <= self._counter for t in self.vehicles), "ID melebihi penghitung")
        return True
