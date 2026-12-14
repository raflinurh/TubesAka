// Grafik SVG waktu hitung vs n, bergaya merah-hitam dengan motor balap.
// Versi JavaScript dari grafik_balap() di src/tampilan.py.

export const MERAH = "#e3001b", HITAM = "#0b0b0b", PUTIH = "#ffffff", ABU_TUA = "#3d3d3d";
const ASAP = "#2a2f38", ABU_MOTOR = "#9a9a9a";
export const DURASI = 2.6; // detik, lama garis digambar dari kiri ke kanan
export const LABEL = { iterative: "Faktorial Iteratif", recursive: "Faktorial Rekursif" };
const WARNA = { iterative: HITAM, recursive: MERAH };
const BENTUK = { iterative: "kotak", recursive: "bulat" };
const L = 66, R = 20, T = 20, B = 48, LEBAR = 760, TINGGI = 300;
const JARAK_TICK_X = 40; // px minimal antar label sumbu x

export function escape(teks) {
  return String(teks).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

const angka = (x, d) => x.toFixed(d).replace(".", ",");
export const formatMs = (x) => angka(x, 6);
const f1 = (x) => x.toFixed(1);

function ticksLinear(maks) {
  const kasar = maks / 4;
  const pangkat = 10 ** Math.floor(Math.log10(kasar));
  const langkah = [1, 2, 2.5, 5, 10].map((k) => k * pangkat).find((v) => v >= kasar);
  const out = [];
  for (let i = 0; i <= Math.ceil(maks / langkah - 1e-9); i++) out.push(i * langkah);
  return out;
}

/** Nilai 1-2-5 x 10^k di dalam [lo, hi]; hanya 10^k bila rentangnya lebih dari 3 dekade. */
function ticksLog(lo, hi) {
  const out = [];
  const pengali = Math.log10(hi / lo) > 3 ? [1] : [1, 2, 5];
  for (let k = Math.floor(Math.log10(lo)); k <= Math.ceil(Math.log10(hi)); k++) {
    for (const m of pengali) {
      const v = m * 10 ** k;
      if (v >= lo && v <= hi) out.push(v);
    }
  }
  return out;
}

/** Jumlah desimal terkecil (maks. 6) yang menulis semua nilai tick dengan tepat. */
function desimal(ticks) {
  for (let d = 0; d <= 6; d++) if (ticks.every((v) => Math.abs(Number(v.toFixed(d)) - v) < 1e-12)) return d;
  return 6;
}

function pilihTickX(ns, fx) {
  const pilih = [ns[0]];
  for (const n of ns.slice(1)) if (fx(n) - fx(pilih.at(-1)) >= JARAK_TICK_X) pilih.push(n);
  if (pilih.at(-1) !== ns.at(-1)) {
    if (pilih.length > 1 && fx(ns.at(-1)) - fx(pilih.at(-1)) < JARAK_TICK_X) pilih.pop();
    pilih.push(ns.at(-1));
  }
  return pilih;
}

function roda(cx, cy, cakram) {
  const jari = [[1, 0], [-0.5, 0.866], [-0.5, -0.866]]
    .map(([c, s]) => `<line x1="${cx}" y1="${cy}" x2="${f1(cx + 17 * c)}" y2="${f1(cy + 17 * s)}" stroke="${MERAH}" stroke-width="3"/>`)
    .join("");
  return `<circle cx="${cx}" cy="${cy}" r="24" fill="${HITAM}"/>` +
    `<circle cx="${cx}" cy="${cy}" r="19" fill="${ASAP}" stroke="${PUTIH}" stroke-width="2"/>` +
    `<g class="putar"><circle cx="${cx}" cy="${cy}" r="19" fill="none"/>` +
    `<circle cx="${cx}" cy="${cy}" r="${cakram}" fill="none" stroke="${ABU_MOTOR}" stroke-width="3" stroke-dasharray="2 2"/>${jari}</g>` +
    `<circle cx="${cx}" cy="${cy}" r="4" fill="${PUTIH}" stroke="${HITAM}" stroke-width="2"/>`;
}

/** Motor balap tampak samping bergaya stiker (kotak 0..200 x 0..120, menghadap kanan). */
export function motor(uid, utama, aksen) {
  const o = `stroke="${HITAM}" stroke-width="2.5" stroke-linejoin="round"`;
  const badan = [
    `<polygon points="62,66 22,58 20,66 26,70 60,76" fill="${ABU_MOTOR}" ${o}/><polygon points="22,58 14,57 14,67 20,66" fill="${HITAM}"/>`,
    `<polygon points="45,90 96,76 100,86 48,96" fill="${HITAM}" ${o}/>`,
    `<polygon points="137,44 145,42 164,90 156,92" fill="${ABU_MOTOR}" ${o}/>`,
    roda(45, 92, 10), roda(160, 92, 13),
    `<rect x="150" y="76" width="10" height="7" fill="${MERAH}" ${o}/>`,
    `<polygon points="24,44 74,50 82,62 42,62" fill="${utama}" ${o}/><polygon points="30,48 60,51 56,56 34,55" fill="${PUTIH}"/>`,
    `<polygon points="84,60 150,50 168,60 152,84 102,86 88,78" fill="${utama}" ${o}/>`,
    `<polygon points="96,62 150,52 158,58 104,70" fill="${PUTIH}"/><polygon points="100,74 150,64 152,70 104,80" fill="${aksen}"/>`,
    `<polygon points="92,48 126,36 140,46 110,58" fill="${HITAM}" ${o}/>`,
    `<polygon points="136,38 172,48 178,57 150,60" fill="${utama}" ${o}/><polygon points="166,50 176,55 168,56" fill="${PUTIH}"/>`,
    `<polygon points="136,38 148,24 160,30 150,44" fill="${ASAP}" ${o}/><polygon points="146,28 152,26 144,38" fill="${PUTIH}" opacity="0.8"/>`,
    `<ellipse cx="124" cy="72" rx="12" ry="9" fill="${PUTIH}" ${o}/>` +
      `<text x="124" y="77" font-size="13" font-family="Anton, Impact, sans-serif" text-anchor="middle" fill="${HITAM}">17</text>`,
    `<polygon points="80,48 108,56 104,66 78,58" fill="${HITAM}" ${o}/><polygon points="104,60 92,80 84,77 97,58" fill="${HITAM}" ${o}/>` +
      `<polygon points="84,77 96,80 94,86 80,83" fill="${PUTIH}" ${o}/>` +
      `<polygon points="76,46 122,32 136,40 96,56" fill="${HITAM}" ${o}/><polygon points="86,47 123,36 127,39 90,51" fill="${MERAH}"/>` +
      `<polygon points="120,36 142,44 138,50 116,42" fill="${HITAM}" ${o}/><rect x="136" y="40" width="8" height="7" fill="${PUTIH}" ${o}/>` +
      `<circle cx="134" cy="31" r="12" fill="${PUTIH}" ${o}/><path d="M123,27 Q134,17 146,25" stroke="${MERAH}" stroke-width="4" fill="none"/>` +
      `<polygon points="136,29 147,29 145,37 135,36" fill="${ASAP}" ${o}/>`,
  ].join("");
  const pola = `<defs><pattern id="ht${uid}" width="6" height="6" patternUnits="userSpaceOnUse">` +
    `<circle cx="3" cy="3" r="1.3" fill="${HITAM}" opacity="0.35"/></pattern></defs>`;
  const garisLaju = [[16, 40, 40, HITAM], [18, 52, 56, MERAH], [12, 76, 46, HITAM], [20, 88, 34, MERAH]]
    .map(([x, y, w, c]) => `<polygon points="${x},${y} ${x - w},${y + 2} ${x},${y + 5}" fill="${c}"/>`).join("");
  const api = `<g class="api"><polygon points="14,57 -10,62 14,67" fill="${MERAH}" ${o}/>` +
    `<polygon points="14,59 0,62 14,65" fill="${PUTIH}"/></g>`;
  const raster = `<polygon points="84,60 150,50 168,60 152,84 102,86 88,78" fill="url(#ht${uid})"/>` +
    `<polygon points="24,44 74,50 82,62 42,62" fill="url(#ht${uid})"/>`;
  const tepi = `<g stroke="${PUTIH}" stroke-width="12" stroke-linejoin="round" fill="${PUTIH}">${badan}</g>`;
  return pola + garisLaju + api + tepi + badan + raster;
}

/** Panel grafik sebelum tombol HITUNG ditekan. */
export function grafikKosong() {
  const garis = [T, 97, 175, TINGGI - B].map((y) => `<line x1="${L}" x2="${LEBAR - R}" y1="${y}" y2="${y}" stroke="#dcdcdc"/>`).join("");
  return `<svg viewBox="0 0 ${LEBAR} ${TINGGI}" role="img" aria-label="Grafik belum ada. Tekan tombol Hitung untuk mulai.">${garis}` +
    `<text x="${(LEBAR + L) / 2}" y="${TINGGI / 2}" fill="${ABU_TUA}" font-size="24" font-weight="700" text-anchor="middle" letter-spacing="2">TEKAN HITUNG UNTUK MULAI</text></svg>`;
}

/**
 * SVG + legenda grafik waktu hitung vs n.
 * rows: [{ n, iterative_ms, recursive_ms }], nilai null dilewati (misal stack habis).
 * opsi: { acuan, berlipat, animasi, uid } -- uid membedakan id pola bila ada beberapa grafik.
 */
export function grafikBalap(rows, algoritma, { acuan = true, berlipat = false, animasi = true, uid = "g" } = {}) {
  const seri = {};
  for (const a of algoritma) seri[a] = rows.filter((r) => r[`${a}_ms`] != null && r[`${a}_ms`] > 0).map((r) => [r.n, r[`${a}_ms`]]);
  const aktif = algoritma.filter((a) => seri[a].length);
  const ns = [...new Set(aktif.flatMap((a) => seri[a].map(([n]) => n)))].sort((a, b) => a - b);
  if (!ns.length) return grafikKosong();
  const konst = Object.fromEntries(aktif.map((a) => [a, seri[a].at(-1)[1] / seri[a].at(-1)[0]]));

  let nilaiY = aktif.flatMap((a) => seri[a].map(([, v]) => v));
  if (acuan) nilaiY = nilaiY.concat(aktif.flatMap((a) => seri[a].flatMap(([n]) => [konst[a] * n])));

  let fx, fy, ticksY;
  const [n0, n1] = [ns[0], ns.at(-1)];
  if (berlipat) {
    const [xLo, xHi] = n0 === n1 ? [n0 / 1.25, n1 * 1.25] : [n0, n1];
    const yLo = Math.min(...nilaiY) / 1.3, yHi = Math.max(...nilaiY) * 1.3;
    fx = (n) => L + (Math.log10(n) - Math.log10(xLo)) / (Math.log10(xHi) - Math.log10(xLo)) * (LEBAR - L - R);
    fy = (v) => T + (1 - (Math.log10(v) - Math.log10(yLo)) / (Math.log10(yHi) - Math.log10(yLo))) * (TINGGI - T - B);
    ticksY = ticksLog(yLo, yHi);
  } else {
    const [xLo, xHi] = n0 === n1 ? [n0 - 1, n1 + 1] : [n0, n1];
    ticksY = ticksLinear(Math.max(...nilaiY) * 1.05);
    const yHi = ticksY.at(-1);
    fx = (n) => L + (n - xLo) / (xHi - xLo) * (LEBAR - L - R);
    fy = (v) => T + (1 - v / yHi) * (TINGGI - T - B);
  }

  // Skala biasa: desimal seragam untuk semua label; skala berlipat: desimal sesuai tiap label.
  const d = desimal(ticksY);
  const desimalLabel = (v) => (berlipat ? desimal([v]) : d);
  const bantu = ticksY.map((v) =>
    `<line x1="${L}" x2="${LEBAR - R}" y1="${f1(fy(v))}" y2="${f1(fy(v))}" stroke="#dcdcdc"/>` +
    `<text x="${L - 8}" y="${f1(fy(v) + 4)}" fill="${ABU_TUA}" font-size="12" text-anchor="end">${angka(v, desimalLabel(v))}</text>`).join("");
  const sumbuX = pilihTickX(ns, fx).map((n) =>
    `<text class="tx" x="${f1(fx(n))}" y="${TINGGI - B + 20}" fill="${ABU_TUA}" font-size="12" text-anchor="middle">${n}</text>`).join("");
  const teksSumbu = `<text x="${(LEBAR + L) / 2}" y="${TINGGI - 6}" fill="${ABU_TUA}" font-size="13" text-anchor="middle">Jumlah pemain dalam skuad (n)</text>` +
    `<text transform="translate(14 ${(TINGGI - B + T) / 2}) rotate(-90)" fill="${ABU_TUA}" font-size="13" text-anchor="middle">Waktu satu kali hitung (ms)</text>`;

  let garisAcuan = "", garis = "", titik = "", motorMotor = "";
  for (const a of aktif) {
    const warna = WARNA[a], titikA = seri[a];
    if (acuan) {
      const c = konst[a], na = titikA[0][0], nb = titikA.at(-1)[0];
      garisAcuan += `<line class="acuan" x1="${f1(fx(na))}" y1="${f1(fy(c * na))}" x2="${f1(fx(nb))}" y2="${f1(fy(c * nb))}" stroke="${warna}" stroke-width="2" stroke-dasharray="7 6" opacity="0.55"/>`;
    }
    const p = titikA.map(([n, v]) => [fx(n), fy(v)]);
    const jalur = "M " + p.map(([x, y]) => `${f1(x)},${f1(y)}`).join(" L ");
    garis += `<path${animasi ? ' class="draw" pathLength="1"' : ""} d="${jalur}" fill="none" stroke="${warna}" stroke-width="3"/>`;
    // waktu (detik) ketika garis yang sedang digambar sampai di tiap titik
    const seg = p.slice(1).map(([x, y], i) => Math.hypot(x - p[i][0], y - p[i][1]));
    const total = seg.reduce((s, v) => s + v, 0) || 1;
    let jalan = 0;
    const tunda = [0, ...seg.map((v) => ((jalan += v) / total) * DURASI)];
    titikA.forEach(([n, v], i) => {
      const [x, y] = p[i];
      const tanda = BENTUK[a] === "kotak"
        ? `<rect x="${f1(x - 4.5)}" y="${f1(y - 4.5)}" width="9" height="9" fill="${warna}" stroke="${PUTIH}" stroke-width="2"/>`
        : `<circle cx="${f1(x)}" cy="${f1(y)}" r="5" fill="${warna}" stroke="${PUTIH}" stroke-width="2"/>`;
      titik += `<g class="titik" style="animation-delay: ${tunda[i].toFixed(2)}s"><title>${LABEL[a]}: ${n} pemain, ${formatMs(v)} ms</title>${tanda}` +
        `<circle cx="${f1(x)}" cy="${f1(y)}" r="11" fill="transparent"/></g>`;
    });
    if (animasi) {
      const [utama, aksen] = a === "iterative" ? [HITAM, MERAH] : [MERAH, HITAM];
      motorMotor += `<g class="bike"><g transform="translate(-40,-46) scale(0.4)">${motor(uid + a, utama, aksen)}</g>` +
        `<animateMotion dur="${DURASI}s" fill="freeze" rotate="auto" path="${jalur}"/></g>`;
    }
  }

  const ringkas = aktif.map((a) => `${LABEL[a]} ${formatMs(seri[a].at(-1)[1])} ms pada ${seri[a].at(-1)[0]} pemain`).join(", ");
  const svg = `<svg viewBox="0 0 ${LEBAR} ${TINGGI}" class="${animasi ? "anim" : ""}" role="img" ` +
    `aria-label="Grafik waktu hitung terhadap jumlah pemain. ${escape(ringkas)}.">` +
    `${bantu}${sumbuX}${teksSumbu}${garisAcuan}${garis}${titik}${motorMotor}</svg>`;

  const leg = (teks, gaya) => `<span class="leg"><span class="leg-garis" style="border-top: ${gaya}"></span>${escape(teks)}</span>`;
  let legenda = aktif.map((a) => leg(`${LABEL[a]} (${BENTUK[a]})`, `3px solid ${WARNA[a]}`)).join("");
  if (acuan) legenda += leg("Acuan O(n)", `2px dashed ${ABU_TUA}`);
  if (animasi) {
    const teks = { iterative: "motor hitam membawa garis iteratif", recursive: "motor merah membawa garis rekursif" };
    const kalimat = aktif.map((a) => teks[a]).join(", ");
    legenda += `<span class="catatan">${escape(kalimat.charAt(0).toUpperCase() + kalimat.slice(1))}.</span>`;
  }
  return `${svg}<div class="legenda">${legenda}</div>`;
}
