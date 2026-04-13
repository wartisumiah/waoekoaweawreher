# README — Bulk FFmpeg Menu V2

Bulk FFmpeg Menu V2 adalah script Python berbasis menu untuk memproses **banyak video sekaligus** dalam satu folder menggunakan **FFmpeg**.

Script ini cocok untuk workflow seperti:

* mengubah video portrait menjadi landscape dengan background blur
* membuat output portrait dengan padding hitam atau blur
* crop fill ke portrait atau landscape
* menambahkan text
* menambahkan watermark
* burn-in subtitle
* fade in / fade out
* rename output otomatis
* proses subfolder
* gabung semua video dalam folder
* menambahkan intro / outro

---

## Fitur Utama

Script ini mendukung menu berikut:

1. Portrait + padding blur
2. Portrait + padding hitam
3. Landscape + padding blur
4. Landscape + padding hitam
5. Crop fill portrait
6. Crop fill landscape
7. Custom size + blur
8. Custom size + non-blur
9. Gabung semua video dalam folder
10. Tambah intro/outro ke satu video

Fitur tambahan yang bisa diaktifkan saat proses:

* scan subfolder
* filter extension tertentu
* filter nama file
* add text
* ambil text dari CSV
* add watermark PNG
* subtitle burn-in
* fade in / fade out
* rename output dengan tanggal
* prefix / suffix nama output

---

## Requirement

Sebelum menjalankan script, pastikan berikut sudah terpasang:

### 1. Python

Disarankan Python 3.9 atau lebih baru.

Cek versi:

```bash
python --version
```

atau:

```bash
python3 --version
```

### 2. FFmpeg dan FFprobe

Script ini membutuhkan:

* `ffmpeg`
* `ffprobe`

Cek apakah sudah terpasang:

```bash
ffmpeg -version
ffprobe -version
```

Kalau command di atas tidak dikenali, berarti FFmpeg belum ada di PATH.

---

## Struktur Folder yang Disarankan

Contoh struktur project:

```text
project/
+-- bulk_ffmpeg_menu_v2.py
+-- README_bulk_ffmpeg_menu_v2.md
+-- input/
¦   +-- video1.mp4
¦   +-- video2.mov
¦   +-- video3.mkv
¦   +-- subfolder/
¦       +-- video4.mp4
+-- output/
+-- subtitle/
¦   +-- video1.srt
¦   +-- video2.srt
¦   +-- video3.ass
+-- watermark.png
+-- text.csv
```

Penjelasan:

* `bulk_ffmpeg_menu_v2.py` ? script utama
* `input/` ? semua video sumber
* `output/` ? hasil render
* `subtitle/` ? subtitle eksternal jika memakai mode subtitle dari folder
* `watermark.png` ? logo / watermark transparan
* `text.csv` ? daftar text per file atau random text

---

## Format File yang Didukung

### Video input

Script default mendukung extension berikut:

* `.mp4`
* `.mov`
* `.mkv`
* `.avi`
* `.webm`
* `.m4v`

### Subtitle

Script bisa mendeteksi:

* `.srt`
* `.ass`
* `.vtt`

### Watermark

Disarankan pakai:

* `.png`

Agar transparansi watermark tetap bagus.

---

## Cara Menjalankan

Masuk ke folder project, lalu jalankan:

```bash
python bulk_ffmpeg_menu_v2.py
```

Kalau sistem memakai `python3`:

```bash
python3 bulk_ffmpeg_menu_v2.py
```

Setelah dijalankan, akan muncul menu interaktif di terminal.

---

## Penjelasan Tiap Menu

## 1. Portrait + padding blur

Output menjadi **1080x1920**.

Cocok untuk:

* Shorts
* Reels
* TikTok
* konten portrait dengan background blur

Video utama tetap utuh, lalu area kosong diisi background blur dari video yang sama.

---

## 2. Portrait + padding hitam

Output menjadi **1080x1920**.

