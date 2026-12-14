"""Tes ekspor data asli FIFA + hasil benchmark Python ke JSON untuk versi web statis."""
import json

import pandas as pd
import pytest

from scripts.export_web import buat_data_web
from src.preprocess import available_editions, load_players, squad_sizes

pytestmark = pytest.mark.skipif(not available_editions(), reason="data/processed belum ada")


@pytest.fixture(scope="module")
def data():
    return buat_data_web(available_editions()[0])


def test_ringkasan_dataset(data):
    df = load_players(data["edisi"])
    assert data["jumlah_pemain"] == len(df)
    assert data["jumlah_klub"] == len(squad_sizes(df))


def test_klub_urut_terbesar_dan_cocok_dengan_data(data):
    skuad = squad_sizes(load_players(data["edisi"]))
    assert data["klub"] == [[nama, int(n)] for nama, n in skuad.items()]


def test_pemain_per_klub_lengkap(data):
    for nama, n in data["klub"][:5]:
        assert len(data["pemain"][nama]) == n
        assert len(data["pemain"][nama][0]) == 5  # Nama, Posisi, Rating, Umur, Negara


def test_contoh_20_baris(data):
    assert len(data["contoh"]) == 20


def test_hasil_python_sama_dengan_csv(data):
    for nama in ("squad", "scale"):
        csv = pd.read_csv(f"results/benchmark_{nama}.csv")
        assert [r["n"] for r in data["python"][nama]] == csv["n"].tolist()
        assert data["python"][nama][-1]["recursive_ms"] == pytest.approx(csv["recursive_ms"].iloc[-1])


def test_json_valid_tanpa_nan(data):
    json.dumps(data, allow_nan=False, ensure_ascii=False)
