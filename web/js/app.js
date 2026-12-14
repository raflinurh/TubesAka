// Halaman utama: menghubungkan pengaturan, perhitungan P(n, 11), pengukuran waktu, grafik, dan tabel.
import {
  K, N_MAKS, UKURAN_SKALA, StackHabisError,
  faktorialIteratif, faktorialRekursif, susunanLineup, ukuranSapu, ukur,
} from "./algoritma.js?v=2";
import { grafikBalap, grafikKosong, escape } from "./grafik.js?v=2";
import { formatAngka, pitaHasil, chipWaktu, tabelHtml, keCsv, tabelData } from "./tampilan.js?v=2";

const FAKTORIAL = { iterative: faktorialIteratif, recursive: faktorialRekursif };
const ALGORITMA = { iterative: ["iterative"], recursive: ["recursive"], keduanya: ["iterative", "recursive"] };
const $ = (id) => document.getElementById(id);

const state = { cara: "keduanya", lihat: "satu", sumber: "klub", set: "fifa", python: "scale", data: null, hasil: null };

// ---------------------------------------------------------------- tombol pilihan

function pasangPilihan(nama, ubah) {
  const grup = document.querySelector(`[data-pilihan="${nama}"]`);
  grup.addEventListener("click", (e) => {
    const tombol = e.target.closest("button[data-nilai]");
    if (!tombol) return;
    for (const b of grup.querySelectorAll("button")) b.setAttribute("aria-pressed", String(b === tombol));
    state[nama] = tombol.dataset.nilai;
    ubah();
  });
  for (const b of grup.querySelectorAll("button")) if (!b.hasAttribute("aria-pressed")) b.setAttribute("aria-pressed", "false");
}

// ---------------------------------------------------------------- data

async function muatData(edisi) {
  const res = await fetch(`data/${edisi.toLowerCase()}.json`);
  if (!res.ok) throw new Error(`Gagal memuat data ${edisi} (HTTP ${res.status})`);
  return res.json();
}

function isiData(data) {
  state.data = data;
  $("tag-tag").innerHTML = [data.edisi, `${formatAngka(data.jumlah_pemain)} pemain`, `${formatAngka(data.jumlah_klub)} klub`]
    .map((t, i) => `<span class="tag ${i % 2 ? "terang" : "gelap"}"><span>${escape(t)}</span></span>`).join("");
  $("klub").innerHTML = data.klub.map(([nama, n], i) => `<option value="${i}">${escape(nama)} (${n} pemain)</option>`).join("");
  const kolom = Object.keys(data.contoh[0] ?? {});
  $("contoh-data").innerHTML = tabelData(kolom, data.contoh.map((r) => kolom.map((k) => r[k])));
  gambarPython();
  perbaruiCatatan();
}

// ---------------------------------------------------------------- input

function bacaN() {
  if (state.sumber === "klub") return { n: state.data.klub[$("klub").value][1], klub: state.data.klub[$("klub").value][0] };
  const n = Math.round(Number($("n").value));
  return { n: Math.min(Math.max(Number.isFinite(n) ? n : 0, 0), N_MAKS), klub: null };
}

function ukuranTerpilih() {
  if (state.lihat === "satu") return ukuranSapu(bacaN().n);
  if (state.set === "skala") return UKURAN_SKALA;
  return [...new Set(state.data.klub.map(([, n]) => n).filter((n) => n >= K))].sort((a, b) => a - b);
}

function perbaruiCatatan() {
  $("opsi-satu").hidden = state.lihat !== "satu";
  $("opsi-banyak").hidden = state.lihat === "satu";
  $("isi-klub").hidden = state.sumber !== "klub";
  $("isi-manual").hidden = state.sumber === "klub";
  if (!state.data) return;
  const ukuran = ukuranTerpilih();
  $("catatan-sapu").textContent = `Untuk grafik, waktu juga diukur pada skuad berisi ${ukuran.join(", ")} pemain.`;
  $("catatan-set").textContent = state.set === "skala"
    ? `Jumlah pemain yang diukur: ${ukuran.join(", ")}. Dari kasus terbaik (kurang dari 11 pemain, langsung 0) sampai kasus terburuk yang diuji.`
    : `Jumlah pemain yang diukur: ${ukuran.join(", ")} (semua ukuran skuad di data FIFA).`;
}

