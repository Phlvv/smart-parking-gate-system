# Tabel hasil benchmark (dibangkitkan otomatis)

Berkas data: benchmark_raw_reza_s1.csv, benchmark_raw_reza_s2.csv, benchmark_raw_reza_s3.csv

Sesi: 3 (reza-s1, reza-s2, reza-s3). Rekaman pengukuran: 4620; rekaman pemanasan (dibuang): 462.

Format sel: rata-rata ± simpangan baku sampel (n pengulangan di kolom 'N'). Selisih = rata-rata pembanding / rata-rata terpilih (presisi penuh). CV = SD/mean. Error bar pada grafik = simpangan baku, bukan selang kepercayaan.


## duplicate / hit_first (us/op)

| n | N | list (mean ± SD) | set (mean ± SD) | selisih list/set | CV% list | CV% set |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 0,05663 ± 0,0404 | 0,05975 ± 0,0433 | 0,948x | 71,4 | 72,5 |
| 10.000 | 30 | 0,04245 ± 0,0255 | 0,04526 ± 0,0238 | 0,938x | 60,1 | 52,5 |
| 100.000 | 30 | 0,03697 ± 0,0203 | 0,03444 ± 0,0142 | 1,07x | 54,9 | 41,3 |
| 1.000.000 | 30 | 0,04462 ± 0,0248 | 0,03906 ± 0,0157 | 1,14x | 55,6 | 40,2 |

Median / min / maks per metode ada di benchmark_stats.csv.


## duplicate / hit_last (us/op)

| n | N | list (mean ± SD) | set (mean ± SD) | selisih list/set | CV% list | CV% set |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 28,03 ± 31,4 | 0,08119 ± 0,0606 | 345,000x | 112 | 74,7 |
| 10.000 | 30 | 176,5 ± 20,7 | 0,04279 ± 0,0225 | 4.124,00x | 11,7 | 52,5 |
| 100.000 | 30 | 1.732 ± 56,2 | 0,04210 ± 0,0204 | 41.135,0x | 3,24 | 48,4 |
| 1.000.000 | 30 | 17.482 ± 564 | 0,03589 ± 0,0138 | 487.074x | 3,22 | 38,5 |

Median / min / maks per metode ada di benchmark_stats.csv.


## duplicate / hit_middle (us/op)

| n | N | list (mean ± SD) | set (mean ± SD) | selisih list/set | CV% list | CV% set |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 10,01 ± 3,60 | 0,1217 ± 0,359 | 82,0000x | 36,0 | 295 |
| 10.000 | 30 | 85,34 ± 11,1 | 0,03782 ± 0,0174 | 2.256,00x | 13,0 | 45,9 |
| 100.000 | 30 | 818,2 ± 55,1 | 0,03268 ± 0,00801 | 25.036,0x | 6,73 | 24,5 |
| 1.000.000 | 30 | 8.618 ± 428 | 0,03680 ± 0,0129 | 234.180x | 4,97 | 35,2 |

Median / min / maks per metode ada di benchmark_stats.csv.


## duplicate / miss (us/op)

| n | N | list (mean ± SD) | set (mean ± SD) | selisih list/set | CV% list | CV% set |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 23,52 ± 8,29 | 0,07041 ± 0,0407 | 334,000x | 35,2 | 57,7 |
| 10.000 | 30 | 143,1 ± 25,8 | 0,03961 ± 0,0201 | 3.612,00x | 18,0 | 50,8 |
| 100.000 | 30 | 1.344 ± 83,0 | 0,03839 ± 0,0209 | 35.006,0x | 6,18 | 54,5 |
| 1.000.000 | 30 | 13.309 ± 354 | 0,04026 ± 0,0162 | 330.583x | 2,66 | 40,2 |

Median / min / maks per metode ada di benchmark_stats.csv.


## duplicate / mixed_50hit_50miss (us/op)

| n | N | list (mean ± SD) | set (mean ± SD) | selisih list/set | CV% list | CV% set |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 17,16 ± 6,57 | 0,07939 ± 0,0412 | 216,000x | 38,3 | 51,9 |
| 10.000 | 30 | 112,5 ± 25,2 | 0,07863 ± 0,0610 | 1.431,00x | 22,4 | 77,6 |
| 100.000 | 30 | 1.056 ± 41,6 | 0,09623 ± 0,0226 | 10.971,0x | 3,94 | 23,5 |
| 1.000.000 | 30 | 10.875 ± 206 | 0,1166 ± 0,0100 | 93.302,0x | 1,90 | 8,59 |

