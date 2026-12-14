# Susunan Starting Lineup: Faktorial Iteratif vs Rekursif

Tugas Besar Analisis Kompleksitas Algoritma (AKA).

**Anggota kelompok**
- [Nama - NIM]
- [Nama - NIM]
- [Nama - NIM]

**Aplikasi Streamlit Cloud:** [placeholder: link aplikasi]

## Studi kasus

| Aturan | Isi |
|---|---|
| Algoritma | Faktorial (iteratif dan rekursif) |
| Kompleksitas teoretis | O(n) |
| Domain | Olahraga |
| Kasus | Menghitung banyaknya kemungkinan susunan starting lineup dari sejumlah kecil pemain skuad, dengan skala jumlah pemain bersumber dari FIFA/Football Players Stats Dataset |

Sebuah klub memiliki skuad berisi **n pemain** dan harus menurunkan **11 pemain pada 11 posisi berbeda**.
Banyaknya susunan starting lineup adalah permutasi

```
P(n, 11) = n! / (n − 11)!
```

Nilai n diambil dari ukuran skuad tiap klub di dataset. Pada FIFA17 ukuran skuad berkisar 18–33 pemain
(632 klub). Contoh: Real Madrid (33 pemain) punya P(33, 11) = 7.725.366.544.896.000 susunan.
Skuad dengan kurang dari 11 pemain tidak bisa membentuk lineup (P = 0).

## Dataset

- Sumber: [FIFA23 OFFICIAL DATASET / FIFA Player Stats Database](https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database) oleh BryanB (Kaggle).
- Lisensi: **CC0: Public Domain**.
- Edisi yang dipakai di repo ini: **FIFA17** (`FIFA17_official_data.csv`, 17.560 baris, 63 kolom).
  Edisi lain (FIFA18–FIFA23) otomatis terbaca jika file mentahnya ditaruh di `data/raw/` lalu preprocessing dijalankan ulang.
- File mentah tidak di-commit (`data/raw/` di-ignore). Hasil cleaning ada di `data/processed/players_fifa17.csv`.

Cleaning (`src/preprocess.py`):
- mengambil kolom Name, Age, Nationality, Club, Position, Overall, Potential, Value, Wage;
- mengubah Value/Wage seperti `€83M`, `€525K`, `€0` menjadi angka euro (float);
- membuang tag HTML di kolom Position (`<span class="pos pos25">ST` → `ST`);
- membuang baris dengan Name/Overall/Potential kosong dan duplikat ID.

FIFA17: 17.560 baris sebelum, 17.560 sesudah (tidak ada baris kosong maupun duplikat ID).
Pemain tanpa klub (243 orang) tidak dihitung dalam ukuran skuad.

## Algoritma

Kedua faktorial ditulis manual di `src/algorithms.py` (tanpa fungsi faktorial bawaan) dan mengembalikan
`(nilai, jumlah_perkalian)`.

**Iteratif**
```
hasil ← 1
for i ← 2 to n do
    hasil ← hasil × i
return hasil
```
T(n) = Σ_{i=2..n} 1 = n − 1 perkalian → **Θ(n)** waktu, **O(1)** ruang tambahan.

**Rekursif**
```
function FAKTORIAL(n)
    if n ≤ 1 then return 1
    return n × FAKTORIAL(n − 1)
```
T(n) = T(n − 1) + c, T(1) = c → T(n) = cn → **Θ(n)** waktu. Kedalaman rekursi n → **O(n)** ruang stack.

**Starting lineup:** P(n, 11) memanggil faktorial dua kali (n! dan (n − 11)!), total (n − 1) + (n − 12)
perkalian untuk n ≥ 12 → tetap **Θ(n)**.

**Kasus terbaik dan terburuk:** untuk satu nilai n, faktorial selalu melakukan perkalian yang sama banyak,
tidak bergantung isi atau urutan data, jadi kasus terbaik = rata-rata = terburuk = **Θ(n)** untuk kedua versi.
Di seluruh rentang input: kasus terbaik n < 11 (langsung 0, tanpa perkalian, **Θ(1)**); n = 11 butuh 10 perkalian;
kasus terburuk yang diuji n = 10.000 (19.987 perkalian, rekursi sedalam 10.000).

## Instalasi dan menjalankan

Python 3.10+. Versi paket dikunci di `requirements.txt`, sama dengan yang dipakai saat pengembangan: pandas 2.3.3, matplotlib 3.10.9,
streamlit 1.65.0, pytest 9.2.0, kaggle 1.7.4.5.

```bash
pip install -r requirements.txt

# (opsional) unduh dataset mentah; butuh ~/.kaggle/kaggle.json
kaggle datasets download -d bryanb/fifa-player-stats-database -p data/raw --unzip

python src/preprocess.py          # cleaning semua edisi yang ada di data/raw/
streamlit run app.py              # aplikasi web
pytest                            # unit test
python scripts/run_benchmark.py   # benchmark + grafik ke results/
```