// ---------------------------------------------------------------- hitung

const jeda = () => new Promise((r) => setTimeout(r, 0));

async function hitung() {
  const tombol = $("hitung");
  tombol.disabled = true;
  const algoritma = ALGORITMA[state.cara];
  const { n, klub } = state.lihat === "satu" ? bacaN() : { n: null, klub: null };
  const ukuran = ukuranTerpilih();
  let rows = null;
  if (n === null || n >= K) {
    $("progres").hidden = false;
    rows = [];
    for (const [i, nilaiN] of ukuran.entries()) {
      $("teks-progres").textContent = `Mengukur skuad ${nilaiN} pemain (${i + 1} dari ${ukuran.length})`;
      $("bar-progres").value = i / ukuran.length;
      await jeda(); // beri kesempatan browser menggambar progres
      const r = { n: nilaiN, iterative_ms: null, recursive_ms: null, ratio: null,
        iterative_multiplications: null, recursive_multiplications: null, stackHabis: false };
      for (const a of algoritma) {
        const h = ukur(FAKTORIAL[a], nilaiN);
        r[`${a}_ms`] = h.ms;
        r[`${a}_multiplications`] = h.perkalian;
        if (h.stackHabis) r.stackHabis = true;
      }
      if (r.iterative_ms != null && r.recursive_ms) r.ratio = r.iterative_ms / r.recursive_ms;
      rows.push(r);
    }
    $("progres").hidden = true;
  }
  state.hasil = { n, klub, rows, algoritma };
  tampilkan(true);
  tombol.disabled = false;
}

// ---------------------------------------------------------------- tampilkan

function tampilkanPita(n, klub, algoritma) {
  if (n === null) { $("pita").innerHTML = ""; return; }
  const judul = `Jumlah susunan starting lineup ${klub ?? `skuad ${n} pemain`}`;
  if (n < K) {
    $("pita").innerHTML = pitaHasil("0", judul, `Skuad ini hanya punya ${n} pemain, kurang dari ${K}, jadi tidak bisa membentuk starting lineup.`);
    return;
  }
  let nilai, perkalian, catatan = "";
  try {
    [nilai, perkalian] = susunanLineup(n, FAKTORIAL[algoritma[0]]);
  } catch (e) {
    if (!(e instanceof StackHabisError)) throw e;
    [nilai, perkalian] = susunanLineup(n, faktorialIteratif);
    catatan = " Stack browser habis untuk rekursi sedalam ini, jadi angka dihitung ulang secara iteratif.";
  }
  let ket = `cara berbeda untuk menurunkan ${K} pemain, dihitung dari ${n}! / ${n - K}! dengan ${perkalian} kali perkalian.`;
  if (algoritma.length > 1) ket += " Iteratif dan rekursif menghasilkan angka yang sama.";
  $("pita").innerHTML = pitaHasil(formatAngka(nilai), judul, ket + catatan);
}

