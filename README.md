# Smart Parking & Gate System

Proyek UAS Desain dan Analisis Algoritma (DAA, INF203), Program Studi Informatika, Universitas Pembangunan Jaya.

Sistem manajemen gerbang parkir gedung dan pusat perbelanjaan, dengan fokus pada pemilihan struktur data dan analisis empiris efisiensi algoritma. Ditulis dalam Python tanpa pustaka eksternal untuk bagian inti.

## Tim

- Muhammad Reza Pahlevi
- Muhammad Amriza Fathah
- Dosen pengampu: Riny Nurhajati, S.T., MTI.

## Struktur data yang dipakai

| Fitur | Struktur data | Pembanding yang diuji |
|---|---|---|
| Pencarian kendaraan | Tabel hash (`dict`) | Linear search |
| Cek duplikasi plat | `set` | `list` |
| Antrian gerbang (FIFO) | `collections.deque` | `list.pop(0)` |
| Pembatalan transaksi (undo) | Stack (LIFO) | - |
| Pengurutan stabil | Merge sort buatan sendiri | `sorted()` (Timsort) |
| Tarif parkir | Aritmetika waktu | - |

## Cara menjalankan

```
python main.py                           # demo CLI (menu 9 = skenario otomatis)
python -m unittest discover -s tests -v  # 12 uji unit
python benchmark.py                      # benchmark (beberapa menit)
python plot_benchmark.py                 # grafik hasil benchmark (butuh matplotlib)
```

## Hasil singkat benchmark (n = 1.000.000)

Pengukuran pada Intel Core i5-8250U, RAM 16 GB, Windows 11, Python 3.14.

- Cek duplikasi dengan `set` sekitar 375.000 kali lebih cepat daripada `list`.
- Pencarian dengan tabel hash sekitar 1,46 juta kali lebih cepat daripada linear search.
- `deque.popleft()` sekitar 16.800 kali lebih cepat daripada `list.pop(0)`.

Data lengkap ada di `benchmark_results.json` dan grafiknya di `benchmark_chart.png`.

y

