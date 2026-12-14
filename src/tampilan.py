"""Potongan HTML/CSS untuk tampilan aplikasi (gaya merah-hitam, mockup B).

Semua fungsi di sini murni: menerima data, mengembalikan string HTML.
Teks dari luar (nama klub, label) selalu di-escape sebelum dimasukkan.
"""
from __future__ import annotations

import math
from html import escape

import pandas as pd

from src.benchmark import LABELS

MERAH, HITAM, PUTIH, ABU_TUA, ABU = "#e3001b", "#0b0b0b", "#ffffff", "#3d3d3d", "#c9c9c9"
ASAP, ABU_MOTOR = "#2a2f38", "#9a9a9a"
FONT_URL = "https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600;700&display=swap"
JUDUL = "font-family: Anton, 'Bebas Neue', Impact, sans-serif; font-weight: 400; letter-spacing: 0.02em; text-transform: uppercase"
DURASI = 2.6  # detik, lama garis grafik digambar dari kiri ke kanan

# Warna & bentuk penanda tiap algoritma: iteratif hitam kotak, rekursif merah bulat.
WARNA = {"iterative": HITAM, "recursive": MERAH}
BENTUK = {"iterative": "kotak", "recursive": "bulat"}


def format_ms(x: float) -> str:
    """Milidetik dengan 6 angka desimal dan koma sebagai pemisah desimal."""
    return f"{x:.6f}".replace(".", ",")


def _angka(x: float, desimal: int) -> str:
    return f"{x:.{desimal}f}".replace(".", ",")


# ---------------------------------------------------------------- CSS halaman

