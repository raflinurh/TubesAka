"""Pembersihan dataset FIFA (Kaggle: bryanb/fifa-player-stats-database).

Input : data/raw/FIFAxx_official_data.csv
Output: data/processed/players_fifaxx.csv

Pemakaian:
    python src/preprocess.py            # semua edisi FIFA17–FIFA23 yang tersedia
    python src/preprocess.py --edition FIFA17
"""
from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
EDITIONS = [f"FIFA{year}" for year in range(17, 24)]

# Nama kolom di file asli sama dengan nama target (hasil inspeksi FIFA17_official_data.csv).
TARGET_COLUMNS = [
    "Name", "Age", "Nationality", "Club", "Position",
    "Overall", "Potential", "Value", "Wage",
]

_SATUAN = {"K": 1e3, "M": 1e6, "B": 1e9}
_HTML_TAG = re.compile(r"<[^>]+>")
# Angka dengan pemisah ribuan koma opsional dan desimal opsional, diikuti satuan K/M/B.
_ANGKA_UANG = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*([KMB]?)", re.IGNORECASE)


def parse_money(value) -> float:
    """Ubah string uang seperti "€110.5M", "€500K", "€0" menjadi float (euro).

    Nilai kosong/NaN/tidak terbaca menjadi NaN; angka dikembalikan sebagai float.
    """
    if value is None:
        return math.nan
    if isinstance(value, (int, float)):
        return float(value)
    cocok = _ANGKA_UANG.fullmatch(re.sub(r"^[^\d]*", "", str(value).strip()))
    if not cocok:
        return math.nan
    angka, satuan = cocok.groups()
    return float(angka.replace(",", "")) * _SATUAN.get(satuan.upper(), 1.0)


def clean_edition(raw_path: Path) -> tuple[pd.DataFrame, int, int]:
    """Bersihkan satu file edisi; kembalikan (dataframe, baris sebelum, baris sesudah)."""
    df = pd.read_csv(raw_path, encoding="utf-8", low_memory=False)
    before = len(df)

    df = df.dropna(subset=["Name", "Overall", "Potential"])
    if "ID" in df.columns:
        df = df.drop_duplicates(subset="ID")

    df = df[TARGET_COLUMNS].copy()
    for kolom in ("Name", "Nationality", "Club", "Position"):
        df[kolom] = df[kolom].where(df[kolom].isna(), df[kolom].astype(str).str.strip())
    # Kolom Position di file asli berisi tag HTML, mis. '<span class="pos pos25">ST'.
    df["Position"] = df["Position"].str.replace(_HTML_TAG, "", regex=True).str.strip()
    df["Overall"] = df["Overall"].astype(int)
    df["Potential"] = df["Potential"].astype(int)
    df["Value"] = df["Value"].map(parse_money).astype(float)
    df["Wage"] = df["Wage"].map(parse_money).astype(float)
    return df.reset_index(drop=True), before, len(df)


def available_editions(processed_dir: Path = PROCESSED_DIR) -> list[str]:
    """Daftar edisi yang punya file hasil cleaning, terbaru dulu (mis. ["FIFA23", "FIFA21"])."""
    return [e for e in reversed(EDITIONS) if (Path(processed_dir) / f"players_{e.lower()}.csv").exists()]


def load_players(edition: str, processed_dir: Path = PROCESSED_DIR) -> pd.DataFrame:
    """Baca dataset hasil cleaning untuk satu edisi."""
    return pd.read_csv(Path(processed_dir) / f"players_{edition.lower()}.csv", encoding="utf-8")


def squad_sizes(df: pd.DataFrame) -> pd.Series:
    """Jumlah pemain per klub (ukuran skuad), terbesar dulu; pemain tanpa klub diabaikan."""
    return df["Club"].dropna().value_counts()


def main() -> None:
    parser = argparse.ArgumentParser(description="Cleaning dataset FIFA per edisi.")
    parser.add_argument("--edition", choices=EDITIONS, help="Satu edisi; default semua.")
    args = parser.parse_args()

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for edition in [args.edition] if args.edition else EDITIONS:
        raw_path = RAW_DIR / f"{edition}_official_data.csv"
        if not raw_path.exists():
            print(f"{edition}: dilewati (file {raw_path.name} tidak ada)")
            continue
        df, before, after = clean_edition(raw_path)
        out = PROCESSED_DIR / f"players_{edition.lower()}.csv"
        df.to_csv(out, index=False, encoding="utf-8")
        sizes = squad_sizes(df)
        print(f"{edition}: sebelum={before}, sesudah={after} -> {out.relative_to(ROOT)}")
        print(
            f"  skuad: {len(sizes)} klub, min={sizes.min()}, median={int(sizes.median())}, "
            f"max={sizes.max()}, klub >= 11 pemain={(sizes >= 11).sum()}"
        )


if __name__ == "__main__":
    main()
