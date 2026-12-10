import sys, os, unittest, random
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from datetime import datetime, timedelta
from parking import ParkingSystem, DuplicateVehicleError, NotFoundError, NothingToUndoError
from parking.algorithms import merge_sort, linear_search

T0 = datetime(2026, 12, 1, 8, 0, 0)


class TestParking(unittest.TestCase):
    def setUp(self):
        self.s = ParkingSystem()

    def test_gate_in_and_duplicate(self):
        self.s.gate_in("b 1234 xyz", "Mobil", now=T0)
        with self.assertRaises(DuplicateVehicleError):
            self.s.gate_in("B 1234 XYZ", "Mobil", now=T0)

    def test_lookup_by_ticket_and_plate(self):
        v = self.s.gate_in("B 1 A", now=T0)
        self.assertIs(self.s.lookup(v.ticket_id), v)
        self.assertIs(self.s.lookup("b 1 a"), v)
        with self.assertRaises(NotFoundError):
            self.s.lookup("ZZZ")

    def test_fifo_queue(self):
        self.s.enqueue_in("A 1"); self.s.enqueue_in("A 2")
        self.assertEqual(self.s.process_gate_in(T0).plate, "A 1")
        self.assertEqual(self.s.process_gate_in(T0).plate, "A 2")

    def test_fee_ceiling_and_overnight(self):
        self.s.gate_in("M 1", "Motor", now=T0)
        v = self.s.gate_out("M 1", now=T0 + timedelta(minutes=61))
        self.assertEqual(v.fee, 2 * 2000)               # 61 menit -> 2 jam
        self.s.gate_in("C 1", "Mobil", now=T0)
        v = self.s.gate_out("C 1", now=T0 + timedelta(hours=25))
        self.assertEqual(v.fee, 25 * 5000 + 1 * 20000)  # 25 jam + 1 malam

    def test_gate_out_then_reentry_allowed(self):
        self.s.gate_in("B 9", now=T0); self.s.gate_out("B 9", now=T0 + timedelta(hours=1))
        self.s.gate_in("B 9", now=T0 + timedelta(hours=2))   # tidak boleh error

    def test_double_gate_out_rejected(self):
        self.s.gate_in("B 9", now=T0); self.s.gate_out("B 9", now=T0)
        with self.assertRaises(NotFoundError):
            self.s.gate_out("B 9", now=T0)

    def test_undo_gate_in(self):
        self.s.gate_in("B 5", now=T0)
        self.s.undo()
        self.assertNotIn("B 5", self.s.active_plates)
        with self.assertRaises(NotFoundError):
            self.s.lookup("B 5")
        self.s.gate_in("B 5", now=T0)  # bisa masuk lagi

    def test_undo_gate_out(self):
        self.s.gate_in("B 7", now=T0)
        self.s.gate_out("B 7", now=T0 + timedelta(hours=3))
        self.s.undo()
        v = self.s.lookup("B 7")
        self.assertEqual(v.status, "In"); self.assertEqual(v.fee, 0)
        self.assertIsNone(v.exit_time); self.assertIn("B 7", self.s.active_plates)

    def test_undo_empty(self):
        with self.assertRaises(NothingToUndoError):
            self.s.undo()

    def test_sort_priority_is_stable(self):
        self.s.gate_in("R1", priority="Regular", now=T0)
        self.s.gate_in("V1", priority="VIP", now=T0 + timedelta(minutes=1))
        self.s.gate_in("R2", priority="Regular", now=T0 + timedelta(minutes=2))
        self.s.gate_in("V2", priority="VIP", now=T0 + timedelta(minutes=3))
        self.assertEqual([v.plate for v in self.s.sorted_by_priority()], ["V1", "V2", "R1", "R2"])

    def test_merge_sort_matches_builtin_and_stable(self):
        data = [(random.randint(0, 5), i) for i in range(500)]
        self.assertEqual(merge_sort(data, key=lambda x: x[0]), sorted(data, key=lambda x: x[0]))

    def test_linear_search(self):
        self.assertEqual(linear_search([3, 4, 5], lambda x: x, 5), 2)
        self.assertEqual(linear_search([3, 4, 5], lambda x: x, 9), -1)


if __name__ == "__main__":
    unittest.main()