def css() -> str:
    """CSS global yang mengubah tampilan bawaan Streamlit menjadi gaya mockup B."""
    return f"""<style>
@import url('{FONT_URL}');
.stApp {{ background: {HITAM}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stAppViewContainer"]::before {{
  content: ""; position: fixed; top: -140px; right: -220px; width: 900px; height: 520px;
  background: {MERAH}; transform: rotate(-14deg); pointer-events: none; z-index: 0; }}
[data-testid="stAppViewContainer"]::after {{
  content: ""; position: fixed; bottom: 60px; left: -200px; width: 700px; height: 240px;
  background: {MERAH}; opacity: 0.9; transform: rotate(-9deg); pointer-events: none; z-index: 0; }}
[data-testid="stMain"] {{ position: relative; z-index: 1; }}
[data-testid="stMainBlockContainer"] {{ max-width: 1280px; padding-top: 2.5rem; }}
[data-testid="stHeaderActionElements"] {{ display: none; }}
a {{ color: #ff8a96; }} a:hover {{ color: {PUTIH}; }}

/* Panel pengaturan */
.st-key-panel {{
  background: {HITAM}; border: 4px solid {PUTIH}; padding: 22px 20px 34px;
  clip-path: polygon(0 0, 100% 0, 100% 100%, 0 calc(100% - 22px)); gap: 18px; }}
[data-testid="stWidgetLabel"] p {{
  font-size: 13px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: {ABU}; }}
.st-key-panel [data-testid="stSelectbox"] [role="group"],
.st-key-panel [data-testid="stNumberInputContainer"] {{
  background: {PUTIH}; color: {HITAM}; border: 3px solid {PUTIH}; border-radius: 0;
  box-shadow: 4px 4px 0 {MERAH}; font-size: 17px; font-weight: 600; }}
.st-key-panel [data-testid="stSelectbox"] [role="group"] *,
.st-key-panel [data-testid="stNumberInputContainer"] * {{ color: {HITAM}; background: transparent; font-size: 17px; font-weight: 600; }}
.st-key-panel [data-testid="stNumberInputContainer"] input {{ background: {PUTIH}; }}

/* Tombol pilihan satu kata: terang saat dipilih, redup saat tidak */
[data-testid="stButtonGroup"] [role="radiogroup"] {{ gap: 10px 8px; padding-left: 4px; flex-wrap: wrap; }}
[data-testid="stButtonGroup"] [role="radiogroup"] button {{
  min-height: 44px; padding: 0 14px; margin: 0; border-radius: 0; transform: skewX(10deg);
  background: transparent; color: #8c8c8c; border: 2px solid #3a3a3a; box-shadow: none;
  transition: background 0.15s, color 0.15s, transform 0.15s; }}
[data-testid="stButtonGroup"] [role="radiogroup"] button span, [data-testid="stButtonGroup"] [role="radiogroup"] button p {{
  font-family: Anton, Impact, sans-serif !important; font-size: 18px !important; letter-spacing: 0.04em;
  text-transform: uppercase; transform: skewX(-10deg); color: inherit; }}
[data-testid="stButtonGroup"] [role="radiogroup"] button:hover {{ color: {PUTIH}; border-color: #8c8c8c; }}
[data-testid="stButtonGroup"] [role="radiogroup"] button[aria-checked="true"] {{
  background: {PUTIH}; color: {HITAM}; border-color: {PUTIH};
  box-shadow: 4px 4px 0 {MERAH}; transform: skewX(10deg) translateY(-2px); }}
[data-testid="stButtonGroup"] [role="radiogroup"] button:focus-visible {{ outline: 3px solid {MERAH}; outline-offset: 2px; }}

/* Tombol HITUNG dan unduh */
.st-key-hitung button {{
  min-height: 52px; padding: 0 34px; background: {MERAH}; color: {PUTIH}; border: 3px solid {PUTIH};
  border-radius: 0; transform: skewX(-12deg); box-shadow: 6px 6px 0 {PUTIH}; margin-top: 4px; }}
.st-key-hitung button p {{ {JUDUL}; font-size: 26px; }}
.st-key-hitung button:hover {{ background: {PUTIH}; color: {MERAH}; border-color: {PUTIH}; box-shadow: 6px 6px 0 {MERAH}; }}
.st-key-hitung button:focus-visible {{ outline: 3px solid {PUTIH}; outline-offset: 4px; }}
.st-key-unduh button {{
  min-height: 46px; padding: 0 22px; background: {HITAM}; color: {PUTIH}; border: 3px solid {PUTIH};
  border-radius: 0; transform: skewX(-12deg); }}
.st-key-unduh button p {{ {JUDUL}; font-size: 20px; white-space: nowrap; }}
.st-key-unduh button:hover {{ background: {PUTIH}; color: {HITAM}; }}

/* Kotak centang di bawah grafik dan expander */
[data-testid="stCheckbox"] label p {{ font-size: 16px; font-weight: 600; color: {PUTIH}; }}
[data-testid="stExpander"] details {{ border: 2px solid {PUTIH}; border-radius: 0; background: {HITAM}; }}
[data-testid="stExpander"] summary p {{ font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }}
[data-testid="stCaptionContainer"] p {{ color: {ABU}; }}

/* Tabel waktu hitung */
.tabel-wrap {{ overflow-x: auto; }}
.tabel {{ width: 100%; border-collapse: separate; border-spacing: 0; background: {PUTIH}; color: {HITAM}; font-size: 16px; }}
.tabel th[scope="col"] {{ text-align: right; padding: 12px 14px; background: {HITAM}; color: {PUTIH};
  font-size: 13px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; border: 0; }}
.tabel th[scope="col"]:first-child {{ text-align: left; }}
.tabel td, .tabel th[scope="row"] {{ padding: 10px 14px; border: 0; border-bottom: 2px solid {HITAM}; text-align: right; }}
.tabel th[scope="row"] {{ text-align: left; {JUDUL}; font-size: 20px; }}
.tabel tbody tr:nth-child(even) > * {{ background: #f1f1f1; }}
.tabel tbody tr:last-child > * {{ border-bottom: 0; }}

@media (prefers-reduced-motion: reduce) {{
  [data-testid="stButtonGroup"] [role="radiogroup"] button {{ transition: none; }} }}
</style>"""


# ---------------------------------------------------------------- potongan kecil

def label(teks: str, warna: str = ABU) -> str:
    return (f'<span style="font-size: 13px; font-weight: 700; letter-spacing: 0.12em; '
            f'text-transform: uppercase; color: {warna}">{escape(teks)}</span>')