Median / min / maks per metode ada di benchmark_stats.csv.


## lookup / hit_last (us/op)

| n | N | linear_py (mean ± SD) | list_index_native (mean ± SD) | hash (mean ± SD) | selisih linear_py/hash | selisih list_index_native/hash | CV% linear_py | CV% list_index_native | CV% hash |
|---|---|---|---|---|---|---|---|---|---|
| 1.000 | 30 | 191,4 ± 188 | 26,80 ± 13,1 | 0,1020 ± 0,0502 | 1.877,00x | 263,000x | 98,0 | 48,9 | 49,2 |
| 10.000 | 30 | 1.377 ± 581 | 184,8 ± 35,1 | 0,06427 ± 0,0378 | 21.421,0x | 2.876,00x | 42,2 | 19,0 | 58,8 |
| 100.000 | 30 | 9.627 ± 709 | 1.703 ± 133 | 0,05434 ± 0,0189 | 177.155x | 31.339,0x | 7,36 | 7,79 | 34,8 |
| 1.000.000 | 30 | 95.760 ± 6.887 | 16.695 ± 494 | 0,05458 ± 0,00958 | 1.754.470x | 305.878x | 7,19 | 2,96 | 17,6 |

Median / min / maks per metode ada di benchmark_stats.csv.


## lookup / hit_random (us/op)

| n | N | linear_py (mean ± SD) | list_index_native (mean ± SD) | hash (mean ± SD) | selisih linear_py/hash | selisih list_index_native/hash | CV% linear_py | CV% list_index_native | CV% hash |
|---|---|---|---|---|---|---|---|---|---|
| 1.000 | 30 | 80,52 ± 42,9 | 10,60 ± 3,52 | 0,09677 ± 0,0522 | 832,000x | 110,000x | 53,2 | 33,2 | 54,0 |
| 10.000 | 30 | 604,3 ± 196 | 85,14 ± 17,3 | 0,1144 ± 0,0460 | 5.280,00x | 744,000x | 32,4 | 20,3 | 40,2 |
| 100.000 | 30 | 5.829 ± 1.817 | 807,8 ± 103 | 0,3163 ± 0,0655 | 18.431,0x | 2.554,00x | 31,2 | 12,7 | 20,7 |
| 1.000.000 | 30 | 47.383 ± 4.033 | 8.471 ± 387 | 0,4507 ± 0,0648 | 105.132x | 18.795,0x | 8,51 | 4,57 | 14,4 |

Median / min / maks per metode ada di benchmark_stats.csv.


## lookup / miss (us/op)

| n | N | linear_py (mean ± SD) | list_index_native (mean ± SD) | hash (mean ± SD) | selisih linear_py/hash | selisih list_index_native/hash | CV% linear_py | CV% list_index_native | CV% hash |
|---|---|---|---|---|---|---|---|---|---|
| 1.000 | 30 | 111,9 ± 43,8 | 14,38 ± 4,21 | 0,07579 ± 0,0435 | 1.476,00x | 190,000x | 39,2 | 29,2 | 57,3 |
| 10.000 | 30 | 939,2 ± 105 | 159,0 ± 11,9 | 0,05316 ± 0,0106 | 17.668,0x | 2.991,00x | 11,2 | 7,47 | 19,9 |
| 100.000 | 30 | 9.535 ± 1.516 | 1.452 ± 204 | 0,05551 ± 0,0195 | 171.771x | 26.162,0x | 15,9 | 14,0 | 35,2 |
| 1.000.000 | 30 | 89.865 ± 3.738 | 13.217 ± 282 | 0,05442 ± 0,00772 | 1.651.471x | 242.887x | 4,16 | 2,14 | 14,2 |

Median / min / maks per metode ada di benchmark_stats.csv.


## index_build / build (ms/run)

| n | N | dict_build (mean ± SD) | set_build (mean ± SD) | CV% dict_build | CV% set_build |
|---|---|---|---|---|---|
| 1.000 | 30 | 0,1127 ± 0,0453 | 0,05894 ± 0,0233 | 40,2 | 39,6 |
| 10.000 | 30 | 1,108 ± 0,427 | 0,6888 ± 0,116 | 38,5 | 16,8 |
| 100.000 | 30 | 15,35 ± 2,66 | 7,730 ± 0,962 | 17,3 | 12,4 |
| 1.000.000 | 30 | 227,4 ± 10,8 | 103,5 ± 4,03 | 4,74 | 3,89 |

