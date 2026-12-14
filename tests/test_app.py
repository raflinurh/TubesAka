"""Tes aplikasi Streamlit lewat AppTest (tanpa browser)."""
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.benchmark import CSV_COLUMNS
from src.preprocess import available_editions

APP = str(Path(__file__).resolve().parent.parent / "app.py")
pytestmark = pytest.mark.skipif(not available_editions(), reason="data/processed belum ada")


def _teks(at) -> str:
    return " ".join([m.value for m in at.markdown] + [w.value for w in at.warning])


def test_hasil_dari_edisi_lain_tidak_ditampilkan():
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["hasil"] = {"edisi": "FIFA99", "n": 33, "klub": "Klub Lama", "df": None,
                                 "algoritma": ("iterative",), "nomor": 1}
    at.run()
    assert not at.exception
    assert "Klub Lama" not in _teks(at)
    assert "Pilih skuad di panel Pengaturan" in _teks(at)


def test_hasil_tanpa_baris_waktu_tidak_error():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.session_state["hasil"] = {"edisi": available_editions()[0], "n": None, "klub": None,
                                 "df": pd.DataFrame(columns=CSV_COLUMNS),
                                 "algoritma": ("iterative", "recursive"), "nomor": 1}
    at.run()
    assert not at.exception
    assert "Tidak ada ukuran skuad yang bisa diukur" in _teks(at)