function tampilkan(animasi) {
  const h = state.hasil;
  if (!h) {
    $("pita").innerHTML = state.lihat === "satu"
      ? pitaHasil("?", "Jumlah susunan starting lineup", "Pilih skuad di panel Pengaturan, lalu tekan Hitung.") : "";
    $("grafik").innerHTML = grafikKosong();
    return;
  }
  tampilkanPita(h.n, h.klub, h.algoritma);
  const adaWaktu = h.rows !== null;
  $("opsi-grafik").hidden = !adaWaktu;
  $("bagian-tabel").hidden = !adaWaktu;
  if (!adaWaktu) {
    $("chip").innerHTML = "";
    $("grafik").innerHTML = grafikKosong();
    $("catatan-stack").hidden = true;
  } else {
    const akhir = h.rows.at(-1);
    $("chip").innerHTML = h.algoritma.map((a) => chipWaktu(
      `Waktu ${a === "iterative" ? "iteratif" : "rekursif"} (n = ${akhir.n})`, akhir[`${a}_ms`], a === "recursive")).join("");
    $("grafik").innerHTML = grafikBalap(h.rows, h.algoritma, {
      acuan: $("acuan").checked, berlipat: $("berlipat").checked, animasi, uid: "utama" });
    // Grafik yang dipasang lewat innerHTML tidak otomatis menjalankan animasi SMIL di Chrome,
    // jadi motor diam di garis start. Mulai gerakannya secara eksplisit, satu frame setelah
    // grafik terpasang: bila dipanggil langsung, jam SVG belum berjalan dan perintahnya diabaikan.
    if (animasi) {
      const gerak = $("grafik").querySelectorAll("animateMotion");
      requestAnimationFrame(() => gerak.forEach((a) => a.beginElement?.()));
    }
    const habis = h.rows.filter((r) => r.stackHabis).map((r) => r.n);
    $("catatan-stack").hidden = !habis.length;
    $("catatan-stack").textContent = habis.length
      ? `Rekursi untuk n = ${habis.join(", ")} melebihi stack browser, jadi waktunya tidak bisa diukur di sini. ` +
        "Ini menunjukkan biaya ruang O(n) dari rekursi. Hasil Python sampai n = 10.000 ada di bagian bawah halaman." : "";
    $("tabel").innerHTML = tabelHtml(h.rows);
  }
  const daftar = h.klub ? state.data.pemain[h.klub] ?? [] : [];
  $("lipat-pemain").hidden = !h.klub;
  if (h.klub) {
    $("judul-pemain").textContent = `Daftar pemain ${h.klub}`;
    $("daftar-pemain").innerHTML = tabelData(["Nama", "Posisi", "Rating", "Umur", "Negara"], daftar);
  }
}

function gambarPython() {
  const rows = state.data.python[state.python] ?? [];
  $("grafik-python").innerHTML = rows.length
    ? grafikBalap(rows, ["iterative", "recursive"], { acuan: true, berlipat: state.python === "scale", animasi: false, uid: "py" })
    : "<p>Hasil uji Python belum tersedia.</p>";
  $("tabel-python").innerHTML = rows.length ? tabelHtml(rows) : "";
}

function unduh() {
  if (!state.hasil?.rows) return;
  const url = URL.createObjectURL(new Blob([keCsv(state.hasil.rows)], { type: "text/csv" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: "hasil_running_time.csv" });
  a.click();
  URL.revokeObjectURL(url);
}

// ---------------------------------------------------------------- mulai

async function mulai() {
  pasangPilihan("cara", () => {});
  pasangPilihan("lihat", () => { perbaruiCatatan(); if (!state.hasil) tampilkan(false); });
  pasangPilihan("sumber", perbaruiCatatan);
  pasangPilihan("set", perbaruiCatatan);
  pasangPilihan("python", gambarPython);
  $("klub").addEventListener("change", perbaruiCatatan);
  $("n").addEventListener("input", perbaruiCatatan);
  $("hitung").addEventListener("click", hitung);
  $("acuan").addEventListener("change", () => tampilkan(false));
  $("berlipat").addEventListener("change", () => tampilkan(false));
  $("unduh").addEventListener("click", unduh);
  $("edisi").addEventListener("change", async () => {
    state.hasil = null;
    isiData(await muatData($("edisi").value));
    tampilkan(false);
  });

  try {
    const edisi = await (await fetch("data/edisi.json")).json();
    $("edisi").innerHTML = edisi.map((e) => `<option>${escape(e)}</option>`).join("");
    isiData(await muatData(edisi[0]));
    tampilkan(false);
  } catch (e) {
    $("pita").innerHTML = pitaHasil("!", "Data belum bisa dimuat", `${e.message}. Pastikan folder data/ ikut di-upload.`);
  }
}

mulai();
