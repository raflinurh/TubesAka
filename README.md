# Susunan Starting Lineup: Faktorial Iteratif vs Rekursif

Tugas Besar Analisis Kompleksitas Algoritma (AKA).

**Anggota kelompok**
- Rafli Nurhidayat -109082500152
- Muhamad Rafi Alfiansyah - 109082500191
- Fikri Luqman Muktabar - 109082500103

**Coba aplikasinya:** [link versi web di hosting](https://tubesaka.raflinhd.xyz/)

## Isi proyek ini

Seorang pelatih punya skuad berisi **n pemain** dan harus memilih **11 pemain untuk 11 posisi berbeda**.
Ada berapa banyak susunan starting lineup yang mungkin? Jawabannya dihitung dengan rumus permutasi:

```
P(n, 11) = n! / (n − 11)!
```

Tanda `!` berarti faktorial, misalnya 4! = 4 × 3 × 2 × 1 = 24. Contoh: Real Madrid punya 33 pemain,
jadi ada P(33, 11) = **7.725.366.544.896.000** susunan. Skuad yang kurang dari 11 pemain tidak bisa
membentuk lineup, jadi hasilnya 0.

Faktorial di sini dihitung dengan dua cara, **iteratif** (perulangan) dan **rekursif** (fungsi yang memanggil
dirinya sendiri), lalu kecepatan keduanya dibandingkan.

| Aturan tugas | Isi |
|---|---|
| Algoritma | Faktorial (iteratif dan rekursif) |
| Kompleksitas teoretis | O(n) |
| Domain | Olahraga |
| Kasus | Menghitung banyaknya kemungkinan susunan starting lineup dari sejumlah kecil pemain skuad, dengan skala jumlah pemain bersumber dari FIFA/Football Players Stats Dataset |

## Aplikasi web

Aplikasi utama ada di folder `web/`. Isinya hanya HTML, CSS, JavaScript, dan data JSON, jadi bisa dipasang
di shared hosting biasa tanpa PHP atau database. Tampilannya menyesuaikan layar laptop maupun HP.

Yang bisa dilakukan di aplikasi:

1. Pilih cara menghitung: Iteratif, Rekursif, atau Keduanya.
2. Pilih klub dari data FIFA (n = jumlah pemain klub itu), atau isi n sendiri dari 0 sampai 10.000.
3. Lihat jumlah susunan lineup dan berapa lama waktu hitungnya.
4. Bandingkan waktu hitung di banyak ukuran skuad sekaligus, atau pakai uji skala 1 sampai 10.000 pemain.
   Hasilnya tampil sebagai grafik (garisnya digambar oleh motor balap) dan tabel yang bisa diunduh sebagai CSV.
5. Lihat hasil uji Python (angka resmi untuk laporan) di bagian bawah halaman.

Waktu di aplikasi web diukur langsung di browser pengunjung, jadi angkanya bisa berbeda dari hasil uji Python.
Untuk laporan dan poster, pakai angka hasil uji Python di bagian [Hasil uji](#hasil-uji).

### Memasang di shared hosting (cPanel)

1. Buka File Manager di cPanel, atau sambungkan lewat FTP.
2. Salin isi folder `web/` (`index.html`, `.htaccess`, `css/`, `js/`, `data/`) ke `public_html` atau ke salah satu subfolder-nya.
   Folder `web/tests/` dan file `web/package.json` hanya untuk pengujian dan tidak perlu di-upload.
   File `.htaccess` tersembunyi; di File Manager aktifkan "Show Hidden Files" untuk melihatnya.
   File ini membuat browser selalu memeriksa versi terbaru, jadi perubahan langsung terlihat setelah file diganti.
   Untuk memastikannya aktif, buka halaman, tekan F12, buka tab Network, lalu muat ulang dan klik `app.js`:
   di Response Headers harus ada `cache-control: no-cache`. Kalau tidak ada (hosting tidak membaca `.htaccess`),
   naikkan angka `?v=` di `index.html`, `js/app.js`, dan `js/tampilan.js` setiap kali mengubah CSS atau JS.
3. Buka alamat domainnya di browser.

Sudah dicoba di Chrome, Edge, dan Firefox, termasuk saat dibuka dari subfolder.
Font diambil dari Google Fonts; tanpa internet halaman tetap jalan dengan font cadangan.

### Mencoba di komputer sendiri

File `index.html` tidak bisa dibuka langsung dengan klik dua kali, karena browser memblokir file JavaScript
yang dibuka dari disk. Jalankan server kecil dulu:

```bash
cd web
python -m http.server 8000
```

Lalu buka http://localhost:8000.

## Dataset

- Sumber: [FIFA23 OFFICIAL DATASET / FIFA Player Stats Database](https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database) oleh BryanB di Kaggle, lisensi **CC0: Public Domain**.
- Edisi yang dipakai: **FIFA17**, berisi 17.560 pemain dari 632 klub. Ukuran skuad berkisar 18 sampai 33 pemain.
- Pemain tanpa klub (243 orang) tidak dihitung dalam ukuran skuad.
- File mentah tidak disimpan di repo. Data yang sudah dibersihkan ada di `data/processed/players_fifa17.csv`.

Pembersihan data (`src/preprocess.py`):
- mengambil kolom Name, Age, Nationality, Club, Position, Overall, Potential, Value, Wage;
- mengubah nilai uang seperti `€83M` atau `€525K` menjadi angka;
- membuang kode HTML di kolom Position (`<span class="pos pos25">ST` menjadi `ST`);
- membuang baris yang datanya kosong atau ID-nya ganda. Pada FIFA17 tidak ada baris yang terbuang.

## Dua cara menghitung faktorial

Kedua cara ditulis sendiri di `src/algorithms.py`, tanpa fungsi faktorial bawaan Python.

**Iteratif**: kalikan angka satu per satu dengan perulangan.
```
hasil ← 1
for i ← 2 to n do
    hasil ← hasil × i
return hasil
```
Butuh n − 1 perkalian, jadi waktunya **Θ(n)**. Memori tambahannya tetap kecil, **O(1)**.

**Rekursif**: n! = n × (n − 1)!, sampai tersisa 1.
```
function FAKTORIAL(n)
    if n ≤ 1 then return 1
    return n × FAKTORIAL(n − 1)
```
Dari T(n) = T(n − 1) + c didapat T(n) = cn, jadi waktunya juga **Θ(n)**.
Bedanya, setiap panggilan disimpan di stack sampai n tingkat, sehingga butuh memori **O(n)**.

**Starting lineup**: P(n, 11) menghitung dua faktorial, n! dan (n − 11)!.
Totalnya (n − 1) + (n − 12) perkalian untuk n ≥ 12, tetap **Θ(n)**.

### Kasus terbaik dan terburuk

Untuk satu nilai n, faktorial selalu melakukan jumlah perkalian yang sama, apa pun isi datanya.
Jadi kasus terbaik, rata-rata, dan terburuk sama-sama **Θ(n)** untuk kedua cara. Yang membedakan hanya besar n:

- **Kasus terbaik:** skuad kurang dari 11 pemain. Hasilnya langsung 0 tanpa perkalian, **Θ(1)**.
- n = 11 butuh 10 perkalian.
- **Kasus terburuk yang diuji:** n = 10.000, butuh 19.987 perkalian dan rekursi sedalam 10.000 tingkat.

## Hasil uji

Diukur dengan Python 3.10 (`time.perf_counter`). Setiap titik diulang ribuan kali per putaran, diambil nilai tengah
dari 5 putaran, lalu dibagi menjadi waktu untuk satu kali hitung. Rasio di bawah 1 berarti iteratif lebih cepat.

| Jumlah pemain (n) | Keterangan | Iteratif (ms) | Rekursif (ms) | Rasio iter/rek |
|---:|---|---:|---:|---:|
| 1 | kasus terbaik | 0,000329 | 0,000401 | 0,82 |
| 10 | kasus terbaik | 0,000402 | 0,000530 | 0,76 |
| 18 | skuad terkecil di FIFA17 | 0,003367 | 0,006759 | 0,50 |
| 33 | skuad terbesar di FIFA17 | 0,006317 | 0,012898 | 0,49 |
| 100 | uji skala | 0,030342 | 0,074664 | 0,41 |
| 1.000 | uji skala | 1,117301 | 1,633170 | 0,68 |
| 10.000 | kasus terburuk | 94,845467 | 114,319200 | 0,83 |

Data lengkap ada di `results/benchmark_squad.csv` (semua ukuran skuad 18 sampai 33) dan
`results/benchmark_scale.csv` (n = 1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000).

![Waktu hitung untuk ukuran skuad di data FIFA](results/runtime_squad.png)
![Waktu hitung uji skala 1 sampai 10000 pemain](results/runtime_scale.png)
![Waktu hitung uji skala, sumbu berlipat](results/runtime_scale_loglog.png)

Pembahasan lengkapnya ada di [`results/poster_content.md`](results/poster_content.md).

## Kesimpulan

1. Kedua cara menghasilkan jumlah susunan yang sama dengan jumlah perkalian yang sama.
   Waktunya naik sebanding dengan n, sesuai teori **Θ(n)**.
2. **Iteratif selalu lebih cepat.** Untuk n ≥ 18, waktu iteratif hanya 0,41 sampai 0,85 kali waktu rekursif.
   Penyebabnya, setiap langkah rekursif harus membuat pemanggilan fungsi baru dan menyimpannya di stack.
3. Untuk skuad nyata (18 sampai 33 pemain) keduanya selesai dalam beberapa mikrodetik.
   Pada kasus terburuk n = 10.000, iteratif butuh sekitar 95 ms dan rekursif sekitar 114 ms.
4. Pada n besar, waktu naik lebih cepat dari n karena angkanya sangat panjang (10.000! punya 35.660 digit),
   sehingga satu perkalian makin mahal. Jumlah perkaliannya sendiri tetap naik sebanding dengan n.
5. Rekursif punya batas memori: Python bawaannya hanya mengizinkan rekursi sekitar 1.000 tingkat.
   Agar n = 10.000 bisa dihitung, batas itu dinaikkan dan perhitungan dijalankan di thread dengan stack 64 MB.
   Iteratif tidak punya batas ini.

## Versi Streamlit (dijalankan di komputer sendiri)

Selain versi web, ada versi Streamlit (`app.py`) dengan tampilan dan fitur yang sama.
Versi ini butuh Python yang terus berjalan, jadi tidak bisa dipasang di shared hosting.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Butuh Python 3.10 atau lebih baru. Versi paket dikunci di `requirements.txt`: pandas 2.3.3, matplotlib 3.10.9,
streamlit 1.65.0, pytest 9.2.0, kaggle 1.7.4.5.

## Untuk pengembang

```bash
# (opsional) unduh dataset mentah; butuh ~/.kaggle/kaggle.json
kaggle datasets download -d bryanb/fifa-player-stats-database -p data/raw --unzip

python src/preprocess.py           # bersihkan semua edisi yang ada di data/raw/
python scripts/run_benchmark.py    # ukur waktu, simpan CSV dan grafik ke results/ (--set squad|scale|all)
python scripts/export_web.py       # salin data dan hasil uji ke web/data/
pytest                             # tes Python
node --test web/tests/*.test.mjs   # tes JavaScript (Node 18+)
```

Edisi FIFA lain (FIFA18 sampai FIFA23) ikut terbaca jika file mentahnya ditaruh di `data/raw/` lalu
`src/preprocess.py` dijalankan ulang.

Struktur folder:

```
web/                    aplikasi web untuk hosting (HTML, CSS, JS, data JSON)
app.py                  versi Streamlit
src/algorithms.py       faktorial iteratif & rekursif, P(n, 11)
src/benchmark.py        pengukuran waktu hitung + grafik
src/preprocess.py       pembersihan dataset
src/tampilan.py         tampilan versi Streamlit
scripts/run_benchmark.py
scripts/export_web.py   ekspor data + hasil uji ke web/data/
scripts/inspect_raw.py  memeriksa file mentah
data/processed/         dataset yang sudah dibersihkan
results/                CSV hasil uji, grafik PNG, isi poster
tests/                  tes Python (pytest)
```