Mirip menu 1, tapi area kosong diisi background hitam, bukan blur.

Cocok kalau ingin hasil lebih sederhana dan render lebih ringan.

---

## 3. Landscape + padding blur

Output menjadi **1920x1080**.

Ini cocok untuk mengubah video portrait ke format YouTube / landscape dengan background blur di samping.

---

## 4. Landscape + padding hitam

Output menjadi **1920x1080**.

Mirip menu 3, tapi padding menggunakan warna hitam.

---

## 5. Crop fill portrait

Output menjadi **1080x1920**.

Video akan di-zoom dan di-crop agar memenuhi frame portrait penuh.

Cocok kalau ingin layar full tanpa padding.

---

## 6. Crop fill landscape

Output menjadi **1920x1080**.

Video akan di-zoom dan di-crop agar penuh 16:9.

---

## 7. Custom size + blur

Kamu bisa isi sendiri ukuran output, misalnya:

* `1280x720`
* `1080x1350`
* `2048x1152`
* `1080x1080`

Background memakai blur.

---

## 8. Custom size + non-blur

Sama seperti menu 7, tapi background hitam.

---

## 9. Gabung semua video dalam folder

Menu ini akan menggabungkan seluruh video dalam satu folder menjadi satu file.

Catatan penting:

* paling aman jika semua video punya codec, resolusi, fps, dan audio yang seragam
* menu ini memakai concat mode `copy`
* kalau format video berbeda jauh, penggabungan bisa gagal

Kalau nanti kamu ingin versi yang otomatis re-encode sebelum merge, script bisa dikembangkan lagi.

---

## 10. Tambah intro/outro ke satu video

Menu ini digunakan untuk:

* menambahkan intro di awal
* menambahkan outro di akhir
* atau keduanya

Contoh:

* `intro.mp4 + main.mp4 + outro.mp4`

---

## Opsi Tambahan Saat Proses

## 1. Scan subfolder juga

Kalau diaktifkan:

* script akan membaca semua video di dalam subfolder

Kalau dimatikan:

* script hanya membaca file di folder input level atas

---

## 2. Filter extension tertentu

Contoh input:

```text
mp4,mov,mkv
```

Maka hanya file dengan extension itu yang diproses.

---

## 3. Filter nama file

Contoh:

```text
promo
```

Maka hanya file yang namanya mengandung kata `promo` yang diproses.

Contoh file yang lolos:

* `promo_01.mp4`
* `video_promo_diskon.mov`

---

## 4. Add text

Script bisa menambahkan text ke video.

Yang bisa diatur:

* isi text
* ukuran text
* warna text
* posisi X
* posisi Y
* box background text
* warna box

Contoh posisi:

```text
X = (w-text_w)/2
Y = h-100
```

Artinya text berada di tengah bawah.

---

## 5. Add text dari CSV

Kalau opsi CSV diaktifkan, script akan membaca file CSV.

Format yang disarankan:

```csv
filename,text
video1.mp4,Promo Besar Hari Ini
video2.mp4,Diskon 50 Persen
video3.mp4,Stok Terbatas
```

Kolom yang dikenali:

* `filename`
* `file`
* `name`
* `text`
* `caption`
* `title`

Perilaku:

* kalau nama file cocok, text akan dipakai sesuai mapping
* kalau tidak cocok tapi ada isi text lain di CSV, script bisa mengambil text random dari pool

---

## 6. Watermark

Script mendukung watermark berupa PNG.

Yang bisa diatur:

* path file watermark
* ukuran watermark berdasarkan persen lebar output
* posisi watermark

Posisi yang didukung:

* `top-left`
* `top-right`
* `bottom-left`
* `bottom-right`
* `center`

Contoh:

* output lebar 1920
* watermark 12%
* maka lebar watermark akan dihitung otomatis dari lebar output

---

## 7. Subtitle burn-in

Subtitle bisa ditanam langsung ke video.

Ada dua mode:

### Mode 1 — auto same name

