"""Tes potongan HTML tampilan (gaya mockup B)."""
import math
import re

import pandas as pd
import pytest

from src.tampilan import (
    chip_waktu, format_ms, grafik_balap, grafik_kosong, pita_hasil, tabel_html,
)


def _df(ns, iteratif=True, rekursif=True):
    data = {"n": ns}
    data["iterative_ms"] = [0.001 * n for n in ns] if iteratif else [math.nan] * len(ns)
    data["recursive_ms"] = [0.002 * n for n in ns] if rekursif else [math.nan] * len(ns)
    data["ratio"] = [0.5 if iteratif and rekursif else math.nan] * len(ns)
    data["iterative_multiplications"] = [2 * n - 13 for n in ns]
    data["recursive_multiplications"] = [2 * n - 13 for n in ns]
    return pd.DataFrame(data)


def _rusak(html):
    """Ada angka tidak valid (nan/inf) di dalam HTML?"""
    return re.search(r"\b(nan|-?inf)\b", html, re.IGNORECASE) is not None


def test_format_ms_memakai_koma_desimal():
    assert format_ms(0.006317) == "0,006317"
    assert format_ms(1.188272) == "1,188272"


def test_grafik_dua_algoritma_punya_dua_motor_dan_semua_titik():
    html = grafik_balap(_df([18, 25, 33]), ("iterative", "recursive"))
    assert html.count("<animateMotion") == 2
    assert html.count('class="draw"') == 2
    assert html.count('class="titik"') == 6


def test_grafik_satu_algoritma_satu_motor_tanpa_nan():
    html = grafik_balap(_df([18, 25, 33], rekursif=False), ("iterative",))
    assert html.count("<animateMotion") == 1
    assert not _rusak(html)


def test_grafik_tanpa_animasi_tidak_ada_motor():
    html = grafik_balap(_df([18, 25, 33]), ("iterative", "recursive"), animasi=False)
    assert "<animateMotion" not in html
    assert 'class="draw"' not in html
    assert html.count('class="titik"') == 6


def test_grafik_garis_acuan_bisa_dimatikan():
    df = _df([18, 25, 33])
    assert 'class="acuan"' in grafik_balap(df, ("iterative",))
    assert 'class="acuan"' not in grafik_balap(df, ("iterative",), acuan=False)


@pytest.mark.parametrize("berlipat", [False, True])
def test_grafik_satu_titik_tidak_error(berlipat):
    html = grafik_balap(_df([11]), ("iterative", "recursive"), berlipat=berlipat)
    assert not _rusak(html)
    assert html.count('class="titik"') == 2


def test_grafik_skala_berlipat_tanpa_nilai_rusak():
    html = grafik_balap(_df([100, 200, 500, 1000]), ("iterative", "recursive"), berlipat=True)
    assert not _rusak(html)
    assert ">1000<" in html


def test_grafik_titik_punya_keterangan_hover():
    html = grafik_balap(_df([18]), ("iterative",))
    assert "<title>Faktorial Iteratif: 18 pemain, 0,018000 ms</title>" in html


def test_grafik_kosong_mengajak_menekan_hitung():
    assert "TEKAN HITUNG UNTUK MULAI" in grafik_kosong()


def test_pita_hasil_meng_escape_teks():
    html = pita_hasil("24", "Klub <A&B>", "keterangan")
    assert "Klub &lt;A&amp;B&gt;" in html
    assert "<A&B>" not in html


def test_chip_waktu_menampilkan_label_dan_nilai():
    html = chip_waktu("Waktu iteratif (n = 33)", 0.006317, gelap=False)
    assert "Waktu iteratif (n = 33)" in html and "0,006317 ms" in html


def test_tabel_menyembunyikan_kolom_algoritma_yang_tidak_dijalankan():
    html = tabel_html(_df([18, 33], rekursif=False))
    assert "Waktu iteratif (ms)" in html
    assert "Waktu rekursif (ms)" not in html
    assert html.count("<tr>") == 3  # 1 header + 2 baris


def test_label_sumbu_y_tanpa_nol_berlebih():
    html = grafik_balap(_df([18, 25, 33]), ("iterative",), acuan=False)  # maks 0,033 ms
    assert ">0,01<" in html and ">0,010<" not in html


def test_label_sumbu_x_tidak_bertumpuk_pada_skala_lebar():
    html = grafik_balap(_df([1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10_000]), ("iterative",))
    xs = [float(x) for x in re.findall(r'<text x="([\d.]+)" y="27\d" fill="#3d3d3d" font-size="12" text-anchor="middle">', html)]
    assert ">10000<" in html
    assert all(b - a >= 36 for a, b in zip(xs, xs[1:]))


def test_sumbu_y_berlipat_label_ringkas_dan_tidak_rapat():
    ns = [1, 10, 100, 1000, 10_000]
    df = pd.DataFrame({"n": ns, "iterative_ms": [0.0003 * n ** 1.3 for n in ns],
                       "recursive_ms": [0.0004 * n ** 1.3 for n in ns]})
    html = grafik_balap(df, ("iterative", "recursive"), berlipat=True)
    label = re.findall(r'text-anchor="end">([^<]+)<', html)
    assert len(label) <= 9
    assert not any(re.search(r",\d*0$", t) for t in label)


def test_grafik_tanpa_data_menjadi_grafik_kosong():
    kosong = pd.DataFrame(columns=["n", "iterative_ms", "recursive_ms", "ratio",
                                   "iterative_multiplications", "recursive_multiplications"])
    assert "TEKAN HITUNG UNTUK MULAI" in grafik_balap(kosong, ("iterative", "recursive"))
