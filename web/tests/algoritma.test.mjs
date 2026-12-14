// Tes algoritma versi web. Jalankan: node --test web/tests/
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  K, N_MAKS, UKURAN_SKALA, StackHabisError,
  faktorialIteratif, faktorialRekursif, susunanLineup, ukuranSapu, angkaUlang, ukur,
} from "../js/algoritma.js";

const FAKTORIAL = [faktorialIteratif, faktorialRekursif];

test("faktorial nilai dan jumlah perkalian", () => {
  for (const f of FAKTORIAL) {
    assert.deepEqual(f(0), [1n, 0]);
    assert.deepEqual(f(1), [1n, 0]);
    assert.deepEqual(f(20), [2432902008176640000n, 19]);
  }
});

test("iteratif dan rekursif sama sampai n = 300", () => {
  for (let n = 0; n <= 300; n++) assert.deepEqual(faktorialIteratif(n), faktorialRekursif(n));
});

test("input tidak valid ditolak", () => {
  for (const f of FAKTORIAL) {
    assert.throws(() => f(-1), /negatif/);
    assert.throws(() => f(2.5), /bilangan bulat/);
    assert.throws(() => f("5"), /bilangan bulat/);
  }
});

test("susunan lineup P(n, 11)", () => {
  for (const f of FAKTORIAL) {
    assert.deepEqual(susunanLineup(33, f), [7725366544896000n, 53]);
    assert.deepEqual(susunanLineup(10, f), [0n, 0]);
    assert.deepEqual(susunanLineup(1, f), [0n, 0]);
    assert.deepEqual(susunanLineup(11, f), [39916800n, 10]);
  }
});

test("rekursi terlalu dalam memberi StackHabisError, bukan crash", () => {
  assert.throws(() => faktorialRekursif(1_000_000), StackHabisError);
});

test("ukuran sapu sama dengan versi Python", () => {
  assert.deepEqual(ukuranSapu(8), [8]);
  assert.deepEqual(ukuranSapu(12), [11, 12]);
  assert.deepEqual(ukuranSapu(33), [11, 13, 14, 16, 17, 19, 20, 22, 24, 25, 27, 28, 30, 31, 33]);
  assert.deepEqual(ukuranSapu(10000),
    [11, 724, 1438, 2152, 2865, 3578, 4292, 5006, 5719, 6432, 7146, 7860, 8573, 9286, 10000]);
});

test("konstanta dan jumlah ulangan sama dengan versi Python", () => {
  assert.equal(K, 11);
  assert.equal(N_MAKS, 10000);
  assert.deepEqual(UKURAN_SKALA, [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]);
  assert.deepEqual([100, 101, 1000, 2000, 5000, 10000].map(angkaUlang), [2000, 200, 200, 20, 5, 3]);
});

test("ukur mengembalikan waktu dan perkalian", () => {
  const h = ukur(faktorialIteratif, 33, 3);
  assert.ok(h.ms >= 0);
  assert.equal(h.perkalian, 53);
  assert.equal(h.stackHabis, false);
});

test("ukur menandai stack habis untuk rekursi yang terlalu dalam", () => {
  const h = ukur(faktorialRekursif, 1_000_000, 1);
  assert.equal(h.stackHabis, true);
  assert.equal(h.ms, null);
});

test("ukur tetap memberi waktu > 0 untuk kasus terbaik walau timer kasar", () => {
  let dipanggil = 0;
  const jamKasar = () => { dipanggil++; return Math.floor(performance.now()); }; // resolusi 1 ms, seperti sebagian browser
  for (const f of [faktorialIteratif, faktorialRekursif]) {
    const h = ukur(f, 1, 2, jamKasar);
    assert.ok(dipanggil > 0, "ukur harus memakai jam yang diberikan");
    assert.ok(h.ms > 0);
    assert.equal(h.perkalian, 0);
  }
});
