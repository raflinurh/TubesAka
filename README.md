# Susunan Starting Lineup: Faktorial Iteratif vs Rekursif

Tugas Besar Analisis Kompleksitas Algoritma (AKA).

**Anggota kelompok**
- Rafli Nurhidayat -109082500152
- Muhamad Rafi Alfiansyah - 109082500191
- Fikri Luqman Muktabar - 109082500103

**Coba aplikasinya:** [tubesaka.raflinhd.xyz](https://tubesaka.raflinhd.xyz/)

## Deskripsi

Seorang pelatih punya skuad berisi **n pemain** dan harus memilih **11 pemain untuk 11 posisi berbeda**.
Ada berapa banyak susunan starting lineup yang mungkin? Karena posisi berpengaruh, jawabannya dihitung dengan permutasi:

```
P(n, 11) = n! / (n − 11)!
```

Tanda `!` berarti faktorial, misalnya 4! = 4 × 3 × 2 × 1 = 24. Contoh: Real Madrid punya 33 pemain,
jadi ada P(33, 11) = **7.725.366.544.896.000** susunan. Skuad yang kurang dari 11 pemain tidak bisa
membentuk lineup, jadi hasilnya 0.

Faktorial dihitung dengan dua cara, **iteratif** (perulangan) dan **rekursif** (fungsi yang memanggil
dirinya sendiri), lalu kecepatan keduanya dibandingkan.

| Aturan tugas | Isi |
|---|---|
| Algoritma | Faktorial (iteratif dan rekursif) |
| Kompleksitas teoretis | O(n) |
| Domain | Olahraga |
| Kasus | Menghitung banyaknya kemungkinan susunan starting lineup dari sejumlah kecil pemain skuad, dengan skala jumlah pemain bersumber dari FIFA/Football Players Stats Dataset |

## Dataset

- Sumber: [FIFA23 OFFICIAL DATASET / FIFA Player Stats Database](https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database) oleh BryanB di Kaggle, lisensi **CC0: Public Domain**.
- Edisi yang dipakai: **FIFA17**, berisi 17.560 pemain dari 632 klub. Ukuran skuad berkisar 18 sampai 33 pemain.
- Jumlah pemain tiap klub menjadi nilai n.

## Aplikasi web

Aplikasi dibuat dengan **HTML, CSS, dan JavaScript** tanpa framework, sehingga bisa berjalan di shared hosting biasa.
Tampilannya menyesuaikan layar laptop maupun HP.

Yang bisa dilakukan di aplikasi:

1. Pilih cara menghitung: Iteratif, Rekursif, atau Keduanya.
2. Pilih klub dari data FIFA (n = jumlah pemain klub itu), atau isi n sendiri dari 0 sampai 10.000.
3. Lihat jumlah susunan lineup dan berapa lama waktu hitungnya.
4. Bandingkan waktu hitung di banyak ukuran skuad sekaligus, atau pakai uji skala 1 sampai 10.000 pemain.
   Hasilnya tampil sebagai grafik dan tabel yang bisa diunduh sebagai CSV.
5. Lihat hasil uji acuan ("Hasil uji Python") dan contoh data pemain di bagian bawah halaman.

Pembagian kerja tiap bagian:

| Bagian | Tugas |
|---|---|
| `index.html` | Kerangka halaman: panel pengaturan, grafik, tabel, dan hasil uji acuan |
| `css/style.css` | Tampilan: tema merah-hitam, font, dan tata letak untuk laptop maupun HP |
| `js/algoritma.js` | Inti tugas: faktorial iteratif, faktorial rekursif, P(n, 11), dan pengukuran waktu |
| `js/app.js` | Membaca pilihan pengguna, menjalankan algoritma, lalu mengirim hasilnya ke grafik dan tabel |
| `js/grafik.js` | Menggambar grafik waktu hitung terhadap n |
| `js/tampilan.js` | Menampilkan hasil, tabel, dan unduhan CSV |
| `data/*.json` | Data klub dan pemain FIFA17, serta hasil uji acuan |

Waktu diukur langsung di perangkat pengunjung. Setiap titik diulang berkali-kali per putaran,
lalu diambil nilai tengah (median) dari 5 putaran. Angka ms bisa berbeda antarperangkat,
tetapi bentuk grafiknya tetap sama karena yang berbeda hanya faktor konstanta.

## Dua cara menghitung faktorial

Kedua cara ditulis sendiri di `web/js/algoritma.js`, tanpa fungsi faktorial bawaan.
Angka dihitung dengan `BigInt` agar n! tetap tepat walaupun sangat panjang.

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

## Hasil uji acuan

Angka di bawah diukur sekali di laptop pengembang lalu disimpan, sehingga tetap dan bisa dicek ulang.
Angka yang sama tampil di bagian bawah aplikasi, pada bagian "Hasil uji Python sampai n = 10.000". Rasio di bawah 1 berarti iteratif lebih cepat.

| Jumlah pemain (n) | Keterangan | Iteratif (ms) | Rekursif (ms) | Rasio iter/rek |
|---:|---|---:|---:|---:|
| 1 | kasus terbaik | 0,000329 | 0,000401 | 0,82 |
| 10 | kasus terbaik | 0,000402 | 0,000530 | 0,76 |
| 18 | skuad terkecil di FIFA17 | 0,003367 | 0,006759 | 0,50 |
| 33 | skuad terbesar di FIFA17 | 0,006317 | 0,012898 | 0,49 |
| 100 | uji skala | 0,030342 | 0,074664 | 0,41 |
| 1.000 | uji skala | 1,117301 | 1,633170 | 0,68 |
| 10.000 | kasus terburuk | 94,845467 | 114,319200 | 0,83 |

## Kesimpulan

1. Kedua cara menghasilkan jumlah susunan yang sama dengan jumlah perkalian yang sama.
   Waktunya naik sebanding dengan n, sesuai teori **Θ(n)**.
2. **Iteratif selalu lebih cepat.** Untuk n ≥ 18, waktu iteratif hanya 0,41 sampai 0,85 kali waktu rekursif.
   Penyebabnya, setiap langkah rekursif harus membuat pemanggilan fungsi baru dan menyimpannya di stack.
3. Untuk skuad nyata (18 sampai 33 pemain) keduanya selesai dalam beberapa mikrodetik.
   Pada kasus terburuk n = 10.000, iteratif butuh sekitar 95 ms dan rekursif sekitar 114 ms.
4. Pada n besar, waktu naik lebih cepat dari n karena angkanya sangat panjang (10.000! punya 35.660 digit),
   sehingga satu perkalian makin mahal. Jumlah perkaliannya sendiri tetap naik sebanding dengan n.
5. Rekursif punya batas memori stack. Bila stack browser habis pada n besar, aplikasi menandainya di tabel.
   Iteratif tidak punya batas ini.

## Isi repo

| Folder | Isi |
|---|---|
| `web/` | **Aplikasi utama**, yang dipasang di hosting |
| `src/`, `scripts/` | Pendukung: pengolahan dataset, uji waktu acuan, dan pembuatan data untuk web |
| `data/processed/` | Dataset FIFA17 yang sudah dibersihkan |
| `results/` | Hasil uji waktu acuan (CSV dan grafik) serta bahan poster |
| `tests/` | Pengujian kebenaran algoritma |
