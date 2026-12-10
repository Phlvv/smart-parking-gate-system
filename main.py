"""Demo CLI Smart Parking & Gate System."""
from datetime import datetime, timedelta
from parking import (ParkingSystem, DuplicateVehicleError, NotFoundError, NothingToUndoError)

MENU = """
=== SMART PARKING & GATE SYSTEM ===
1. Antri Gate In          5. Cari kendaraan (Ticket/Plat)
2. Proses Gate In         6. Daftar aktif (urut Entry Time)
3. Antri Gate Out         7. Daftar aktif (urut Prioritas)
4. Proses Gate Out        8. Undo aksi terakhir
9. Jalankan skenario demo otomatis      0. Keluar"""


def show(v):
    out = f" | keluar {v.exit_time:%H:%M} | biaya Rp{v.fee:,}" if v.status == "Out" else ""
    print(f"  {v.ticket_id} | {v.plate} | {v.vehicle_type} | {v.priority} | masuk {v.entry_time:%d-%m %H:%M} | {v.status}{out}")


def demo(s):
    t0 = datetime(2026, 12, 3, 8, 0)
    print("\n[1] Tiga kendaraan masuk melalui antrian FIFO")
    for plate, vt, pr in [("B 1111 AA", "Mobil", "Regular"), ("B 2222 BB", "Motor", "VIP"), ("B 3333 CC", "Mobil", "VIP")]:
        s.enqueue_in(plate, vt, pr)
    for i in range(3):
        show(s.process_gate_in(t0 + timedelta(minutes=10 * i)))
    print("\n[2] Plat duplikat ditolak")
    try: s.gate_in("B 1111 AA", now=t0)
    except DuplicateVehicleError as e: print("  DITOLAK:", e)
    print("\n[3] Urut prioritas (VIP dulu, kronologis terjaga)")
    for v in s.sorted_by_priority(): show(v)
    print("\n[4] Kendaraan B 2222 BB keluar setelah 2 jam 15 menit (dibulatkan 3 jam)")
    show(s.gate_out("B 2222 BB", t0 + timedelta(hours=2, minutes=25)))
    print("\n[5] Operator salah proses -> Undo")
    print(" ", s.undo()); show(s.lookup("B 2222 BB"))
    print("\n[6] B 3333 CC keluar setelah 26 jam (ada tarif menginap)")
    show(s.gate_out("B 3333 CC", t0 + timedelta(hours=26, minutes=20)))


def main():
    s = ParkingSystem()
    while True:
        print(MENU)
        c = input("Pilih: ").strip()
        try:
            if c == "1":
                s.enqueue_in(input("Plat: "), input("Jenis (Mobil/Motor): ").title(), input("Prioritas (VIP/Regular): ").upper().replace("REGULAR", "Regular"))
                print("Masuk antrian.")
            elif c == "2": show(s.process_gate_in())
            elif c == "3": s.enqueue_out(input("Ticket ID / Plat: ")); print("Masuk antrian keluar.")
            elif c == "4": show(s.process_gate_out())
            elif c == "5": show(s.lookup(input("Ticket ID / Plat: ")))
            elif c == "6": [show(v) for v in s.sorted_by_entry()]
            elif c == "7": [show(v) for v in s.sorted_by_priority()]
            elif c == "8": print(s.undo())
            elif c == "9": demo(s)
            elif c == "0": break
        except (DuplicateVehicleError, NotFoundError, NothingToUndoError, ValueError, IndexError) as e:
            print("!", e if str(e) else "Antrian kosong")


if __name__ == "__main__":
    main()