def _tag(teks: str, latar: str, tulisan: str) -> str:
    return (f'<span style="display: inline-block; padding: 6px 16px 4px; background: {latar}; color: {tulisan}; '
            f'transform: skewX(-12deg); {JUDUL}; font-size: 24px; line-height: 1.1">'
            f'<span style="display: inline-block; transform: skewX(12deg)">{escape(teks)}</span></span>')


def kepala(judul: str, sumber_url: str, sumber_teks: str, tag: list[str]) -> str:
    """Judul miring berlatar putih, tautan sumber data, dan label edisi/jumlah."""
    tags = "".join(_tag(t, HITAM if i % 2 == 0 else PUTIH, PUTIH if i % 2 == 0 else HITAM)
                   for i, t in enumerate(tag))
    return (
        f'<div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 20px; margin-bottom: 12px">'
        f'<div style="display: flex; flex-direction: column; gap: 10px; max-width: 760px">'
        f'<div style="align-self: flex-start; background: {PUTIH}; color: {HITAM}; padding: 10px 28px 8px 22px; '
        f'transform: rotate(-2deg); box-shadow: 8px 8px 0 {MERAH}">'
        f'<h1 style="margin: 0; padding: 0; color: {HITAM}; {JUDUL}; font-size: clamp(32px, 4.4vw, 52px); line-height: 1.05">{escape(judul)}</h1></div>'
        f'<p style="margin: 8px 0 0; font-size: 15px; color: {ABU}">Sumber data: '
        f'<a href="{escape(sumber_url)}" target="_blank">{escape(sumber_teks)}</a></p></div>'
        f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">{tags}</div></div>'
    )


def pita_hasil(angka: str, judul: str, keterangan: str) -> str:
    """Pita merah miring berlapis untuk angka jumlah susunan."""
    # Huruf Anton kira-kira 0,5em per karakter: ukuran mengikuti lebar pita agar angka muat satu baris,
    # dengan batas 72px untuk angka pendek dan 28px untuk angka sangat panjang (lalu boleh terlipat).
    ukuran = f"clamp(28px, {190 / max(len(angka), 1):.2f}cqw, 72px)"
    return (
        f'<div style="position: relative; padding: 22px 18px 18px 6px; margin-bottom: 8px">'
        f'<section style="background: {MERAH}; color: {PUTIH}; padding: 34px 34px 26px; transform: rotate(-1.5deg); '
        f'box-shadow: 0 0 0 5px {PUTIH}, 16px 16px 0 5px {HITAM}; container-type: inline-size; display: flex; flex-direction: column; gap: 8px">'
        f'<span style="{JUDUL}; font-size: {ukuran}; line-height: 1.05; overflow-wrap: anywhere">{escape(angka)}</span>'
        f'<span style="font-size: 18px; font-weight: 600">{escape(keterangan)}</span></section>'
        f'<span style="position: absolute; top: 0; left: 26px; display: inline-block; padding: 8px 18px 6px; '
        f'background: {HITAM}; color: {PUTIH}; border: 3px solid {PUTIH}; transform: rotate(-4deg) skewX(-10deg); '
        f'font-size: 14px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase">{escape(judul)}</span></div>'
    )


def chip_waktu(judul: str, nilai_ms: float, gelap: bool) -> str:
    """Kotak miring berisi satu angka waktu hitung."""
    if gelap:
        gaya, warna_label = f"background: {HITAM}; color: {PUTIH}; border: 3px solid {MERAH}; border-left: 10px solid {MERAH}", ABU
    else:
        gaya, warna_label = f"background: {PUTIH}; color: {HITAM}; border-left: 10px solid {HITAM}", ABU_TUA
    return (
        f'<div style="{gaya}; padding: 14px 22px; transform: skewX(-8deg); margin: 4px 6px 14px">'
        f'<div style="transform: skewX(8deg); display: flex; flex-direction: column; gap: 2px">'
        f'{label(judul, warna_label)}<span style="{JUDUL}; font-size: 34px; line-height: 1.05">{format_ms(nilai_ms)} ms</span>'
        f'</div></div>'
    )


