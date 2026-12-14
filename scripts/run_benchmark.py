"""Jalankan benchmark P(n, 11) iteratif vs rekursif dan simpan CSV + grafik ke results/.

Pemakaian:
    python scripts/run_benchmark.py                  # edisi terbaru yang tersedia
    python scripts/run_benchmark.py --edition FIFA17
    python scripts/run_benchmark.py --set scale      # hanya satu set ukuran
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.benchmark import SCALE_SIZES, plot_results, run_benchmark, squad_benchmark_sizes  # noqa: E402
from src.preprocess import available_editions, load_players  # noqa: E402

RESULTS_DIR = ROOT / "results"


def main() -> None:
    editions = available_editions()
    if not editions:
        sys.exit("Belum ada data/processed. Jalankan dulu: python src/preprocess.py")
    parser = argparse.ArgumentParser(description="Benchmark faktorial iteratif vs rekursif.")
    parser.add_argument("--edition", choices=editions, default=editions[0])
    parser.add_argument("--set", choices=["squad", "scale", "all"], default="all")
    args = parser.parse_args()

    df_players = load_players(args.edition)
    sets = {"squad": squad_benchmark_sizes(df_players), "scale": SCALE_SIZES}
    if args.set != "all":
        sets = {args.set: sets[args.set]}

    RESULTS_DIR.mkdir(exist_ok=True)
    for set_name, sizes in sets.items():
        print(f"[{set_name}] {args.edition}, n = {sizes}")

        def cetak(i: int, total: int, n: int, _set=set_name) -> None:
            print(f"  [{_set}] {i}/{total} n={n} selesai", flush=True)

        df = run_benchmark(sizes, progress=cetak)
        out = RESULTS_DIR / f"benchmark_{set_name}.csv"
        df.to_csv(out, index=False)
        for row in df.itertuples():
            print(f"  [{set_name}] n={row.n} iter={row.iterative_ms:.6f}ms rec={row.recursive_ms:.6f}ms "
                  f"ratio={row.ratio:.3f}")
        print(f"  -> {out.relative_to(ROOT)}")
        for loglog in (False, True):
            print(f"  -> {plot_results(df, set_name, args.edition, RESULTS_DIR, loglog).relative_to(ROOT)}")


if __name__ == "__main__":
    main()
