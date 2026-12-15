
# Analisis Kompleksitas Algoritma: Merge Sort (Iteratif vs Rekursif)

Repositori ini berisi implementasi dan pengujian performa algoritma **Merge Sort** versi iteratif (bottom-up) dan rekursif (top-down) untuk Tugas Besar mata kuliah Analisis Kompleksitas Algoritma.

Studi kasus yang diangkat adalah pengurutan data pengiriman makanan (*Food Delivery Time*) berdasarkan waktu pengiriman, dengan kondisi lalu lintas (`Traffic_Level`) atau cuaca (`weather_description`) sebagai *tie-breaker* untuk melihat pola keterlambatan.

## Fitur Program

- Antarmuka CLI di terminal untuk memilih mode eksekusi secara langsung.
- Pilihan menjalankan Merge Sort Iteratif atau Rekursif secara terpisah pada ukuran input `n` tertentu.
- Menampilkan 5 order tercepat, 5 order paling lambat, serta ringkasan pola keterlambatan pada 10% order terlama.
- Mode benchmark untuk membandingkan *running time* iteratif vs rekursif pada berbagai ukuran input dalam bentuk tabel di terminal.
- Pilihan skenario pengujian: Average Case (acak), Best Case (sudah terurut), dan Worst Case (pola *interleaved* untuk memicu perbandingan maksimal).
- Visualisasi grafik perbandingan *running time* menggunakan Matplotlib dan Seaborn yang otomatis tersimpan sebagai file PNG.

## Struktur Proyek

```text
.
├── Food_Time new.csv   # Dataset Food Delivery Time (Kaggle)
├── algorithms.py       # Loader CSV, implementasi Merge Sort, benchmark, dan plotting
├── main.py             # Antarmuka CLI dan alur menu utama
├── pyproject.toml      # Konfigurasi proyek dan dependensi (uv)
└── README.md
```
