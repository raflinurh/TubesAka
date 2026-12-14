"""Pengukuran running time P(n, 11) dengan faktorial iteratif vs rekursif.

Set ukuran input:
- skuad : ukuran skuad unik (>= 11 pemain) dari dataset FIFA, inti studi kasus.
- skala : 1 sampai 10000. n < 11 adalah kasus terbaik (langsung 0), n = 10000 kasus
          terburuk yang diuji; rentang lebar membuat tren O(n) terlihat jelas.

Satu panggilan hanya butuh mikrodetik, jadi tiap titik diukur dengan menjalankan
`number_for(n)` panggilan per putaran, sebanyak ROUNDS putaran, lalu diambil median
waktu per panggilan.
"""
from __future__ import annotations

import math
import statistics
import time
from pathlib import Path
from typing import Callable

import pandas as pd

from src.algorithms import (
    K, dengan_stack_besar, factorial_iterative, factorial_recursive, lineup_permutations,
)
from src.preprocess import squad_sizes

SCALE_SIZES = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10_000]
ROUNDS = 5
CSV_COLUMNS = [
    "n", "iterative_ms", "recursive_ms", "ratio",
    "iterative_multiplications", "recursive_multiplications",
]
ALGORITHMS = {"iterative": factorial_iterative, "recursive": factorial_recursive}
LABELS = {"iterative": "Faktorial Iteratif", "recursive": "Faktorial Rekursif"}
# Sama dengan aplikasi: iteratif hitam berpenanda kotak, rekursif merah berpenanda bulat.
COLORS = {"iterative": "#0b0b0b", "recursive": "#e3001b", "theory": "#666666"}
MARKERS = {"iterative": "s", "recursive": "o"}
SET_TITLES = {"squad": "ukuran skuad di data FIFA", "scale": "uji skala (1 sampai 10000 pemain)"}


def squad_benchmark_sizes(df: pd.DataFrame) -> list[int]:
    """Ukuran skuad unik yang bisa membentuk lineup (>= K pemain), urut naik."""
    return sorted({int(n) for n in squad_sizes(df) if n >= K})


def number_for(n: int) -> int:
    """Banyak panggilan per putaran: lebih banyak untuk n kecil agar waktu terukur stabil,
    lebih sedikit untuk n besar (satu panggilan n = 10000 sekitar 0,1 detik)."""
    if n <= 100:
        return 2000
    if n <= 1000:
        return 200
    if n <= 2000:
        return 20
    return 5 if n <= 5000 else 3


def time_lineup(factorial: Callable[[int], tuple[int, int]], n: int) -> tuple[float, int]:
    """Median waktu (ms) satu panggilan lineup_permutations(n, factorial) dan jumlah perkaliannya."""
    number = number_for(n)
    _, perkalian = lineup_permutations(n, factorial)
    waktu = []
    for _ in range(ROUNDS):
        mulai = time.perf_counter()
        for _ in range(number):
            lineup_permutations(n, factorial)
        waktu.append((time.perf_counter() - mulai) / number * 1000)
    return statistics.median(waktu), perkalian


def make_row(n: int, iter_res: tuple[float, int] | None, rec_res: tuple[float, int] | None) -> dict:
    """Satu baris hasil; algoritma yang tidak dijalankan bernilai NaN, ratio aman dari pembagian nol."""
    nan = math.nan
    it_ms, it_op = iter_res if iter_res else (nan, nan)
    rec_ms, rec_op = rec_res if rec_res else (nan, nan)
    ratio = it_ms / rec_ms if rec_ms and not math.isnan(rec_ms) else nan
    return {
        "n": n,
        "iterative_ms": it_ms,
        "recursive_ms": rec_ms,
        "ratio": ratio,
        "iterative_multiplications": it_op,
        "recursive_multiplications": rec_op,
    }


def run_benchmark(
    sizes: list[int],
    algorithms: tuple[str, ...] = ("iterative", "recursive"),
    progress: Callable[[int, int, int], None] | None = None,
) -> pd.DataFrame:
    """Ukur setiap n pada `sizes` untuk algoritma terpilih; kembalikan DataFrame berkolom CSV_COLUMNS."""
    baris = []
    for i, n in enumerate(sizes, start=1):
        # Diukur di thread ber-stack besar agar rekursi sampai n = 10000 aman.
        hasil = {nama: dengan_stack_besar(time_lineup, ALGORITHMS[nama], n) if nama in algorithms else None
                 for nama in ALGORITHMS}
        baris.append(make_row(n, hasil["iterative"], hasil["recursive"]))
        if progress:
            progress(i, len(sizes), n)
    return pd.DataFrame(baris, columns=CSV_COLUMNS)


def plot_results(df: pd.DataFrame, set_name: str, edition: str, out_dir: Path, loglog: bool) -> Path:
    """Simpan grafik running time vs n (PNG, dpi 300) untuk poster."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, ax = plt.subplots(figsize=(8, 5))
    for nama in ALGORITHMS:
        ax.plot(df["n"], df[f"{nama}_ms"], marker=MARKERS[nama], markersize=5, linewidth=2,
                color=COLORS[nama], label=LABELS[nama])
    if loglog:
        ax.set_xscale("log")
        ax.set_yscale("log")
        # Tulis angka sumbu sebagai angka biasa (100, 1000), bukan 10².
        biasa = FuncFormatter(lambda x, _: f"{x:g}")
        ax.set_xticks(list(df["n"]))
        ax.xaxis.set_major_formatter(biasa)
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_formatter(biasa)
        # Label minor (2, 3, 5, ...) hanya bila rentang waktu sempit; rentang lebar membuatnya bertumpuk.
        waktu = df[[f"{nama}_ms" for nama in ALGORITHMS]].to_numpy().ravel()
        waktu = waktu[waktu > 0]
        if waktu.size and math.log10(waktu.max() / waktu.min()) <= 2:
            ax.yaxis.set_minor_formatter(biasa)
            ax.tick_params(axis="y", which="minor", labelsize=7)
        else:
            ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("Jumlah pemain dalam skuad (n)")
    ax.set_ylabel("Waktu satu kali hitung (ms)")
    skala = ", sumbu berlipat" if loglog else ""
    ax.set_title(f"Waktu hitung susunan lineup P(n, 11), {edition}\n{SET_TITLES[set_name]}{skala}")
    ax.grid(True, color="#e0e0e0", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"runtime_{set_name}{'_loglog' if loglog else ''}.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path