def judul_bagian(teks: str) -> str:
    """Judul bagian berlatar putih yang sedikit miring."""
    return (f'<h2 style="display: inline-block; margin: 12px 0 6px; background: {PUTIH}; color: {HITAM}; '
            f'padding: 6px 22px 4px; transform: rotate(-1.5deg); {JUDUL}; font-size: 30px; line-height: 1.1">'
            f'{escape(teks)}</h2>')


def tabel_html(df: pd.DataFrame) -> str:
    """Tabel waktu hitung. Kolom algoritma yang tidak dijalankan (semua NaN) tidak ditampilkan."""
    kolom = [("n", "Jumlah pemain (n)", None)]
    for nama, judul in (("iterative_ms", "Waktu iteratif (ms)"), ("recursive_ms", "Waktu rekursif (ms)")):
        if df[nama].notna().any():
            kolom.append((nama, judul, 6))
    if df["ratio"].notna().any():
        kolom.append(("ratio", "Perbandingan waktu (iteratif ÷ rekursif)", 3))
    perkalian = "iterative_multiplications" if df["iterative_ms"].notna().any() else "recursive_multiplications"
    kolom.append((perkalian, "Jumlah perkalian", None))

    kepala_tabel = "".join(f'<th scope="col">{escape(j)}</th>' for _, j, _ in kolom)
    baris = ""
    for _, r in df.iterrows():
        sel = f'<th scope="row">{int(r["n"])}</th>'
        for nama, _, desimal in kolom[1:]:
            sel += f"<td>{_angka(r[nama], desimal) if desimal is not None else int(r[nama])}</td>"
        baris += f"<tr>{sel}</tr>"
    return (f'<div class="tabel-wrap"><table class="tabel"><thead><tr>{kepala_tabel}</tr></thead>'
            f"<tbody>{baris}</tbody></table></div>")


# ---------------------------------------------------------------- motor GP

def _roda(cx: int, cy: int, cakram: int) -> str:
    jari = "".join(
        f'<line x1="{cx}" y1="{cy}" x2="{cx + 17 * c:.1f}" y2="{cy + 17 * s:.1f}" stroke="{MERAH}" stroke-width="3"></line>'
        for c, s in ((1, 0), (-0.5, 0.866), (-0.5, -0.866)))
    return (f'<circle cx="{cx}" cy="{cy}" r="24" fill="{HITAM}"></circle>'
            f'<circle cx="{cx}" cy="{cy}" r="19" fill="{ASAP}" stroke="{PUTIH}" stroke-width="2"></circle>'
            f'<g class="putar"><circle cx="{cx}" cy="{cy}" r="19" fill="none"></circle>'
            f'<circle cx="{cx}" cy="{cy}" r="{cakram}" fill="none" stroke="{ABU_MOTOR}" stroke-width="3" stroke-dasharray="2 2"></circle>{jari}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="4" fill="{PUTIH}" stroke="{HITAM}" stroke-width="2"></circle>')


