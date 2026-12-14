"""Unit test untuk src/benchmark.py."""
import math

import pandas as pd

from src.benchmark import (
    CSV_COLUMNS,
    make_row,
    number_for,
    run_benchmark,
    squad_benchmark_sizes,
)


def test_number_for():
    assert number_for(100) == 2000
    assert number_for(101) == 200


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
