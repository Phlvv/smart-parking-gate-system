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
    """Tarif contoh (Rupiah). Ubah sesuai kebutuhan."""
    hourly: tuple = (("Mobil", 5000), ("Motor", 2000))
    overnight: tuple = (("Mobil", 20000), ("Motor", 10000))

    def _get(self, table, vtype):
        return dict(table)[vtype]

    def compute(self, vtype: str, entry: datetime, exit_: datetime) -> int:
        """Jam dibulatkan ke atas (min. 1 jam); tiap 24 jam penuh menambah tarif menginap. O(1)."""
        seconds = max((exit_ - entry).total_seconds(), 0)
        hours = max(1, ceil(seconds / 3600))
        nights = hours // 24
        return hours * self._get(self.hourly, vtype) + nights * self._get(self.overnight, vtype)
