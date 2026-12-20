# Smart Parking & Gate System

Proyek UAS **Desain dan Analisis Algoritma (DAA, INF203)**, Program Studi Informatika, **Universitas Pembangunan Jaya**. Kelompok 7.

Sistem manajemen gerbang parkir gedung dan pusat perbelanjaan, dengan fokus pada pemilihan struktur data dan analisis empiris efisiensi algoritma. Ditulis dalam Python tanpa pustaka eksternal untuk bagian inti.

## Tim

- **Muhammad Reza Pahlevi**
- **Muhammad Amriza Fathah**
- **Dosen pengampu:** Riny Nurhajati, S.T., MTI.

## Ringkasan

- **Masalah:** transaksi gerbang parkir (pencarian tiket, validasi plat ganda, antrian, undo, pengurutan, tarif) melambat jika struktur data kurang tepat, terutama saat jumlah kendaraan bertambah.
- **Pendekatan:** setiap fitur dipetakan ke struktur data yang sesuai, dianalisis kompleksitasnya (Big-O), lalu diuji secara empiris terhadap pembandingnya.
- **Hasil utama:** pada n = 1.000.000, `set` sekitar 297.000 kali lebih cepat daripada `list` untuk cek duplikasi, tabel hash sekitar 1,34 juta kali lebih cepat daripada linear search, dan `deque.popleft()` sekitar 13.000 kali lebih cepat daripada `list.pop(0)`. Seluruh angka berasal dari 10 pengulangan pengukuran dan data mentahnya tersedia di repository ini.

## Latar Belakang dan Tujuan

Pada operasional gerbang parkir gedung maupun pusat perbelanjaan, setiap transaksi harus diproses dengan cepat, mulai dari pencatatan kendaraan masuk, validasi agar nomor plat tidak terdaftar ganda, pencarian tiket, pengelolaan antrian gerbang, perhitungan tarif, hingga pembatalan transaksi (*undo*) bila terjadi kesalahan input. Pemilihan struktur data yang kurang tepat menyebabkan waktu pemrosesan meningkat seiring bertambahnya volume kendaraan.

**Rumusan masalah:**
1. **RM1:** Struktur data dan algoritma apa yang paling sesuai untuk setiap fitur transaksi gerbang parkir?
2. **RM2:** Seberapa besar selisih waktu eksekusi struktur data terpilih dibandingkan pembandingnya pada ukuran data 1.000 hingga 1.000.000, dan apakah sejalan dengan analisis kompleksitas teoretis?
3. **RM3:** Apakah sistem berfungsi benar pada skenario utama (penolakan duplikasi, undo, pengurutan stabil, perhitungan tarif)?

## Struktur Data yang Dipakai

| Fitur | Struktur data | Pembanding yang diuji | Kompleksitas dan alasan pemilihan |
| :--- | :--- | :--- | :--- |
| Pencarian kendaraan | Tabel hash (`dict`) | Linear search | Akses langsung via kunci (Ticket ID atau indeks plat) O(1) rata-rata, dibanding penelusuran berurutan O(n). |
| Cek duplikasi plat | `set` | `list` | Pengecekan `in` pada `set` O(1) rata-rata, pada `list` O(n). |
| Antrian gerbang (FIFO) | `collections.deque` | `list.pop(0)` | `popleft()` O(1), sedangkan `list.pop(0)` menggeser seluruh elemen sisa sehingga O(n). |
| Pembatalan transaksi (undo) | Stack (`list`, LIFO) | - | Transaksi terakhir dibatalkan lebih dulu; push dan pop O(1), ruang O(k) untuk k aksi tersimpan. |
| Pengurutan stabil | Merge sort buatan sendiri | `sorted()` (Timsort) | O(n log n) dan stabil, sehingga urutan waktu masuk terjaga saat diurutkan menurut prioritas (VIP dan Regular). |
| Tarif parkir | Aritmetika waktu | - | O(1): jam dibulatkan ke atas (minimal 1 jam), ditambah tarif menginap per kelipatan 24 jam. |

## Struktur Proyek

