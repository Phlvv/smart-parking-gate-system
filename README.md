# Smart Parking & Gate System

Proyek UAS **Desain dan Analisis Algoritma (DAA, INF203)**, Program Studi Informatika, **Universitas Pembangunan Jaya**.

Sistem manajemen gerbang parkir gedung dan pusat perbelanjaan, dengan fokus pada pemilihan struktur data dan analisis empiris efisiensi algoritma. Ditulis dalam Python tanpa pustaka eksternal untuk bagian inti.

## Tim

- **Muhammad Reza Pahlevi**
- **Muhammad Amriza Fathah**
- **Dosen pengampu:** Riny Nurhajati, S.T., MTI.

## Latar Belakang & Tujuan

Pada operasional gerbang parkir gedung maupun pusat perbelanjaan, setiap transaksi harus diproses dengan cepat—mulai dari pencatatan kendaraan masuk, validasi agar nomor plat tidak terdaftar ganda, pencarian tiket, pengelolaan antrian gerbang, perhitungan tarif, hingga pembatalan transaksi (*undo*) bila terjadi kesalahan input. Pemilihan struktur data yang kurang tepat akan menyebabkan waktu pemrosesan meningkat tajam seiring bertambahnya volume kendaraan.

Proyek ini bertujuan untuk:
1. Menerapkan struktur data dan algoritma yang optimal pada setiap fitur inti sistem parkir.
2. Menganalisis kompleksitas waktu dan ruang secara teoretis menggunakan notasi Big-O.
3. Membuktikan perbedaan performa secara empiris melalui pengujian (*benchmark*) terhadap struktur data atau algoritma pembanding.

## Struktur Data yang Dipakai

| Fitur | Struktur Data | Pembanding yang Diuji | Kompleksitas & Alasan Pemilihan |
| :--- | :--- | :--- | :--- |
| Pencarian kendaraan | Tabel hash (`dict`) | Linear search | Akses langsung melalui kunci (*Ticket ID* maupun indeks plat) dalam $O(1)$ rata-rata, jauh lebih cepat dibanding penelusuran berurutan $O(n)$. |
| Cek duplikasi plat | `set` | `list` | Operasi pengecekan keanggotaan (`in`) berjalan dalam $O(1)$ rata-rata pada `set`, sedangkan pada `list` membutuhkan $O(n)$. |
| Antrian gerbang (FIFO) | `collections.deque` | `list.pop(0)` | Pengambilan elemen terdepan (`popleft()`) berjalan dalam $O(1)$, sementara `list.pop(0)` harus menggeser seluruh elemen tersisa sehingga memakan waktu $O(n)$. |
| Pembatalan transaksi (undo) | Stack (`list` LIFO) | — | Prinsip *Last-In, First-Out* memastikan transaksi terakhir adalah yang pertama dibatalkan dengan operasi *push* dan *pop* $O(1)$ serta kompleksitas ruang $O(k)$ untuk $k$ riwayat aksi. |
| Pengurutan stabil | Merge sort buatan sendiri | `sorted()` (Timsort) | Memiliki kompleksitas waktu $O(n \log n)$ dan bersifat stabil, sehingga urutan waktu masuk kendaraan tetap terjaga saat diurutkan berdasarkan prioritas (misalnya VIP dan reguler). |
| Tarif parkir | Aritmetika waktu | — | Perhitungan langsung dalam $O(1)$ berdasarkan pembulatan durasi jam ke atas (minimal 1 jam) serta komponen tarif menginap per kelipatan 24 jam. |

## Arsitektur & Struktur Proyek

```text
smart_parking/
├── main.py                  # Antarmuka CLI interaktif & simulasi demo otomatis
├── benchmark.py             # Skrip pengujian performa struktur data & algoritma
├── plot_benchmark.py        # Skrip pembuatan grafik perbandingan hasil benchmark
├── benchmark_results.json   # Hasil pengukuran benchmark dalam format JSON
├── benchmark_chart.png      # Visualisasi grafik hasil benchmark
├── requirements.txt         # Daftar pustaka opsional (untuk visualisasi grafik)
├── README.md                # Dokumentasi proyek
├── parking/
│   ├── __init__.py
│   ├── models.py            # Representasi objek data kendaraan dan tiket parkir
│   ├── algorithms.py        # Implementasi algoritma pengurutan (Merge Sort)
│   └── system.py            # Logika utama sistem parkir (Gate In, Gate Out, Undo, sorting, tarif)
└── tests/
    └── test_system.py       # Rangkaian pengujian unit (12 unit test)
```

## Alur Kerja Sistem (`parking/system.py`)

