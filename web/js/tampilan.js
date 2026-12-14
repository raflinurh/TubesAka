// Potongan HTML kecil: pita hasil, chip waktu, tabel waktu hitung, dan ekspor CSV.
// Versi JavaScript dari bagian yang sama di src/tampilan.py.
import { escape, formatMs } from "./grafik.js?v=2";

export const KOLOM_CSV = ["n", "iterative_ms", "recursive_ms", "ratio", "iterative_multiplications", "recursive_multiplications"];

/** Bilangan bulat (Number atau BigInt) dengan pemisah ribuan titik. */
export function formatAngka(x) {
  return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}

/** Pita merah miring berlapis untuk angka jumlah susunan. */
export function pitaHasil(angka, judul, keterangan) {
  // Anton kira-kira 0,5em per karakter: ukuran mengikuti lebar pita agar angka muat satu baris.
  const ukuran = `clamp(28px, ${(190 / Math.max(angka.length, 1)).toFixed(2)}cqw, 72px)`;
  return `<div class="pita"><section><span class="angka" style="font-size: ${ukuran}">${escape(angka)}</span>` +
    `<span class="ket">${escape(keterangan)}</span></section><span class="label-pita">${escape(judul)}</span></div>`;
}

/** Kotak miring berisi satu angka waktu hitung. */
export function chipWaktu(judul, nilaiMs, gelap) {
  const nilai = nilaiMs == null ? "Stack habis" : `${formatMs(nilaiMs)} ms`;
  return `<div class="chip ${gelap ? "gelap" : "terang"}"><div><span class="label">${escape(judul)}</span>` +
    `<span class="nilai">${escape(nilai)}</span></div></div>`;
}

const ada = (rows, kolom) => rows.some((r) => r[kolom] != null);
const angka = (x, d) => x.toFixed(d).replace(".", ",");

/** Tabel waktu hitung; kolom algoritma yang tidak dijalankan tidak ditampilkan. */
export function tabelHtml(rows) {
  const kolom = [];
  const rekursifDipilih = ada(rows, "recursive_ms") || rows.some((r) => r.stackHabis);
  if (ada(rows, "iterative_ms")) kolom.push(["iterative_ms", "Waktu iteratif (ms)", 6]);
  if (rekursifDipilih) kolom.push(["recursive_ms", "Waktu rekursif (ms)", 6]);
  if (ada(rows, "ratio")) kolom.push(["ratio", "Perbandingan waktu (iteratif ÷ rekursif)", 3]);
  const perkalian = ada(rows, "iterative_multiplications") ? "iterative_multiplications" : "recursive_multiplications";
  kolom.push([perkalian, "Jumlah perkalian", null]);

  const kepala = `<th scope="col">Jumlah pemain (n)</th>` + kolom.map(([, j]) => `<th scope="col">${escape(j)}</th>`).join("");
  const isi = rows.map((r) => {
    const sel = kolom.map(([k, , d]) => {
      if (r[k] == null) return k === "recursive_ms" && r.stackHabis ? `<td class="habis">Stack habis</td>` : "<td>–</td>";
      return `<td>${d == null ? formatAngka(r[k]) : angka(r[k], d)}</td>`;
    }).join("");
    return `<tr><th scope="row">${r.n}</th>${sel}</tr>`;
  }).join("");
  return `<div class="tabel-wrap"><table class="tabel"><thead><tr>${kepala}</tr></thead><tbody>${isi}</tbody></table></div>`;
}

/** Isi file CSV dengan kolom yang sama seperti results/benchmark_*.csv. */
export function keCsv(rows) {
  const isi = rows.map((r) => KOLOM_CSV.map((k) => (r[k] == null ? "" : r[k])).join(","));
  return [KOLOM_CSV.join(","), ...isi].join("\n") + "\n";
}

/** Tabel sederhana untuk daftar pemain atau contoh data. */
export function tabelData(kepala, baris) {
  const th = kepala.map((k) => `<th scope="col">${escape(k)}</th>`).join("");
  const tr = baris.map((b) => `<tr>${b.map((v) => `<td class="kiri">${escape(v ?? "")}</td>`).join("")}</tr>`).join("");
  return `<div class="tabel-wrap"><table class="tabel"><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table></div>`;
}