```text
smart-parking-gate-system/
├── main.py                          # Antarmuka CLI interaktif dan skenario demo otomatis (menu 9)
├── benchmark.py                     # Skrip benchmark (10 pengulangan, rata-rata dan simpangan baku)
├── plot_benchmark.py                # Pembuat grafik hasil benchmark
├── benchmark_summary_reza.json      # Ringkasan statistik (rata-rata, simpangan baku, median, min, maks)
├── benchmark_raw_reza.json          # Data mentah tiap pengulangan + metadata perangkat
├── benchmark_raw_reza.csv           # Data mentah dalam format tabel
├── benchmark_chart_reza.png         # Grafik hasil benchmark
├── requirements.txt                 # matplotlib (hanya untuk grafik)
├── README.md
├── parking/
│   ├── __init__.py
│   ├── models.py                    # Entitas Vehicle dan aturan tarif
│   ├── algorithms.py                # Merge sort stabil dan linear search
│   └── system.py                    # Logika sistem (Gate In, Gate Out, Undo, sorting)
└── tests/
    └── test_system.py               # 12 uji unit
```

## Alur Kerja Sistem (`parking/system.py`)

Kelas `ParkingSystem` mengintegrasikan beberapa struktur data:

- **`vehicles` (`dict`)**: Ticket ID → data kendaraan (O(1)).
- **`plate_index` (`dict`)**: plat → Ticket ID terbaru, sehingga pencarian via plat juga O(1).
- **`active_plates` dan `active_tickets` (`set`)**: kendaraan dan tiket yang masih di area parkir, untuk validasi cepat.
- **`gate_in_queue` dan `gate_out_queue` (`deque`)**: antrian gerbang masuk dan keluar (FIFO).
- **`undo_stack` (`list`)**: riwayat aksi beserta *snapshot* kondisi sebelum perubahan.

Mekanisme fitur utama:
1. **Gate In:** menolak jika plat sudah ada di `active_plates`; jika tidak, membuat Ticket ID, menyimpan ke `dict` dan `set`, lalu mencatat aksi ke `undo_stack`.
2. **Gate Out:** mencari kendaraan (O(1)), menghitung tarif, mengubah status menjadi Out, menghapus dari himpunan aktif, dan menyimpan *snapshot* ke `undo_stack`.
3. **Undo:** mengambil aksi terakhir; pada Gate In entri kendaraan dihapus, pada Gate Out data dipulihkan dari *snapshot*.
4. **Pengurutan prioritas:** merge sort stabil dua tahap (waktu masuk, lalu prioritas), sehingga urutan kedatangan dalam kelompok yang sama tidak berubah.

## Pengujian dan Evaluasi

**Pengujian fungsional.** 12 uji unit (`tests/test_system.py`) mencakup penolakan plat duplikat, pencarian via Ticket ID dan plat, urutan FIFO, pembulatan tarif dan tarif menginap, masuk kembali setelah keluar, penolakan keluar ganda, undo Gate In dan Gate Out, undo pada stack kosong, kestabilan pengurutan, serta kesetaraan merge sort dengan `sorted()`.

**Benchmark.** Dataset bersifat sintetis (dibangkitkan program; seed acak 2026). Ukuran data n = 1.000; 10.000; 100.000; dan 1.000.000 (pengurutan sampai n = 100.000). Setiap pengukuran diulang **10 kali** setelah satu pengulangan pemanasan yang dibuang, dengan `gc.collect()` sebelum tiap pengukuran. Kasus terburuk dipakai untuk pembanding (elemen tidak ditemukan atau berada di posisi terakhir).

Lingkungan: Intel Core i5-8250U, RAM 16 GB, Windows 11 Pro, Python 3.14.7, satu sesi pengukuran (13 Desember 2026).

**Hasil pada n = 1.000.000** (rata-rata ± simpangan baku dari 10 pengulangan; µs per operasi):

| Perbandingan | Pembanding | Struktur data terpilih | Selisih |
| :--- | :--- | :--- | :--- |
| Cek duplikasi | `list`: 14.979,2 ± 2.363,5 | `set`: 0,050 ± 0,003 | ±297.000× |
| Pencarian | linear search: 100.948,3 ± 5.831,2 | tabel hash: 0,075 ± 0,016 | ±1,34 juta× |
| Dequeue | `list.pop(0)`: 773,0 ± 37,5 | `deque.popleft()`: 0,059 ± 0,026 | ±13.000× |
| Pengurutan (n = 100.000, ms) | merge sort: 552,2 ± 26,7 | Timsort `sorted()`: 18,61 ± 0,83 | ±30× |

**Hasil pada n = 1.000** (agar adil terhadap skala kecil):

