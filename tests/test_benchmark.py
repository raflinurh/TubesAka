"""Unit test untuk src/benchmark.py."""
import math

import pandas as pd

from src.benchmark import (
    CSV_COLUMNS,
    SCALE_SIZES,
    make_row,
    number_for,
    plot_results,
    run_benchmark,
    squad_benchmark_sizes,
)


def test_number_for():
    assert number_for(100) == 2000
    assert number_for(101) == 200
    assert number_for(1000) == 200
    assert number_for(2000) == 20
    assert number_for(5000) == 5
    assert number_for(10_000) == 3


def test_scale_sizes_1_sampai_10000():
    assert SCALE_SIZES[0] == 1 and SCALE_SIZES[-1] == 10_000
    assert 10 in SCALE_SIZES  # n < 11: kasus terbaik, langsung 0
    assert SCALE_SIZES == sorted(SCALE_SIZES)


def test_run_benchmark_kasus_terbaik_tanpa_perkalian():
    df = run_benchmark([1, 10])
    assert list(df["iterative_multiplications"]) == [0, 0]
    assert df[["iterative_ms", "recursive_ms"]].notna().all().all()


def test_run_benchmark_rekursif_n_10000():
    df = run_benchmark([10_000], algorithms=("recursive",))
    assert df["recursive_multiplications"].iloc[0] == 9_999 + 9_988
    assert df["recursive_ms"].iloc[0] > 0


def test_squad_benchmark_sizes():
    clubs = ["A"] * 25 + ["B"] * 25 + ["C"] * 8 + ["D"] * 30
    df = pd.DataFrame({"Name": range(len(clubs)), "Club": clubs})
    assert squad_benchmark_sizes(df) == [25, 30]


def test_run_benchmark_columns():
    df = run_benchmark([11, 20])
    assert list(df.columns) == CSV_COLUMNS == [
        "n", "iterative_ms", "recursive_ms", "ratio",
        "iterative_multiplications", "recursive_multiplications",
    ]
    assert len(df) == 2
    assert df["iterative_multiplications"].tolist() == [10, 19 + 8]
    assert df["recursive_multiplications"].tolist() == [10, 19 + 8]


def test_run_benchmark_single_algorithm():
    df = run_benchmark([11], algorithms=("iterative",))
    assert df["recursive_ms"].isna().all()
    assert df["iterative_ms"].notna().all()


def test_ratio_zero_safe():
    assert math.isnan(make_row(11, (1.0, 10), (0.0, 10))["ratio"])


def test_grafik_png_merah_hitam_dengan_penanda_berbeda(tmp_path, monkeypatch):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.colors import to_hex
    from matplotlib.figure import Figure

    tertangkap = {}
    asli = Figure.savefig

    def tangkap(self, *a, **k):
        tertangkap["fig"] = self
        return asli(self, *a, **k)

    monkeypatch.setattr(Figure, "savefig", tangkap)
    plot_results(run_benchmark([20, 30]), "squad", "FIFA17", tmp_path, loglog=False)
    garis = {l.get_label(): l for l in tertangkap["fig"].axes[0].get_lines()}
    assert to_hex(garis["Faktorial Iteratif"].get_color()) == "#0b0b0b"
    assert to_hex(garis["Faktorial Rekursif"].get_color()) == "#e3001b"
    assert garis["Faktorial Iteratif"].get_marker() == "s"
    assert garis["Faktorial Rekursif"].get_marker() == "o"
