"""Inti Smart Parking & Gate System."""
from collections import deque
from datetime import datetime
from typing import Optional

from .algorithms import merge_sort
from .models import Vehicle, Tariff, VEHICLE_TYPES, PRIORITIES


class DuplicateVehicleError(Exception): pass
class NotFoundError(Exception): pass
class NothingToUndoError(Exception): pass


class ParkingSystem:
    def __init__(self, tariff: Optional[Tariff] = None):
        self.tariff = tariff or Tariff()
        self.vehicles = {}            # Hash Table: ticket_id -> Vehicle
        self.plate_index = {}         # Hash Table: plate -> ticket_id terbaru
        self.active_tickets = set()   # Set: ticket aktif
        self.active_plates = set()    # Set: plat aktif
        self.gate_in_queue = deque()  # FIFO
        self.gate_out_queue = deque() # FIFO
        self.undo_stack = []          # LIFO
        self._counter = 0

    # ---------- Antrian (FIFO) ----------
    def enqueue_in(self, plate, vehicle_type="Mobil", priority="Regular"):
        if vehicle_type not in VEHICLE_TYPES or priority not in PRIORITIES:
            raise ValueError("Jenis kendaraan atau prioritas tidak valid")
        self.gate_in_queue.append((plate.strip().upper(), vehicle_type, priority))

    def enqueue_out(self, key):
        self.gate_out_queue.append(key.strip().upper())

    def process_gate_in(self, now: Optional[datetime] = None) -> Vehicle:
        plate, vtype, prio = self.gate_in_queue.popleft()  # O(1)
        return self.gate_in(plate, vtype, prio, now)

    def process_gate_out(self, now: Optional[datetime] = None) -> Vehicle:
        key = self.gate_out_queue.popleft()                # O(1)
        return self.gate_out(key, now)

    # ---------- Gate In ----------
    def gate_in(self, plate, vehicle_type="Mobil", priority="Regular", now=None) -> Vehicle:
        now = now or datetime.now()
        plate = plate.strip().upper()
        if plate in self.active_plates:                    # O(1) rata-rata
            raise DuplicateVehicleError(f"Plat {plate} masih aktif di dalam area parkir")
        self._counter += 1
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
        before = v.snapshot()
        v.exit_time = now
        v.fee = self.tariff.compute(v.vehicle_type, v.entry_time, now)
        v.status = "Out"
        self.active_tickets.discard(v.ticket_id)
        self.active_plates.discard(v.plate)
        self.undo_stack.append(("OUT", v.ticket_id, before))
        return v

    # ---------- Undo (LIFO) ----------
    def undo(self) -> str:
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
        self.vehicles[tid] = before
        self.active_tickets.add(tid)
        self.active_plates.add(before.plate)
        return f"Undo Gate Out {tid} ({before.plate})"

    # ---------- Sorting ----------
    def active_vehicles(self):
        return [self.vehicles[t] for t in self.active_tickets]

    def sorted_by_entry(self, use_builtin=False):
        vs = self.active_vehicles()
        if use_builtin:
            return sorted(vs, key=lambda v: v.entry_time)
        return merge_sort(vs, key=lambda v: v.entry_time)

    def sorted_by_priority(self):
        """VIP dulu; urutan Entry Time di dalam grup dipertahankan (stable)."""
        by_time = self.sorted_by_entry()
        return merge_sort(by_time, key=lambda v: 0 if v.priority == "VIP" else 1)