| Perbandingan | Pembanding | Struktur data terpilih | Selisih |
| :--- | :--- | :--- | :--- |
| Cek duplikasi | `list`: 17,41 ± 3,02 | `set`: 0,052 ± 0,015 | ±330× |
| Pencarian | linear search: 88,81 ± 7,16 | tabel hash: 0,074 ± 0,008 | ±1.200× |
| Dequeue | `list.pop(0)`: 0,140 ± 0,046 | `deque.popleft()`: 0,046 ± 0,015 | ±3× |
| Pengurutan (ms) | merge sort: 3,99 ± 1,28 | Timsort `sorted()`: 0,104 ± 0,004 | ±38× |

**Interpretasi singkat.** Waktu `list`, linear search, dan `list.pop(0)` tumbuh mendekati linear terhadap n, sedangkan `set`, tabel hash, dan `deque` tetap datar pada kisaran 0,04 sampai 0,08 µs. Merge sort buatan sendiri tumbuh sesuai O(n log n) tetapi sekitar 30 hingga 38 kali lebih lambat daripada Timsort bawaan karena berjalan sebagai kode Python (dugaan ini tidak diuji lebih lanjut). Pada n ribuan, perbedaan per transaksi masih di bawah satu milidetik; keunggulan struktur terpilih menjadi bermakna pada puluhan ribu rekaman ke atas.

**Catatan variabilitas.** Simpangan baku besar pada operasi yang sangat cepat (misalnya `deque.popleft()` sekitar 0,05 µs per operasi), dan satu dari 10 pengulangan `list` pada n = 1.000.000 memakan 20.089 µs dibanding median 14.003 µs. Seluruh data mentah tersimpan agar dapat diperiksa.

## Cara Menjalankan dan Mereproduksi

Prasyarat: Python 3.9 atau lebih baru. `matplotlib` hanya dibutuhkan untuk grafik.

```bash
pip install -r requirements.txt        # opsional (untuk grafik)

python main.py                         # demo CLI (menu 9 = skenario otomatis)
python -m unittest discover -s tests -v  # 12 uji unit

# Benchmark penuh (sekitar 5 sampai 15 menit); ganti label, CPU, dan RAM sesuai perangkat Anda
python benchmark.py --label reza --cpu "Intel Core i5-8250U" --ram "16 GB"
python plot_benchmark.py --label reza

# Uji cepat (beberapa detik, n kecil)
python benchmark.py --quick --label test
```

Keluaran benchmark: `benchmark_summary_<label>.json`, `benchmark_raw_<label>.json`, `benchmark_raw_<label>.csv`, dan (dari `plot_benchmark.py`) `benchmark_chart_<label>.png`. Untuk hasil yang adil, colokkan charger, tutup aplikasi berat, dan jangan memakai komputer selama benchmark berjalan.

## Kompetensi yang Dikembangkan

- Perancangan struktur data dan pemetaan fitur ke algoritma yang sesuai.
- Analisis kompleksitas waktu dan ruang (Big-O) serta pembuktiannya secara empiris.
- Implementasi algoritma sendiri (merge sort stabil, linear search) sebagai pembanding.
- Pengujian unit dan perancangan eksperimen yang dapat direproduksi (pengulangan, simpangan baku, data mentah).
- Dokumentasi teknis dan penulisan ilmiah.

## Keterbatasan dan Pengembangan Lanjutan

- **Satu perangkat dan satu sesi pengukuran.** Nilai absolut dapat berbeda pada perangkat lain, meskipun pola pertumbuhannya diharapkan sama.
- **Dataset sintetis dan microbenchmark.** Pengujian mengisolasi operasi struktur data, bukan seluruh alur sistem dari ujung ke ujung.
- **Penyimpanan in-memory.** Data hilang saat program berhenti; belum terhubung ke basis data persisten.
- **Antrian tanpa prioritas.** Antrian gerbang murni FIFO (`deque`); pengelompokan VIP hanya pada pengurutan daftar. Untuk melayani VIP lebih dulu secara *real-time*, dapat dikembangkan dengan *heap* (*priority queue*).
- **Batas skala pengurutan.** Merge sort Python murni hanya diuji sampai n = 100.000 karena pada 1.000.000 waktunya tidak praktis untuk pengulangan.
- Tarif berupa nilai contoh, dan pengujian beban campuran (masuk, keluar, undo bersamaan) belum dilakukan.