def motor(uid: str, utama: str, aksen: str) -> str:
    """Motor balap tampak samping bergaya stiker (kotak 0..200 x 0..120, menghadap kanan)."""
    o = f'stroke="{HITAM}" stroke-width="2.5" stroke-linejoin="round"'
    badan = "".join([
        f'<polygon points="62,66 22,58 20,66 26,70 60,76" fill="{ABU_MOTOR}" {o}></polygon><polygon points="22,58 14,57 14,67 20,66" fill="{HITAM}"></polygon>',
        f'<polygon points="45,90 96,76 100,86 48,96" fill="{HITAM}" {o}></polygon>',
        f'<polygon points="137,44 145,42 164,90 156,92" fill="{ABU_MOTOR}" {o}></polygon>',
        _roda(45, 92, 10), _roda(160, 92, 13),
        f'<rect x="150" y="76" width="10" height="7" fill="{MERAH}" {o}></rect>',
        f'<polygon points="24,44 74,50 82,62 42,62" fill="{utama}" {o}></polygon><polygon points="30,48 60,51 56,56 34,55" fill="{PUTIH}"></polygon>',
        f'<polygon points="84,60 150,50 168,60 152,84 102,86 88,78" fill="{utama}" {o}></polygon>',
        f'<polygon points="96,62 150,52 158,58 104,70" fill="{PUTIH}"></polygon><polygon points="100,74 150,64 152,70 104,80" fill="{aksen}"></polygon>',
        f'<polygon points="92,48 126,36 140,46 110,58" fill="{HITAM}" {o}></polygon>',
        f'<polygon points="136,38 172,48 178,57 150,60" fill="{utama}" {o}></polygon><polygon points="166,50 176,55 168,56" fill="{PUTIH}"></polygon>',
        f'<polygon points="136,38 148,24 160,30 150,44" fill="{ASAP}" {o}></polygon><polygon points="146,28 152,26 144,38" fill="{PUTIH}" opacity="0.8"></polygon>',
        f'<ellipse cx="124" cy="72" rx="12" ry="9" fill="{PUTIH}" {o}></ellipse>'
        f'<text x="124" y="77" font-size="13" font-family="Anton, Impact, sans-serif" text-anchor="middle" fill="{HITAM}">17</text>',
        f'<polygon points="80,48 108,56 104,66 78,58" fill="{HITAM}" {o}></polygon><polygon points="104,60 92,80 84,77 97,58" fill="{HITAM}" {o}></polygon>'
        f'<polygon points="84,77 96,80 94,86 80,83" fill="{PUTIH}" {o}></polygon>'
        f'<polygon points="76,46 122,32 136,40 96,56" fill="{HITAM}" {o}></polygon><polygon points="86,47 123,36 127,39 90,51" fill="{MERAH}"></polygon>'
        f'<polygon points="120,36 142,44 138,50 116,42" fill="{HITAM}" {o}></polygon><rect x="136" y="40" width="8" height="7" fill="{PUTIH}" {o}></rect>'
        f'<circle cx="134" cy="31" r="12" fill="{PUTIH}" {o}></circle><path d="M123,27 Q134,17 146,25" stroke="{MERAH}" stroke-width="4" fill="none"></path>'
        f'<polygon points="136,29 147,29 145,37 135,36" fill="{ASAP}" {o}></polygon>',
    ])
    pola = (f'<defs><pattern id="ht{uid}" width="6" height="6" patternUnits="userSpaceOnUse">'
            f'<circle cx="3" cy="3" r="1.3" fill="{HITAM}" opacity="0.35"></circle></pattern></defs>')
    garis_laju = "".join(f'<polygon points="{x},{y} {x - w},{y + 2} {x},{y + 5}" fill="{c}"></polygon>'
                         for x, y, w, c in ((16, 40, 40, HITAM), (18, 52, 56, MERAH), (12, 76, 46, HITAM), (20, 88, 34, MERAH)))
    api = (f'<g class="api"><polygon points="14,57 -10,62 14,67" fill="{MERAH}" {o}></polygon>'
           f'<polygon points="14,59 0,62 14,65" fill="{PUTIH}"></polygon></g>')
    titik_raster = (f'<polygon points="84,60 150,50 168,60 152,84 102,86 88,78" fill="url(#ht{uid})"></polygon>'
                    f'<polygon points="24,44 74,50 82,62 42,62" fill="url(#ht{uid})"></polygon>')
    tepi = f'<g stroke="{PUTIH}" stroke-width="12" stroke-linejoin="round" fill="{PUTIH}">{badan}</g>'
    return pola + garis_laju + api + tepi + badan + titik_raster


# ---------------------------------------------------------------- grafik balap

L, R, T, B, LEBAR, TINGGI = 66, 20, 20, 48, 760, 300


def _ticks_linear(maks: float) -> list[float]:
    """3-6 garis bantu 'bulat' dari 0 sampai sedikit di atas maks."""
    kasar = maks / 4
    pangkat = 10 ** math.floor(math.log10(kasar))
    langkah = next(k * pangkat for k in (1, 2, 2.5, 5, 10) if k * pangkat >= kasar)
    return [i * langkah for i in range(int(math.ceil(maks / langkah)) + 1)]


