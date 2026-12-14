// Tes grafik SVG versi web. Jalankan: node --test web/tests/*.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { formatMs, grafikBalap, grafikKosong } from "../js/grafik.js";

function baris(ns, { iteratif = true, rekursif = true } = {}) {
  return ns.map((n) => ({
    n,
    iterative_ms: iteratif ? 0.001 * n : null,
    recursive_ms: rekursif ? 0.002 * n : null,
  }));
}
const hitung = (s, pola) => s.split(pola).length - 1;
const rusak = (s) => /\b(NaN|-?Infinity|null|undefined)\b/.test(s);

test("format ms memakai koma desimal", () => {
  assert.equal(formatMs(0.006317), "0,006317");
});

test("dua algoritma: dua motor, dua garis, semua titik", () => {
  const s = grafikBalap(baris([18, 25, 33]), ["iterative", "recursive"], { uid: "a" });
  assert.equal(hitung(s, "<animateMotion"), 2);
  assert.equal(hitung(s, 'class="draw"'), 2);
  assert.equal(hitung(s, 'class="titik"'), 6);
});

test("satu algoritma: satu motor tanpa nilai rusak", () => {
  const s = grafikBalap(baris([18, 25, 33], { rekursif: false }), ["iterative"], { uid: "b" });
  assert.equal(hitung(s, "<animateMotion"), 1);
  assert.ok(!rusak(s));
});

test("tanpa animasi tidak ada motor", () => {
  const s = grafikBalap(baris([18, 25, 33]), ["iterative", "recursive"], { animasi: false, uid: "c" });
  assert.equal(hitung(s, "<animateMotion"), 0);
  assert.equal(hitung(s, 'class="draw"'), 0);
  assert.equal(hitung(s, 'class="titik"'), 6);
});

test("garis acuan bisa dimatikan", () => {
  const d = baris([18, 25, 33]);
  assert.ok(grafikBalap(d, ["iterative"], { uid: "d" }).includes('class="acuan"'));
  assert.ok(!grafikBalap(d, ["iterative"], { acuan: false, uid: "d" }).includes('class="acuan"'));
});

test("satu titik tidak error, skala biasa dan berlipat", () => {
  for (const berlipat of [false, true]) {
    const s = grafikBalap(baris([11]), ["iterative", "recursive"], { berlipat, uid: "e" });
    assert.ok(!rusak(s));
    assert.equal(hitung(s, 'class="titik"'), 2);
  }
});

test("skala berlipat 1 sampai 10000 tanpa nilai rusak dan label x tidak bertumpuk", () => {
  const ns = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000];
  for (const berlipat of [false, true]) {
    const s = grafikBalap(baris(ns), ["iterative", "recursive"], { berlipat, uid: "f" });
    assert.ok(!rusak(s));
    assert.ok(s.includes(">10000<"));
    const xs = [...s.matchAll(/<text class="tx" x="([\d.]+)"/g)].map((m) => Number(m[1]));
    xs.forEach((x, i) => i && assert.ok(x - xs[i - 1] >= 36));
  }
});

test("titik dengan waktu kosong (stack habis) dilewati", () => {
  const d = baris([100, 200, 10000]);
  d[2].recursive_ms = null;
  const s = grafikBalap(d, ["iterative", "recursive"], { uid: "g" });
  assert.equal(hitung(s, 'class="titik"'), 5);
  assert.ok(!rusak(s));
});

test("label sumbu y tanpa nol berlebih", () => {
  const s = grafikBalap(baris([18, 25, 33]), ["iterative"], { acuan: false, uid: "h" });
  assert.ok(s.includes(">0,01<") && !s.includes(">0,010<"));
});

test("titik punya keterangan hover", () => {
  const s = grafikBalap(baris([18]), ["iterative"], { uid: "i" });
  assert.ok(s.includes("<title>Faktorial Iteratif: 18 pemain, 0,018000 ms</title>"));
});

test("grafik kosong mengajak menekan hitung", () => {
  assert.ok(grafikKosong().includes("TEKAN HITUNG UNTUK MULAI"));
});

test("sumbu y berlipat: label ringkas dan tidak terlalu rapat", () => {
  const ns = [1, 10, 100, 1000, 10000];
  const d = ns.map((n) => ({ n, iterative_ms: 0.0003 * n ** 1.3, recursive_ms: 0.0004 * n ** 1.3 }));
  const s = grafikBalap(d, ["iterative", "recursive"], { berlipat: true, uid: "j" });
  const label = [...s.matchAll(/text-anchor="end">([^<]+)</g)].map((m) => m[1]);
  assert.ok(label.length <= 9, `terlalu banyak label: ${label.length}`);
  assert.ok(label.every((t) => !/,\d*0$/.test(t)), `ada nol berlebih: ${label}`);
});