## Aplikasi

Tampilan dashboard dua kolom bergaya merah-hitam: panel Pengaturan di kiri, hasil di kanan.
Tema ada di `.streamlit/config.toml`, CSS dan potongan HTML di `src/tampilan.py`.

1. Halaman utama: judul, info dataset (edisi, jumlah pemain, jumlah klub), penjelasan rumus, preview data.
2. Pilihan algoritma lewat tombol satu kata: Iteratif, Rekursif, atau Keduanya (terang saat dipilih, redup saat tidak).
3. Input: pilih klub (n = ukuran skuad) atau isi n manual (0–10.000); mode benchmark untuk set ukuran skuad dataset atau uji skala 1–10.000.
4. Jumlah susunan P(n, 11) pada pita merah, waktu hitung pada n terbesar, dan tabel running time yang bisa diunduh sebagai CSV.
5. Grafik SVG waktu hitung terhadap jumlah pemain. Garis digambar dari kiri ke kanan sambil dibawa motor balap; motor hilang di garis akhir, dan animasi dimatikan bila sistem meminta gerak dikurangi. Grafik dilengkapi garis acuan O(n) dan pilihan "Tampilan pola pertumbuhan" (kedua sumbu berlipat 10, 100, 1000, sehingga pola O(n) terlihat sebagai garis lurus).

## Benchmark

`scripts/run_benchmark.py` mengukur P(n, 11) dengan `time.perf_counter()`. Satu panggilan hanya butuh
mikrodetik, jadi setiap titik diulang 2000× (n ≤ 100), 200× (n ≤ 1000), 20× (n ≤ 2000), 5× (n ≤ 5000), atau 3× (n = 10.000)
per putaran, 5 putaran, lalu diambil median waktu per panggilan. Pengukuran berjalan di thread dengan stack 64 MB
agar rekursi sedalam 10.000 aman. `python scripts/run_benchmark.py --set scale` hanya mengukur satu set.

- `results/benchmark_squad.csv`: semua ukuran skuad unik di FIFA17 (n = 18–33).
- `results/benchmark_scale.csv`: uji skala n = 1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000 (kasus terbaik n < 11 sampai kasus terburuk n = 10000).

![Waktu hitung untuk ukuran skuad di data FIFA](results/runtime_squad.png)
![Waktu hitung uji skala 1 sampai 10000 pemain](results/runtime_scale.png)
![Waktu hitung uji skala, sumbu berlipat](results/runtime_scale_loglog.png)

Ringkasan hasil dan analisisnya ada di [`results/poster_content.md`](results/poster_content.md).

## Versi web untuk shared hosting

Streamlit butuh proses Python yang terus berjalan dan WebSocket, jadi tidak bisa dipasang di shared hosting.
Folder `web/` berisi versi statis (HTML + CSS + JavaScript) dengan tampilan dan fitur yang sama:

- Faktorial iteratif dan rekursif ditulis ulang di `web/js/algoritma.js` memakai BigInt, dengan logika yang
  sama seperti `src/algorithms.py`. Running time diukur langsung di browser pengunjung (`performance.now`,
  median 5 putaran; tiap putaran minimal 5 ms karena timer browser sengaja dibuat kasar).
- Bila rekursi lebih dalam dari stack browser, waktunya ditandai "Stack habis" (bukti biaya ruang O(n) rekursi).
  Sudah dicoba di Chrome, Edge 159, dan Firefox 162: uji skala 1–10.000 berhasil semua, termasuk rekursi n = 10.000.
- Data skuad FIFA dan hasil uji Python ada di `web/data/fifa17.json`, dibuat oleh `python scripts/export_web.py`.

Cara upload: salin isi folder `web/` (`index.html`, `css/`, `js/`, `data/`) ke `public_html` atau subfolder-nya
lewat File Manager cPanel atau FTP. `web/tests/` dan `web/package.json` hanya untuk pengujian dan boleh tidak ikut.
Membuka `index.html` langsung dari disk (`file://`) tidak bisa karena browser memblokir modul JavaScript;
untuk mencoba di komputer sendiri jalankan `python -m http.server` di dalam folder `web/`.

Tes JavaScript: `node --test web/tests/*.test.mjs` (Node 18+).

## Struktur

```
app.py                  aplikasi Streamlit
src/tampilan.py         CSS dan potongan HTML tampilan Streamlit
web/                    versi statis untuk shared hosting (HTML, CSS, JS, data JSON)
src/algorithms.py       faktorial iteratif & rekursif, P(n, 11)
src/benchmark.py        pengukuran running time + grafik
src/preprocess.py       cleaning dataset
scripts/run_benchmark.py
scripts/export_web.py   ekspor data + hasil benchmark ke web/data/
scripts/inspect_raw.py  inspeksi file mentah
data/processed/         dataset hasil cleaning
results/                CSV benchmark, grafik PNG, konten poster
tests/                  unit test (pytest)
```