Script akan mencari subtitle dengan nama file yang sama.

Contoh:

```text
input/video1.mp4
input/video1.srt
```

Maka `video1.srt` otomatis dipakai.

### Mode 2 — subtitle dari folder khusus

Contoh:

```text
input/video1.mp4
subtitle/video1.srt
```

Maka script akan mencari subtitle di folder `subtitle/`.

Format subtitle yang didukung:

* `.srt`
* `.ass`
* `.vtt`

---

## 8. Fade in / fade out

Bisa menambahkan transisi di awal dan akhir video.

Contoh:

* fade in = `0.5` detik
* fade out = `0.5` detik

Efek diterapkan ke video, dan audio juga ikut difade jika ada.

---

## 9. Rename output dengan tanggal

Kalau diaktifkan, nama output akan ditambah tanggal.

Contoh hasil:

```text
20250813_video1_processed.mp4
```

Atau kalau memakai prefix:

```text
promo_20250813_video1_processed.mp4
```

---

## 10. Prefix dan suffix nama output

Contoh:

* prefix = `promo`
* suffix = `ig`

Hasil output bisa menjadi:

```text
promo_20250813_video1_ig.mp4
```

---

## Contoh Workflow

## Workflow A — Semua video portrait jadi landscape blur

Struktur:

```text
input/
+-- a.mp4
+-- b.mp4
+-- c.mp4
```

Langkah:

1. jalankan script
2. pilih menu `3`
3. pilih folder input `./input`
4. pilih output `./output`
5. blur aktif
6. tanpa subtitle, tanpa watermark

Hasil:

```text
output/
+-- 20250813_a_processed.mp4
+-- 20250813_b_processed.mp4
+-- 20250813_c_processed.mp4
```

---

## Workflow B — Semua video tambah watermark dan text

Langkah:

1. pilih menu sesuai format output, misalnya `3`
2. aktifkan text
3. isi caption
4. aktifkan watermark
5. arahkan ke `./watermark.png`

Hasil: semua video diproses dengan layout sama.

---

## Workflow C — Text berbeda tiap video dari CSV

Struktur:

```text
input/
+-- produk1.mp4
+-- produk2.mp4
+-- produk3.mp4

text.csv
```

Isi `text.csv`:

```csv
filename,text
produk1.mp4,Promo Produk 1
produk2.mp4,Promo Produk 2
produk3.mp4,Promo Produk 3
```

Saat proses:

* aktifkan text
* pilih mode CSV
* arahkan ke `text.csv`

---

## Workflow D — Subtitle otomatis dari nama file yang sama

Struktur:

```text
input/
+-- video1.mp4
+-- video1.srt
+-- video2.mp4
+-- video2.srt
```

Saat proses:

* aktifkan subtitle burn-in
* pilih mode auto same name

---

## Workflow E — Scan subfolder

Struktur:

```text
input/
+-- batch1/
¦   +-- a1.mp4
¦   +-- a2.mp4
+-- batch2/
    +-- b1.mp4
    +-- b2.mp4
```

Saat proses:

* aktifkan `scan subfolder = yes`

Semua file akan ikut diproses.

---

## Cara Membuat Watermark PNG

Disarankan:

* background transparan
* format PNG
* ukuran logo cukup besar agar tetap tajam saat diskalakan

Contoh nama file:

```text
watermark.png
```

---

## Tips Kualitas Render

### CRF

Nilai umum:

* `18` = kualitas tinggi, file lebih besar
* `20` = seimbang
* `23` = file lebih kecil

### Preset

Nilai umum:

* `fast` = cepat dan cukup bagus
* `medium` = lebih lambat, kompresi lebih efisien
* `veryfast` = lebih cepat, file bisa lebih besar

Rekomendasi umum:

* `CRF 20`
* `preset fast`

---

## Tips Agar Proses Aman

Sebelum batch besar:

* tes 1–2 video dulu
* pastikan watermark dan subtitle terbaca
* cek output size sesuai target
* cek posisi text agar tidak kepotong

---

## Troubleshooting

## 1. FFmpeg tidak ditemukan

Gejala:

* script langsung keluar
* muncul pesan FFmpeg / FFprobe tidak ditemukan

Solusi:

* install FFmpeg
* pastikan `ffmpeg` dan `ffprobe` ada di PATH

---

## 2. Watermark tidak muncul

Cek:

* file `watermark.png` benar-benar ada
* path watermark benar
* file PNG tidak rusak
* posisi watermark tidak di luar frame

---

## 3. Subtitle tidak terbaca

Cek:

* nama subtitle sama persis dengan video
* extension subtitle benar
* path subtitle folder benar
* file subtitle tidak kosong

---

## 4. Merge semua video gagal

Kemungkinan penyebab:

* codec berbeda
* fps berbeda
* audio stream tidak konsisten

Solusi cepat:

* samakan dulu format semua video sebelum merge
* atau buat versi script merge dengan re-encode

---

## 5. Text error karena karakter khusus

Karena FFmpeg `drawtext` sensitif terhadap beberapa karakter, hindari dulu karakter terlalu kompleks saat testing awal.

Contoh yang aman:

* huruf biasa
* angka
* spasi
* titik
* dash

Kalau ada karakter khusus dan ingin penanganan lebih ketat, script bisa disempurnakan lagi.

---

## 6. Render lambat

Solusi:

* pakai `preset veryfast` atau `fast`
* naikkan CRF sedikit, misalnya dari `18` ke `20` atau `21`
* matikan blur kalau tidak diperlukan
* matikan subtitle burn-in kalau tidak diperlukan

---

## FAQ

## Apakah semua video di folder input otomatis diproses?

Ya. Semua file video yang cocok dengan extension filter akan diproses otomatis.

---

## Apakah file di subfolder juga ikut?

Ya, kalau opsi `scan subfolder` diaktifkan.

---

## Apakah file non-video ikut diproses?

Tidak.

---

## Apakah audio ikut dibawa?

Ya. Kalau video punya audio, audio ikut dibawa.

---

## Apakah watermark harus PNG?

Paling disarankan PNG, terutama kalau butuh transparansi.

---

## Apakah bisa pakai banyak format video campur?

Bisa untuk proses render biasa. Tapi untuk menu merge, hasil terbaik biasanya didapat kalau semua video punya spesifikasi yang mirip.

---

## Apakah script ini bisa untuk Windows?

Bisa, selama Python dan FFmpeg sudah terpasang dan bisa dipanggil dari terminal.

---

## Quick Start Paling Singkat

1. taruh semua video di folder `input/`
2. siapkan `watermark.png` kalau perlu
3. siapkan `subtitle/` atau subtitle satu nama dengan video kalau perlu
4. jalankan:

```bash
python bulk_ffmpeg_menu_v2.py
```

5. pilih menu output
6. isi folder input/output
7. aktifkan fitur tambahan kalau perlu
8. hasil akan masuk ke folder `output/`

---

## Saran Pengembangan Berikutnya

Kalau mau dibuat lebih lanjut, script ini masih bisa dikembangkan menjadi:

* skip file yang sudah pernah diproses
* multi-thread / parallel encode
* template preset siap pakai
* merge dengan re-encode otomatis
* intro/outro untuk batch semua video
* burn subtitle dengan styling lebih lengkap
* export log proses ke file `.txt`
* GUI desktop
* launcher `.bat` untuk Windows
* build `.exe`

---

## Penutup

README ini dibuat untuk membantu setup dan penggunaan awal Bulk FFmpeg Menu V2.

Kalau script mau dipakai serius untuk workflow harian, langkah terbaik berikutnya adalah membuat:

* preset tetap
* folder structure baku
* launcher khusus
* log hasil render

Dengan begitu proses batch akan jauh lebih cepat, rapi, dan minim salah input.