Median / min / maks per metode ada di benchmark_stats.csv.


## queue / drain (us/op)

| n | N | list_pop0 (mean ± SD) | deque_popleft (mean ± SD) | selisih list_pop0/deque_popleft | CV% list_pop0 | CV% deque_popleft |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 0,1824 ± 0,0882 | 0,1071 ± 0,0615 | 1,70x | 48,3 | 57,4 |
| 10.000 | 30 | 1,463 ± 0,127 | 0,09508 ± 0,0516 | 15,0000x | 8,66 | 54,3 |
| 100.000 | 30 | 23,13 ± 2,30 | 0,09969 ± 0,0525 | 232,000x | 9,95 | 52,7 |
| 1.000.000 | 30 | 758,7 ± 24,1 | 0,09210 ± 0,0421 | 8.238,00x | 3,17 | 45,8 |

Median / min / maks per metode ada di benchmark_stats.csv.


## queue / steady (us/op)

| n | N | list_pop0 (mean ± SD) | deque_popleft (mean ± SD) | selisih list_pop0/deque_popleft | CV% list_pop0 | CV% deque_popleft |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 0,2754 ± 0,120 | 0,1538 ± 0,0835 | 1,79x | 43,5 | 54,3 |
| 10.000 | 30 | 1,619 ± 0,237 | 0,1152 ± 0,0314 | 14,0000x | 14,7 | 27,3 |
| 100.000 | 30 | 22,68 ± 0,881 | 0,1229 ± 0,0468 | 185,000x | 3,88 | 38,1 |
| 1.000.000 | 30 | 750,4 ± 13,6 | 0,1276 ± 0,0510 | 5.879,00x | 1,82 | 40,0 |

Median / min / maks per metode ada di benchmark_stats.csv.


## sort / many_duplicates (ms/run)

| n | N | merge_sort (mean ± SD) | timsort (mean ± SD) | selisih merge_sort/timsort | CV% merge_sort | CV% timsort |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 3,068 ± 0,444 | 0,1014 ± 0,00532 | 30,0000x | 14,5 | 5,24 |
| 10.000 | 30 | 38,39 ± 0,954 | 1,028 ± 0,0310 | 37,0000x | 2,49 | 3,02 |
| 100.000 | 30 | 471,1 ± 13,1 | 10,86 ± 0,225 | 43,0000x | 2,79 | 2,07 |

Median / min / maks per metode ada di benchmark_stats.csv.


## sort / random (ms/run)

| n | N | merge_sort (mean ± SD) | timsort (mean ± SD) | selisih merge_sort/timsort | CV% merge_sort | CV% timsort |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 3,117 ± 0,443 | 0,1026 ± 0,00401 | 30,0000x | 14,2 | 3,91 |
| 10.000 | 30 | 38,63 ± 0,805 | 1,276 ± 0,0755 | 30,0000x | 2,08 | 5,92 |
| 100.000 | 30 | 491,7 ± 11,9 | 17,78 ± 0,803 | 28,0000x | 2,42 | 4,51 |

Median / min / maks per metode ada di benchmark_stats.csv.


## sort / reversed (ms/run)

| n | N | merge_sort (mean ± SD) | timsort (mean ± SD) | selisih merge_sort/timsort | CV% merge_sort | CV% timsort |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 2,316 ± 0,669 | 0,01155 ± 0,00202 | 200,000x | 28,9 | 17,5 |
| 10.000 | 30 | 26,34 ± 0,869 | 0,07760 ± 0,00243 | 339,000x | 3,30 | 3,13 |
| 100.000 | 30 | 325,7 ± 8,28 | 1,566 ± 0,422 | 208,000x | 2,54 | 26,9 |

Median / min / maks per metode ada di benchmark_stats.csv.


## sort / sorted (ms/run)

| n | N | merge_sort (mean ± SD) | timsort (mean ± SD) | selisih merge_sort/timsort | CV% merge_sort | CV% timsort |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 2,220 ± 0,389 | 0,01149 ± 0,00428 | 193,000x | 17,5 | 37,3 |
| 10.000 | 30 | 25,97 ± 1,45 | 0,07364 ± 0,00533 | 353,000x | 5,60 | 7,24 |
| 100.000 | 30 | 326,1 ± 14,1 | 1,569 ± 0,433 | 208,000x | 4,33 | 27,6 |

Median / min / maks per metode ada di benchmark_stats.csv.


