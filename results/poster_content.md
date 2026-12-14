# Konten Poster

Semua angka diambil dari `results/benchmark_squad.csv` dan `results/benchmark_scale.csv`
(dataset FIFA17, Python 3.10.6, Windows 11). Waktu = median waktu satu panggilan P(n, 11).

---

## Judul

**Berapa Banyak Susunan Starting Lineup? Analisis Faktorial Iteratif vs Rekursif pada Data Skuad FIFA**

[Nama - NIM] · [Nama - NIM] · [Nama - NIM]

---

## Deskripsi Studi Kasus

Seorang pelatih harus menurunkan 11 pemain pada 11 posisi berbeda dari skuad berisi n pemain.
Banyaknya susunan starting lineup yang mungkin adalah permutasi

**P(n, 11) = n! / (n − 11)!**

Ukuran skuad n diambil dari FIFA/Football Players Stats Dataset (Kaggle, edisi FIFA17: 17.560 pemain, 632 klub).
Skuad di dataset berisi 18 sampai 33 pemain (median 28).

| Klub | n | P(n, 11) |
|---|---:|---:|
| Gefle IF (salah satu skuad terkecil) | 18 | 1.270.312.243.200 |
| skuad median | 28 | 857.180.548.224.000 |
| Real Madrid (salah satu skuad terbesar) | 33 | 7.725.366.544.896.000 |

Inti perhitungannya adalah **faktorial**, yang kami implementasikan dengan dua cara lalu dibandingkan.

---

## Algoritma Iteratif

```
FAKTORIAL-ITERATIF(n)
    hasil ← 1
    for i ← 2 to n do
        hasil ← hasil × i
    return hasil
```

- Perkalian dijalankan untuk i = 2..n: T(n) = n − 1 → **Θ(n)**
- Ruang tambahan **O(1)**

## Algoritma Rekursif

```
FAKTORIAL-REKURSIF(n)
    if n ≤ 1 then return 1
    return n × FAKTORIAL-REKURSIF(n − 1)
```

- Rekurens T(n) = T(n − 1) + c, T(1) = c → T(n) = cn → **Θ(n)**
- Kedalaman rekursi n → ruang stack **O(n)**

P(n, 11) memanggil faktorial dua kali: (n − 1) + (n − 12) perkalian → tetap **Θ(n)**.
Jumlah perkalian kedua versi selalu sama (terverifikasi di benchmark), sehingga selisih waktu murni berasal dari cara eksekusinya.

## Kasus Terbaik dan Terburuk

- Untuk satu nilai n, faktorial selalu melakukan perkalian yang sama banyak, tidak bergantung isi atau urutan data.
  Jadi kasus terbaik, rata-rata, dan terburuk sama-sama **Θ(n)**, baik iteratif maupun rekursif.
- Di seluruh rentang input yang diuji (n = 1 sampai 10.000):
  - **Kasus terbaik: n < 11.** Skuad tidak bisa membentuk lineup, hasil langsung 0 tanpa perkalian → **Θ(1)** (diuji pada n = 1 dan n = 10).
  - **n = 11:** 11! / 0! → 10 perkalian.
  - **Kasus terburuk yang diuji: n = 10.000.** 9.999 + 9.988 = **19.987 perkalian**, dan versi rekursif bertumpuk sedalam 10.000 pemanggilan.

---

## Tabel Ringkas Hasil

| n | Sumber n | Perkalian | Iteratif (ms) | Rekursif (ms) | Rasio iter/rek |
|---:|---|---:|---:|---:|---:|
| 18 | skuad terkecil | 23 | 0,003367 | 0,006759 | 0,50 |
| 28 | skuad median | 43 | 0,008077 | 0,012183 | 0,66 |
| 33 | skuad terbesar | 53 | 0,006317 | 0,012898 | 0,49 |
| 1 | uji skala (kasus terbaik) | 0 | 0,000329 | 0,000401 | 0,82 |
| 10 | uji skala (kasus terbaik) | 0 | 0,000402 | 0,000530 | 0,76 |
| 100 | uji skala | 187 | 0,030342 | 0,074664 | 0,41 |
| 1000 | uji skala | 1987 | 1,117301 | 1,633170 | 0,68 |
| 10000 | uji skala (kasus terburuk) | 19987 | 94,845467 | 114,319200 | 0,83 |

---

## Analisis Perbandingan

