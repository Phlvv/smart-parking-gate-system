"""Entitas data dan aturan tarif."""
from dataclasses import dataclass, replace
from datetime import datetime
from math import ceil
from typing import Optional

VEHICLE_TYPES = ("Mobil", "Motor")
PRIORITIES = ("VIP", "Regular")


@dataclass
class Vehicle:
    ticket_id: str
    plate: str
    vehicle_type: str          # Mobil / Motor
    entry_time: datetime
    priority: str = "Regular"  # VIP / Regular
    status: str = "In"         # In / Out
    exit_time: Optional[datetime] = None
    fee: int = 0

    def snapshot(self) -> "Vehicle":
        """Salinan state saat ini (dipakai Undo)."""
        return replace(self)


@dataclass(frozen=True)
class Tariff:
    """Tarif contoh (Rupiah). Ubah sesuai kebutuhan.

    Kebijakan (berdasarkan durasi AKTUAL, bukan jam yang sudah dibulatkan):
      jam   = max(1, ceil(detik / 3600))      -> jam yang ditagih (minimal 1 jam)
      malam = floor(detik / 86400)            -> jumlah 24 jam penuh yang telah dilewati
      biaya = jam * tarif_per_jam + malam * tarif_menginap
    Durasi negatif (waktu keluar sebelum waktu masuk) ditolak dengan ValueError.
    """
    hourly: tuple = (("Mobil", 5000), ("Motor", 2000))
    overnight: tuple = (("Mobil", 20000), ("Motor", 10000))

    def _get(self, table, vtype):
        try:
            return dict(table)[vtype]
        except KeyError:
            raise ValueError(f"Jenis kendaraan tidak dikenal: {vtype!r}") from None

    def compute(self, vtype: str, entry: datetime, exit_: datetime) -> int:
        """O(1)."""
        seconds = (exit_ - entry).total_seconds()
        if seconds < 0:
            raise ValueError("Waktu keluar lebih awal daripada waktu masuk")
        hours = max(1, ceil(seconds / 3600))
        nights = int(seconds // 86400)
        return hours * self._get(self.hourly, vtype) + nights * self._get(self.overnight, vtype)