## sort / vehicle_equal_keys (ms/run)

| n | N | merge_sort (mean ± SD) | timsort (mean ± SD) | selisih merge_sort/timsort | CV% merge_sort | CV% timsort |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 2,798 ± 0,574 | 0,1222 ± 0,00768 | 23,0000x | 20,5 | 6,28 |
| 10.000 | 30 | 33,70 ± 2,53 | 1,155 ± 0,323 | 29,0000x | 7,52 | 28,0 |
| 100.000 | 30 | 403,3 ± 5,86 | 11,69 ± 0,246 | 35,0000x | 1,45 | 2,11 |

Median / min / maks per metode ada di benchmark_stats.csv.


## sort / vehicle_two_stage (ms/run)

| n | N | merge_sort (mean ± SD) | timsort (mean ± SD) | selisih merge_sort/timsort | CV% merge_sort | CV% timsort |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 5,781 ± 0,333 | 0,3101 ± 0,0449 | 19,0000x | 5,76 | 14,5 |
| 10.000 | 30 | 76,66 ± 8,60 | 3,260 ± 0,108 | 24,0000x | 11,2 | 3,30 |
| 100.000 | 30 | 959,0 ± 29,2 | 46,79 ± 5,51 | 20,0000x | 3,05 | 11,8 |

Median / min / maks per metode ada di benchmark_stats.csv.


## endtoend / duplicate_reject (us/op)

| n | N | naive_list (mean ± SD) | optimized (mean ± SD) | selisih naive_list/optimized | CV% naive_list | CV% optimized |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 8,109 ± 0,856 | 1,080 ± 0,257 | 7,51x | 10,6 | 23,8 |
| 10.000 | 30 | 77,76 ± 1,15 | 1,136 ± 0,255 | 68,0000x | 1,47 | 22,4 |
| 100.000 | 30 | 867,3 ± 33,5 | 1,315 ± 0,165 | 659,000x | 3,87 | 12,5 |

Median / min / maks per metode ada di benchmark_stats.csv.


## endtoend / gate_in_new (us/op)

| n | N | naive_list (mean ± SD) | optimized (mean ± SD) | selisih naive_list/optimized | CV% naive_list | CV% optimized |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 16,88 ± 0,535 | 2,004 ± 0,303 | 8,42x | 3,17 | 15,1 |
| 10.000 | 30 | 123,6 ± 1,73 | 2,281 ± 0,545 | 54,0000x | 1,40 | 23,9 |
| 100.000 | 30 | 1.344 ± 58,6 | 3,763 ± 0,599 | 357,000x | 4,36 | 15,9 |

Median / min / maks per metode ada di benchmark_stats.csv.


## endtoend / lookup_hit (us/op)

| n | N | naive_list (mean ± SD) | optimized (mean ± SD) | selisih naive_list/optimized | CV% naive_list | CV% optimized |
|---|---|---|---|---|---|---|
| 1.000 | 30 | 27,34 ± 5,44 | 0,5087 ± 0,195 | 54,0000x | 19,9 | 38,3 |
| 10.000 | 30 | 268,0 ± 43,9 | 0,8053 ± 0,119 | 333,000x | 16,4 | 14,8 |
| 100.000 | 30 | 2.651 ± 116 | 1,194 ± 0,121 | 2.220,00x | 4,39 | 10,1 |

Median / min / maks per metode ada di benchmark_stats.csv.


## Titik impas pembangunan indeks (q* = B / (L - H))

| n | B dict (ms) | L linear (µs/kueri) | H hash (µs/kueri) | q* (kueri) |
|---|---|---|---|---|
| 1.000 | 0,1127 | 80,52 | 0,09677 | 1,40 |
| 10.000 | 1,108 | 604,3 | 0,1144 | 1,83 |
| 100.000 | 15,35 | 5.829 | 0,3163 | 2,63 |
| 1.000.000 | 227,4 | 47.383 | 0,4507 | 4,80 |

## Ukuran kontainer (byte, tanpa objek elemen)

| n | list | set | dict | deque | set / list |
|---|---|---|---|---|---|
| 1.000 | 8.856 | 32.984 | 26.032 | 8.680 | 3,7x |
| 10.000 | 85.176 | 524.504 | 207.616 | 83.128 | 6,2x |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | 825.496 | 5,2x |
| 1.000.000 | 8.448.728 | 33.554.648 | 30.758.320 | 8.250.760 | 4,0x |
