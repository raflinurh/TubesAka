"""Ekspor data asli FIFA dan hasil benchmark Python ke JSON untuk versi web statis (folder web/).

Pemakaian:
    python scripts/export_web.py                  # edisi terbaru yang tersedia
    python scripts/export_web.py --edition FIFA17

Hasil: web/data/<edisi>.json dan web/data/edisi.json (daftar edisi).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.benchmark import CSV_COLUMNS  # noqa: E402
from src.preprocess import available_editions, load_players, squad_sizes  # noqa: E402

WEB_DATA = ROOT / "web" / "data"
RESULTS_DIR = ROOT / "results"
KAGGLE_URL = "https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database"
KOLOM_PEMAIN = ["Name", "Position", "Overall", "Age", "Nationality"]


def _bersih(nilai):
    """Nilai JSON: NaN menjadi null, angka numpy menjadi angka Python."""
    if isinstance(nilai, float) and math.isnan(nilai):
        return None
    if hasattr(nilai, "item"):
        nilai = nilai.item()
        if isinstance(nilai, float) and math.isnan(nilai):
            return None
    return nilai


def _baris(df: pd.DataFrame, kolom: list[str]) -> list[dict]:
    return [{k: _bersih(r[k]) for k in kolom} for _, r in df.iterrows()]


def buat_data_web(edition: str) -> dict:
    """Kumpulkan semua data yang dibutuhkan halaman web untuk satu edisi."""
    df = load_players(edition)
    skuad = squad_sizes(df)
    pemain = {
        nama: [[_bersih(v) for v in baris] for baris in grup[KOLOM_PEMAIN].itertuples(index=False)]
        for nama, grup in df.dropna(subset=["Club"]).groupby("Club", sort=False)
    }
    python = {}
    for nama in ("squad", "scale"):
        path = RESULTS_DIR / f"benchmark_{nama}.csv"
        python[nama] = _baris(pd.read_csv(path), CSV_COLUMNS) if path.exists() else []
    return {
        "edisi": edition,
        "sumber": KAGGLE_URL,
        "jumlah_pemain": len(df),
        "jumlah_klub": len(skuad),
        "klub": [[nama, int(n)] for nama, n in skuad.items()],
        "pemain": pemain,
        "contoh": _baris(df.head(20), list(df.columns)),
        "python": python,
    }


def main() -> None:
    editions = available_editions()
    if not editions:
        sys.exit("Belum ada data/processed. Jalankan dulu: python src/preprocess.py")
    parser = argparse.ArgumentParser(description="Ekspor data untuk versi web statis.")
    parser.add_argument("--edition", choices=editions, default=editions[0])
    args = parser.parse_args()

    WEB_DATA.mkdir(parents=True, exist_ok=True)
    data = buat_data_web(args.edition)
    out = WEB_DATA / f"{args.edition.lower()}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")), encoding="utf-8")
    (WEB_DATA / "edisi.json").write_text(json.dumps(editions), encoding="utf-8")
    print(f"-> {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
