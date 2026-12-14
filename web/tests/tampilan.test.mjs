// Tes potongan HTML versi web. Jalankan: node --test web/tests/*.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { formatAngka, pitaHasil, chipWaktu, tabelHtml, keCsv } from "../js/tampilan.js";

const baris = (ns, rekursif = true) => ns.map((n) => ({
  n, iterative_ms: 0.001 * n, recursive_ms: rekursif ? 0.002 * n : null, ratio: rekursif ? 0.5 : null,
  iterative_multiplications: 2 * n - 13, recursive_multiplications: rekursif ? 2 * n - 13 : null,
}));

test("format angka dengan titik ribuan", () => {
  assert.equal(formatAngka(7725366544896000n), "7.725.366.544.896.000");
  assert.equal(formatAngka(17560), "17.560");
  assert.equal(formatAngka(0n), "0");
});

test("pita hasil meng-escape teks", () => {
  const s = pitaHasil("24", "Klub <A&B>", "ket");
  assert.ok(s.includes("Klub &lt;A&amp;B&gt;") && !s.includes("<A&B>"));
});

test("chip waktu menampilkan label dan nilai", () => {
  const s = chipWaktu("Waktu iteratif (n = 33)", 0.006317, false);
  assert.ok(s.includes("Waktu iteratif (n = 33)") && s.includes("0,006317 ms"));
});

test("tabel menyembunyikan algoritma yang tidak dijalankan", () => {
  const s = tabelHtml(baris([18, 33], false));
  assert.ok(s.includes("Waktu iteratif (ms)") && !s.includes("Waktu rekursif (ms)"));
  assert.equal(s.split("<tr>").length - 1, 3);
});

test("tabel menandai stack habis", () => {
  const d = baris([100, 10000]);
  d[1].recursive_ms = null; d[1].ratio = null; d[1].recursive_multiplications = null; d[1].stackHabis = true;
  const s = tabelHtml(d);
  assert.ok(s.includes("Stack habis"));
});

test("CSV memakai kolom yang sama dengan versi Python", () => {
  const csv = keCsv([{ n: 18, iterative_ms: 0.018, recursive_ms: 0.036, ratio: 0.5,
    iterative_multiplications: 23, recursive_multiplications: 23 }]);
  assert.equal(csv.split("\n")[0], "n,iterative_ms,recursive_ms,ratio,iterative_multiplications,recursive_multiplications");
  assert.equal(csv.split("\n")[1], "18,0.018,0.036,0.5,23,23");
});
