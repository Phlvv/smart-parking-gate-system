"""Menjalankan seluruh uji unit dan menulis bukti eksekusi:
    tests_output/test_matrix.csv, test_matrix.md, test_execution_log.txt

Jalankan dari folder yang berisi main.py:
    python tests/report.py
"""
import csv
import io
import os
import platform
import subprocess
import sys
import unittest
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001
        return "(git tidak tersedia)"


def main():
    import matrix
    suite = unittest.defaultTestLoader.discover(HERE, pattern="test_*.py")
    buf = io.StringIO()
    res = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    recs = sorted(matrix.RECORDS, key=lambda r: r["id"])
    out = os.path.join(ROOT, "tests_output")
    os.makedirs(out, exist_ok=True)

    with open(os.path.join(out, "test_matrix.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "description", "input", "expected", "actual", "status"])
        w.writeheader(); w.writerows(recs)

    with open(os.path.join(out, "test_matrix.md"), "w", encoding="utf-8") as f:
        f.write("| ID | Deskripsi | Input | Expected | Actual | Status |\n|---|---|---|---|---|---|\n")
        for r in recs:
            cells = [str(r[k]).replace("|", "\\|") for k in ("id", "description", "input", "expected", "actual", "status")]
            f.write("| " + " | ".join(cells) + " |\n")

    passed = sum(r["status"] == "PASS" for r in recs)
    header = [
        f"Waktu eksekusi : {datetime.now().isoformat(timespec='seconds')}",
        f"Python         : {platform.python_version()} ({platform.python_implementation()})",
        f"Sistem operasi : {platform.platform()}",
        f"Git commit     : {git('rev-parse', 'HEAD')}",
        f"Git status     : {'bersih (kode dan data benchmark)' if not git('status', '--porcelain', '--', '.', ':(exclude)tests_output', ':(exclude)analysis') else 'ADA PERUBAHAN BELUM DI-COMMIT'}",
        f"Metode uji     : {res.testsRun} (unittest)",
        f"Kasus matriks  : {len(recs)} (lulus {passed}, gagal {len(recs) - passed})",
        "-" * 70,
    ]
    with open(os.path.join(out, "test_execution_log.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(header) + "\n" + buf.getvalue())
    print("\n".join(header))
    print(buf.getvalue().splitlines()[-1] if buf.getvalue() else "")
    print(f"Bukti tersimpan di: {out}")
    sys.exit(0 if res.wasSuccessful() and passed == len(recs) else 1)


if __name__ == "__main__":
    main()