def _ticks_log(lo: float, hi: float) -> list[float]:
    """Nilai 1-2-5 x 10^k di dalam rentang [lo, hi]; hanya 10^k bila rentangnya lebih dari 3 dekade."""
    pengali = (1,) if math.log10(hi / lo) > 3 else (1, 2, 5)
    out = []
    for k in range(math.floor(math.log10(lo)), math.ceil(math.log10(hi)) + 1):
        out += [m * 10 ** k for m in pengali if lo <= m * 10 ** k <= hi]
    return out


def _desimal(ticks: list[float]) -> int:
    """Jumlah desimal terkecil (maks. 6) yang menulis semua nilai tick dengan tepat."""
    return next((d for d in range(7) if all(abs(round(v, d) - v) < 1e-12 for v in ticks)), 6)


JARAK_TICK_X = 40  # px minimal antar label sumbu x agar tidak bertumpuk


def _pilih_tick_x(ns: list[int], fx) -> list[int]:
    """Label sumbu x pada n terukur, dilewati bila terlalu dekat; n pertama dan terakhir selalu ada."""
    pilih = [ns[0]]
    for n in ns[1:]:
        if fx(n) - fx(pilih[-1]) >= JARAK_TICK_X:
            pilih.append(n)
    if pilih[-1] != ns[-1]:
        if len(pilih) > 1 and fx(ns[-1]) - fx(pilih[-1]) < JARAK_TICK_X:
            pilih.pop()
        pilih.append(ns[-1])
    return pilih


def grafik_kosong() -> str:
    """Panel grafik sebelum tombol HITUNG ditekan."""
    svg = (f'<svg viewBox="0 0 {LEBAR} {TINGGI}" role="img" aria-label="Grafik belum ada. Tekan tombol Hitung untuk mulai.">'
           + "".join(f'<line x1="{L}" x2="{LEBAR - R}" y1="{y}" y2="{y}" stroke="#dcdcdc"></line>' for y in (T, 97, 175, TINGGI - B))
           + f'<text x="{(LEBAR + L) / 2:.0f}" y="{TINGGI / 2:.0f}" fill="{ABU_TUA}" font-size="24" font-weight="700" '
             f'text-anchor="middle" letter-spacing="2">TEKAN HITUNG UNTUK MULAI</text></svg>')
    return _dokumen(svg, "")


