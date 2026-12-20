"""Pencatat matriks uji: setiap pemeriksaan disimpan sebagai (ID, deskripsi, input, expected, actual, status)."""
import unittest

RECORDS = []


def outcome(fn):
    """Jalankan fn; kembalikan 'OK' atau nama kelas galat yang dilempar."""
    try:
        fn()
        return "OK"
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


class MatrixCase(unittest.TestCase):
    def check(self, case_id, description, inp, expected, actual):
        ok = expected == actual
        RECORDS.append({"id": case_id, "description": description, "input": inp,
                        "expected": repr(expected), "actual": repr(actual), "status": "PASS" if ok else "FAIL"})
        self.assertEqual(actual, expected, f"{case_id}: {description}")
