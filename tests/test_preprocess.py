"""Unit test untuk src/preprocess.py."""
import math

import pandas as pd
import pytest

from src.preprocess import (
    TARGET_COLUMNS,
    available_editions,
    clean_edition,
    parse_money,
    squad_sizes,
)


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("€110.5M", 110_500_000.0),
        ("€500K", 500_000.0),
        ("€0", 0.0),
        ("€1.2B", 1_200_000_000.0),
        (12.0, 12.0),
    ],
)
def test_parse_money_valid(raw, expected):
    assert parse_money(raw) == expected


def test_parse_money_thousands_separator():
    assert parse_money("€1,000K") == 1_000_000.0


@pytest.mark.parametrize("raw", [None, "", float("nan"), "€.M", "€1.2.3M", "N/A"])
def test_parse_money_missing(raw):
    assert math.isnan(parse_money(raw))


def test_clean_edition_drops_and_dedups(tmp_path):
    raw = pd.DataFrame(
        {
            "ID": [1, 2, 3, 3],
            "Name": ["A", "B", "C", "C"],
            "Age": [20, 21, 22, 22],
            "Photo": ["x"] * 4,
            "Nationality": ["N"] * 4,
            "Overall": [80, None, 70, 70],
            "Potential": [85, 80, 75, 75],
            "Club": ["K1", "K1", "K2", "K2"],
            "Value": ["€1M", "€2M", "€500K", "€500K"],
            "Wage": ["€10K", "€0", "€1K", "€1K"],
            "Position": ['<span class="pos pos25">ST', "GK", "CB", "CB"],
        }
    )
    path = tmp_path / "FIFA17_official_data.csv"
    raw.to_csv(path, index=False, encoding="utf-8")

    df, before, after = clean_edition(path)

    assert before == 4
    assert after == 2
    assert list(df.columns) == TARGET_COLUMNS
    assert df["Value"].dtype == float
    assert df["Position"].iloc[0] == "ST"


def test_available_editions(tmp_path):
    (tmp_path / "players_fifa23.csv").write_text("x")
    (tmp_path / "players_fifa21.csv").write_text("x")
    assert available_editions(tmp_path) == ["FIFA23", "FIFA21"]


def _club_df(clubs):
    return pd.DataFrame({"Name": [f"P{i}" for i in range(len(clubs))], "Club": clubs})


def test_squad_sizes():
    assert squad_sizes(_club_df(["A", "A", "A", "B"])).to_dict() == {"A": 3, "B": 1}


def test_squad_sizes_ignores_missing_club():
    df = _club_df(["A", "A", "A", "B", None, float("nan")])
    assert squad_sizes(df).to_dict() == {"A": 3, "B": 1}
