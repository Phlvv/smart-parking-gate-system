# Catatan pembaruan v3 (menanggapi review revisi JITUS, 14 Desember 2026)

Perubahan kode:
- Tarif: kebijakan malam berdasarkan durasi AKTUAL (floor(detik/86400)); jam = max(1, ceil(detik/3600)); durasi negatif ditolak (ValueError); Gate Out dengan waktu keluar sebelum masuk tidak mengubah state.
- ParkingSystem: validasi plat kosong/jenis/prioritas pada gate_in; EmptyQueueError untuk antrian kosong; active_vehicles() berurutan menurut penerbitan tiket (pengurutan stabil deterministik); check_invariants() untuk memeriksa konsistensi dict tiket, indeks plat, set aktif, status, dan ID.
- Cakupan Undo didokumentasikan: hanya state transaksi di memori; tidak memulihkan antrian; ID tiket tidak dipakai ulang.
- Uji: matriks 58 kasus (ID, input, expected, actual, status) + pembuat bukti eksekusi (tests/report.py).
- Benchmark v3 (benchmark.py): varian hit/miss/campuran, target acak, steady-state antrian, distribusi data pengurutan, objek dengan kunci identik, biaya membangun indeks, ukuran memori, end-to-end vs sistem berbasis list, urutan metode diacak, pemanasan disimpan terpisah, CSV lengkap.
- analyze_benchmark.py: menghasilkan ulang semua tabel (mean, SD sampel, median, min, maks, CV, speedup presisi penuh, titik impas) dan grafik dari CSV mentah.