1. **Rentang skuad nyata (n = 18 → 33).** n naik 1,83× dan jumlah perkalian naik 2,30× (23 → 53).
   Dari ujung ke ujung, waktu iteratif naik 1,88× dan rekursif 1,91×, sejalan dengan kenaikan n dan konsisten dengan O(n).
   Di antara kedua ujung, grafiknya bergelombang (contoh: iteratif n = 28 tercatat 0,008077 ms, lebih lama dari n = 33 yang 0,006317 ms), karena satu panggilan hanya beberapa mikrodetik sehingga gangguan kecil dari sistem ikut terukur.
   Tren O(n) karena itu lebih jelas terlihat pada uji skala di bawah.

2. **Uji skala (n = 1 → 10.000).** Pada n = 1 dan 10 (kasus terbaik) waktunya hanya sekitar 0,0003–0,0005 ms karena tidak ada faktorial yang dihitung.
   Dari n = 100 ke 1000, n naik 10×, tetapi waktu iteratif naik 36,8× dan rekursif 21,9×. Dari n = 1000 ke 10.000, waktu iteratif naik 84,9× dan rekursif 70,0×.
   Kenaikan lebih dari 10× ini tidak bertentangan dengan O(n). O(n) menghitung **jumlah perkalian**, dan jumlahnya memang naik linear (187 → 1987 → 19987).
   Penyebabnya, Python memakai bilangan bulat berpresisi bebas: 1000! memiliki 2.568 digit dan 10.000! memiliki 35.660 digit, sehingga satu perkalian pada n besar jauh lebih mahal daripada pada n kecil.
   Asumsi "satu perkalian = biaya konstan" hanya berlaku selama angkanya kecil.

3. **Iteratif selalu lebih cepat.** Rasio iter/rek berada di 0,46–0,66 pada ukuran skuad (rata-rata 0,53) dan 0,41–0,85 pada uji skala untuk n ≥ 20 (rata-rata 0,63).
   Kompleksitasnya sama-sama Θ(n), tetapi konstanta versi rekursif lebih besar karena setiap langkah membuat pemanggilan fungsi baru, menyimpan frame di stack, dan membongkar tuple hasil.
   Rasio cenderung naik pada n besar (0,41 pada n = 100; 0,85 pada n = 2000; 0,83 pada n = 10.000). Dugaan kami, pada n sebesar itu biaya perkalian bilangan besar lebih dominan dibanding overhead pemanggilan fungsi, sehingga selisih kedua versi mengecil.
   Pada n = 1 dan 10 tidak ada faktorial yang dihitung, jadi rasio 0,82 dan 0,76 di sana hanya cerminan gangguan pengukuran, bukan perbedaan algoritma.

4. **Batas ruang.** Versi rekursif butuh stack sedalam n. Batas rekursi bawaan Python adalah 1000, sehingga n = 10.000 hanya bisa dihitung setelah batasnya dinaikkan dan rekursi dijalankan di thread dengan stack 64 MB.
   Versi iteratif tidak punya batas ini.

---

## Kesimpulan

1. Kedua implementasi faktorial menghasilkan P(n, 11) yang sama dengan jumlah perkalian yang sama, (n − 1) + (n − 12). Kompleksitas waktunya Θ(n), sesuai teori.
2. Iteratif lebih cepat: rasio waktu iter/rek 0,41–0,85 pada semua n ≥ 18 yang diuji, karena rekursi menambah overhead pemanggilan fungsi dan memakai ruang stack O(n).
3. Kasus terbaik (n < 11) selesai seketika tanpa perkalian; kasus terburuk yang diuji (n = 10.000) butuh sekitar 95 ms (iteratif) dan 114 ms (rekursif).
4. Untuk ukuran skuad nyata (18–33 pemain) keduanya selesai dalam hitungan mikrodetik. Pada n besar, waktu nyata tumbuh lebih cepat dari linear karena biaya perkalian bilangan besar, walaupun jumlah perkaliannya tetap linear.

---

## Referensi

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. *Introduction to Algorithms* (3rd ed.). MIT Press, 2009.
2. BryanB. *FIFA23 OFFICIAL DATASET* (FIFA Player Stats Database). Kaggle. https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database (lisensi CC0: Public Domain).
3. Python Software Foundation. *Python 3 Documentation*. https://docs.python.org/3/
4. Streamlit. *Streamlit Documentation*. https://docs.streamlit.io/

Grafik untuk poster: `results/runtime_squad.png`, `results/runtime_scale.png`, `results/runtime_scale_loglog.png` (300 dpi).