Kelas `ParkingSystem` mengintegrasikan beberapa struktur data untuk menjaga efisiensi operasi:
- **`vehicles` (`dict`)**: memetakan *Ticket ID* ke objek data kendaraan ($O(1)$).
- **`plate_index` (`dict`)**: memetakan nomor plat ke *Ticket ID* terbaru sehingga pencarian berdasarkan nomor plat juga berjalan dalam $O(1)$.
- **`active_plates` & `active_tickets` (`set`)**: mencatat kendaraan dan tiket yang masih berada di area parkir untuk validasi cepat ($O(1)$).
- **`gate_in_queue` & `gate_out_queue` (`deque`)**: mengelola antrian kendaraan pada gerbang masuk dan gerbang keluar secara FIFO ($O(1)$).
- **`undo_stack` (`list`)**: menyimpan riwayat aksi beserta *snapshot* keadaan sebelum perubahan untuk mendukung fitur pembatalan transaksi ($O(1)$).

Ringkasan mekanisme fitur utama:
1. **Gate In**: memeriksa apakah nomor plat sudah ada di `active_plates` (menolak jika duplikat), membuat *Ticket ID* baru, menyimpannya ke `dict` dan `set`, lalu mencatat aksi ke `undo_stack`.
2. **Gate Out**: mencari data kendaraan secara $O(1)$, menghitung tarif parkir, memperbarui status keluar, menghapus kendaraan dari himpunan aktif, dan menyimpan *snapshot* sebelum perubahan ke `undo_stack`.
3. **Undo**: mengambil aksi terakhir dari `undo_stack`; jika berupa *Gate In*, entri kendaraan dihapus, sedangkan jika berupa *Gate Out*, status dan data kendaraan dipulihkan dari *snapshot*.
4. **Pengurutan Prioritas**: menerapkan *merge sort* stabil dua tahap (urut berdasarkan waktu masuk, lalu urut berdasarkan kategori prioritas) sehingga urutan kedatangan dalam kelompok prioritas yang sama tidak berubah.

## Cara Menjalankan

1. **Instalasi dependensi (opsional, hanya dibutuhkan untuk membuat grafik):**
   ```bash
   pip install -r requirements.txt
   ```

2. **Menjalankan aplikasi utama, pengujian unit, dan benchmark:**
   ```bash
   python main.py                           # demo CLI (menu 9 = skenario otomatis)
   python -m unittest discover -s tests -v  # 12 uji unit
   python benchmark.py                      # benchmark (beberapa menit)
   python plot_benchmark.py                 # grafik hasil benchmark (butuh matplotlib)
   ```

## Hasil Singkat Benchmark ($n = 1.000.000$)

Pengukuran dilakukan pada perangkat **Intel Core i5-8250U, RAM 16 GB, Windows 11, Python 3.14**:

- **Cek duplikasi** dengan `set` sekitar **375.000 kali lebih cepat** daripada `list` ($0{,}06\,\mu\text{s}$ vs $22.371\,\mu\text{s}$).
- **Pencarian** dengan tabel hash sekitar **1,46 juta kali lebih cepat** daripada *linear search* ($0{,}07\,\mu\text{s}$ vs $103.503\,\mu\text{s}$).
- **`deque.popleft()`** sekitar **16.800 kali lebih cepat** daripada `list.pop(0)` ($0{,}05\,\mu\text{s}$ vs $805\,\mu\text{s}$).
- **Pengurutan ($n = 100.000$):** Timsort bawaan Python (`sorted()`) berjalan dalam $\approx 17{,}3\,\text{ms}$ dibanding implementasi *merge sort* murni Python ($\approx 500\,\text{ms}$) karena eksekusi berbasis C serta optimasi pola keterurutan bawaan, meskipun keduanya memiliki pertumbuhan asimtotik $O(n \log n)$.

Data lengkap hasil pengujian tersimpan di `benchmark_results.json` dan visualisasi grafiknya dapat dilihat pada `benchmark_chart.png`.

## Keterbatasan & Pengembangan Lanjutan

- **Penyimpanan sementara (*in-memory*):** seluruh data kendaraan dan riwayat transaksi tersimpan di memori selama program berjalan dan belum terhubung ke basis data persisten.
- **Prioritas pada antrian gerbang:** antrian gerbang masuk dan keluar saat ini menggunakan prinsip FIFO murni (`deque`), sedangkan pengelompokan VIP diterapkan pada daftar kendaraan melalui pengurutan stabil. Untuk mendahulukan layanan antrian VIP secara *real-time*, sistem dapat dikembangkan menggunakan struktur data *heap* (*priority queue*).
- **Batas skala uji pengurutan:** pengujian *merge sort* berbasis Python murni dibatasi hingga $n = 100.000$ karena waktu eksekusi pada $n = 1.000.000$ terlalu panjang untuk dijalankan secara berulang.
