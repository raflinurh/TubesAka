// Faktorial iteratif dan rekursif, permutasi starting lineup, dan pengukuran running time.
// Versi JavaScript dari src/algorithms.py dan src/benchmark.py, untuk halaman web statis.
// Bilangan besar memakai BigInt agar n! tetap tepat untuk n sampai 10000.

export const K = 11; // jumlah pemain dalam satu starting lineup
export const N_MAKS = 10000; // n terbesar yang bisa diisi
export const TITIK_SAPU = 15; // jumlah titik n untuk grafik pada mode satu skuad
export const RONDE = 5; // jumlah putaran pengukuran, diambil median
export const UKURAN_SKALA = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000];

/** Dilempar bila rekursi lebih dalam dari stack yang disediakan browser. */
export class StackHabisError extends Error {
  constructor(n) {
    super(`Stack browser habis saat menghitung ${n}! secara rekursif`);
    this.name = "StackHabisError";
    this.n = n;
  }
}

function validasi(n) {
  if (typeof n !== "number" || !Number.isInteger(n)) throw new TypeError("n harus bilangan bulat");
  if (n < 0) throw new RangeError("n tidak boleh negatif");
}

/**
 * n! secara iteratif.
 *   hasil <- 1; for i <- 2 to n: hasil <- hasil * i
 * Perkalian dijalankan untuk i = 2..n: T(n) = n - 1 -> Theta(n) waktu, O(1) ruang tambahan.
 * Return: [n!, jumlah perkalian].
 */
export function faktorialIteratif(n) {
  validasi(n);
  let hasil = 1n;
  let perkalian = 0;
  for (let i = 2; i <= n; i++) {
    hasil *= BigInt(i);
    perkalian++;
  }
  return [hasil, perkalian];
}

let hitungKali = 0; // penghitung perkalian versi rekursif (frame rekursi dibuat seringan mungkin)

function rek(n) {
  if (n <= 1) return 1n;
  hitungKali++;
  return BigInt(n) * rek(n - 1);
}

/**
 * n! secara rekursif: n! = n * (n-1)!, basis 0! = 1! = 1.
 * Rekurens T(n) = T(n - 1) + c, T(1) = c -> T(n) = cn -> Theta(n) waktu.
 * Kedalaman rekursi n -> ruang stack O(n). Bila stack browser habis, StackHabisError dilempar.
 * Return: [n!, jumlah perkalian].
 */
export function faktorialRekursif(n) {
  validasi(n);
  hitungKali = 0;
  try {
    const nilai = rek(n);
    return [nilai, hitungKali];
  } catch (e) {
    if (e instanceof RangeError) throw new StackHabisError(n);
    throw e;
  }
}

/**
 * Banyaknya susunan starting lineup P(n, k) = n! / (n - k)!, lewat dua pemanggilan faktorial.
 * Untuk k = 11 dan n >= 12: (n - 1) + (n - 12) perkalian -> Theta(n).
 * Kasus terbaik n < k: tidak bisa membentuk lineup, langsung [0n, 0] (Theta(1)).
 */
export function susunanLineup(n, faktorial = faktorialIteratif, k = K) {
  validasi(n);
  if (n < k) return [0n, 0];
  const [atas, opAtas] = faktorial(n);
  const [bawah, opBawah] = faktorial(n - k);
  return [atas / bawah, opAtas + opBawah];
}

/** Pembulatan ke genap terdekat untuk nilai .5, sama seperti round() di Python. */
function bulatGenap(x) {
  const bawah = Math.floor(x);
  const sisa = x - bawah;
  if (Math.abs(sisa - 0.5) < 1e-9) return bawah % 2 === 0 ? bawah : bawah + 1;
  return Math.round(x);
}

/** Hingga TITIK_SAPU nilai n merata dari K sampai n (selalu memuat n). */
export function ukuranSapu(n) {
  if (n <= K) return [n];
  const langkah = (n - K) / (TITIK_SAPU - 1);
  const himpunan = new Set([n]);
  for (let i = 0; i < TITIK_SAPU; i++) himpunan.add(bulatGenap(K + i * langkah));
  return [...himpunan].sort((a, b) => a - b);
}

/** Banyak panggilan per putaran: banyak untuk n kecil agar stabil, sedikit untuk n besar. */
export function angkaUlang(n) {
  if (n <= 100) return 2000;
  if (n <= 1000) return 200;
  if (n <= 2000) return 20;
  return n <= 5000 ? 5 : 3;
}

function median(xs) {
  const s = [...xs].sort((a, b) => a - b);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

/** Durasi minimum satu putaran (ms). Timer browser sengaja dibuat kasar (0,1 sampai 1 ms),
 *  jadi panggilan yang sangat cepat diulang sampai durasi ini agar waktunya terbaca. */
export const DURASI_MIN_MS = 5;

/**
 * Median waktu (ms) satu panggilan susunanLineup(n, faktorial) dari `ronde` putaran.
 * Tiap putaran menjalankan angkaUlang(n) panggilan, diulang sampai minimal DURASI_MIN_MS.
 * Return: { ms, perkalian, stackHabis }; ms null bila stack browser habis.
 */
export function ukur(faktorial, n, ronde = RONDE, jam = () => performance.now()) {
  let perkalian;
  try {
    [, perkalian] = susunanLineup(n, faktorial);
  } catch (e) {
    if (e instanceof StackHabisError) return { ms: null, perkalian: null, stackHabis: true };
    throw e;
  }
  const ulang = angkaUlang(n);
  const waktu = [];
  for (let r = 0; r < ronde; r++) {
    let panggilan = 0;
    const mulai = jam();
    let lama;
    do {
      for (let i = 0; i < ulang; i++) susunanLineup(n, faktorial);
      panggilan += ulang;
      lama = jam() - mulai;
    } while (lama < DURASI_MIN_MS);
    waktu.push(lama / panggilan);
  }
  return { ms: median(waktu), perkalian, stackHabis: false };
}
