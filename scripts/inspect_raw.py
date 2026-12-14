"""Inspeksi isi folder dataset mentah: daftar file, jumlah baris, dan nama kolom.

Pemakaian: python -I scripts/inspect_raw.py data/raw
"""
import sys
from pathlib import Path

import pandas as pd

KOLOM_CONTOH = ("Value", "Wage", "Position")


def main(raw_dir: str) -> None:
    files = [p for p in Path(raw_dir).rglob("*.csv")]
    if not files:
        print(f"Tidak ada file CSV di {raw_dir}")
        return
    for path in files:
        df = pd.read_csv(path, low_memory=False)
        print(f"=== {path.name}  ({len(df)} baris, {len(df.columns)} kolom)")
        print("Kolom:", list(df.columns))
        for kolom in KOLOM_CONTOH:
            if kolom in df.columns:
                print(f"  contoh {kolom}: {df[kolom].head(3).tolist()}")
        print()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