def grafik_balap(df: pd.DataFrame, algoritma: tuple[str, ...], acuan: bool = True,
                 berlipat: bool = False, animasi: bool = True) -> str:
    """Dokumen HTML grafik waktu hitung vs n.

    Jika `animasi`, garis digambar dari kiri ke kanan selama DURASI detik sambil
    dibawa motor balap; motor menghilang setelah sampai ujung kanan.
    `berlipat` memakai sumbu berskala log (10, 100, 1000, ...).
    """
    if df.empty:
        return grafik_kosong()
    ns = [int(n) for n in df["n"]]
    seri = {nama: [float(v) for v in df[f"{nama}_ms"]] for nama in algoritma}
    konst = {nama: seri[nama][-1] / ns[-1] for nama in algoritma}  # c pada garis acuan c·n

    nilai_y = [v for vs in seri.values() for v in vs]
    if acuan:
        nilai_y += [konst[a] * n for a in algoritma for n in (ns[0], ns[-1])]

    if berlipat:
        x_lo, x_hi = (ns[0] / 1.25, ns[-1] * 1.25) if ns[0] == ns[-1] else (ns[0], ns[-1])
        y_lo, y_hi = min(nilai_y) / 1.3, max(nilai_y) * 1.3
        fx = lambda n: L + (math.log10(n) - math.log10(x_lo)) / (math.log10(x_hi) - math.log10(x_lo)) * (LEBAR - L - R)
        fy = lambda v: T + (1 - (math.log10(v) - math.log10(y_lo)) / (math.log10(y_hi) - math.log10(y_lo))) * (TINGGI - T - B)
        ticks_y = _ticks_log(y_lo, y_hi)
    else:
        x_lo, x_hi = (ns[0] - 1, ns[-1] + 1) if ns[0] == ns[-1] else (ns[0], ns[-1])
        ticks_y = _ticks_linear(max(nilai_y) * 1.05)
        y_hi = ticks_y[-1]
        fx = lambda n: L + (n - x_lo) / (x_hi - x_lo) * (LEBAR - L - R)
        fy = lambda v: T + (1 - v / y_hi) * (TINGGI - T - B)

    bantu = "".join(
        f'<line x1="{L}" x2="{LEBAR - R}" y1="{fy(v):.1f}" y2="{fy(v):.1f}" stroke="#dcdcdc"></line>'
        f'<text x="{L - 8}" y="{fy(v) + 4:.1f}" fill="{ABU_TUA}" font-size="12" text-anchor="end">{_angka(v, _desimal([v] if berlipat else ticks_y))}</text>'
        for v in ticks_y)
    sumbu_x = "".join(f'<text x="{fx(n):.1f}" y="{TINGGI - B + 20}" fill="{ABU_TUA}" font-size="12" text-anchor="middle">{n}</text>'
                      for n in _pilih_tick_x(ns, fx))
    teks_sumbu = (f'<text x="{(LEBAR + L) / 2:.0f}" y="{TINGGI - 6}" fill="{ABU_TUA}" font-size="13" text-anchor="middle">'
                  f'Jumlah pemain dalam skuad (n)</text>'
                  f'<text transform="translate(14 {(TINGGI - B + T) / 2:.0f}) rotate(-90)" fill="{ABU_TUA}" font-size="13" '
                  f'text-anchor="middle">Waktu satu kali hitung (ms)</text>')

    def titik_tunda(vs: list[float]) -> list[float]:
        """Waktu (detik) ketika garis yang sedang digambar sampai di tiap titik."""
        p = [(fx(n), fy(v)) for n, v in zip(ns, vs)]
        seg = [math.dist(p[i], p[i + 1]) for i in range(len(p) - 1)]
        total, jalan, out = sum(seg) or 1.0, 0.0, [0.0]
        for d in seg:
            jalan += d
            out.append(jalan / total * DURASI)
        return out

    garis_acuan, garis, titik, motor_motor = "", "", "", ""
    for nama in algoritma:
        warna, vs = WARNA[nama], seri[nama]
        if acuan:
            c = konst[nama]
            garis_acuan += (f'<line class="acuan" x1="{fx(ns[0]):.1f}" y1="{fy(c * ns[0]):.1f}" x2="{fx(ns[-1]):.1f}" '
                            f'y2="{fy(c * ns[-1]):.1f}" stroke="{warna}" stroke-width="2" stroke-dasharray="7 6" opacity="0.55"></line>')
        jalur = "M " + " L ".join(f"{fx(n):.1f},{fy(v):.1f}" for n, v in zip(ns, vs))
        kelas = ' class="draw" pathLength="1"' if animasi else ""
        garis += f'<path{kelas} d="{jalur}" fill="none" stroke="{warna}" stroke-width="3"></path>'
        for (n, v), tunda in zip(zip(ns, vs), titik_tunda(vs)):
            x, y = fx(n), fy(v)
            tanda = (f'<rect x="{x - 4.5:.1f}" y="{y - 4.5:.1f}" width="9" height="9" fill="{warna}" stroke="{PUTIH}" stroke-width="2"></rect>'
                     if BENTUK[nama] == "kotak" else
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{warna}" stroke="{PUTIH}" stroke-width="2"></circle>')
            titik += (f'<g class="titik" style="animation-delay: {tunda:.2f}s">'
                      f'<title>{LABELS[nama]}: {n} pemain, {format_ms(v)} ms</title>{tanda}'
                      f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="transparent"></circle></g>')
        if animasi:
            utama, aksen = (HITAM, MERAH) if nama == "iterative" else (MERAH, HITAM)
            motor_motor += (f'<g class="bike"><g transform="translate(-40,-46) scale(0.4)">{motor(nama, utama, aksen)}</g>'
                            f'<animateMotion dur="{DURASI}s" fill="freeze" rotate="auto" path="{jalur}"></animateMotion></g>')

    ringkas = ", ".join(f"{LABELS[a]} {format_ms(seri[a][-1])} ms pada {ns[-1]} pemain" for a in algoritma)
    svg = (f'<svg viewBox="0 0 {LEBAR} {TINGGI}" class="{"anim" if animasi else ""}" role="img" '
           f'aria-label="Grafik waktu hitung terhadap jumlah pemain. {escape(ringkas)}.">'
           f"{bantu}{sumbu_x}{teks_sumbu}{garis_acuan}{garis}{titik}{motor_motor}</svg>")

    def legenda_garis(teks: str, gaya: str) -> str:
        return (f'<span class="leg"><span style="width: 26px; height: 0; border-top: {gaya}"></span>{escape(teks)}</span>')
    legenda = "".join(legenda_garis(f"{LABELS[a]} ({BENTUK[a]})", f"3px solid {WARNA[a]}") for a in algoritma)
    if acuan:
        legenda += legenda_garis("Acuan O(n)", f"2px dashed {ABU_TUA}")
    if animasi:
        motor_teks = {"iterative": "motor hitam membawa garis iteratif", "recursive": "motor merah membawa garis rekursif"}
        legenda += f'<span class="catatan">{escape(", ".join(motor_teks[a] for a in algoritma).capitalize())}.</span>'
    return _dokumen(svg, legenda)


def _dokumen(svg: str, legenda: str) -> str:
    """Bungkus SVG menjadi dokumen HTML utuh untuk st.components.v1.html."""
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<link rel="stylesheet" href="{FONT_URL}">
<style>
html, body {{ margin: 0; height: 100%; overflow: hidden; background: transparent;
  font-family: 'Barlow Condensed', 'Arial Narrow', sans-serif; }}
.panel {{ background: {PUTIH}; color: {HITAM}; padding: 22px 24px 18px; margin: 0 12px 12px 0;
  height: calc(100% - 12px); box-sizing: border-box;
  box-shadow: 10px 10px 0 {MERAH}; display: flex; flex-direction: column; gap: 10px; }}
h2 {{ margin: 0; {JUDUL}; font-size: 28px; line-height: 1; }}
svg {{ flex: 1 1 auto; min-height: 0; width: 100%; height: 100%; display: block; overflow: visible; }}
.legenda {{ display: flex; flex-wrap: wrap; gap: 8px 22px; font-size: 15px; font-weight: 600; }}
.leg {{ display: flex; align-items: center; gap: 8px; }}
.catatan {{ color: {ABU_TUA}; font-weight: 500; }}
.anim .draw {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: gambar {DURASI}s linear forwards; }}
.anim .titik {{ opacity: 0; animation: muncul 0.25s ease-out forwards; }}
.anim .acuan {{ opacity: 0; animation: muncul 0.6s ease-out {DURASI}s forwards; }}
.bike {{ animation: hilang 0.35s ease-in {DURASI}s forwards; }}
.api {{ animation: kedip 0.18s steps(2) infinite; }}
.putar {{ transform-box: fill-box; transform-origin: center; animation: putar 0.35s linear infinite; }}
@keyframes gambar {{ to {{ stroke-dashoffset: 0; }} }}
@keyframes muncul {{ to {{ opacity: 1; }} }}
@keyframes hilang {{ to {{ opacity: 0; visibility: hidden; }} }}
@keyframes kedip {{ 50% {{ opacity: 0.35; }} }}
@keyframes putar {{ to {{ transform: rotate(360deg); }} }}
@media (prefers-reduced-motion: reduce) {{
  .anim .draw {{ animation: none; stroke-dashoffset: 0; }}
  .anim .titik, .anim .acuan {{ animation: none; opacity: 1; }}
  .bike {{ display: none; }} .api, .putar {{ animation: none; }} }}
</style></head><body>
<div class="panel"><h2>Waktu hitung terhadap jumlah pemain</h2>{svg}<div class="legenda">{legenda}</div></div>
</body></html>"""
