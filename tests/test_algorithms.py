"""Unit test faktorial iteratif/rekursif dan permutasi starting lineup.

math.factorial / math.perm hanya dipakai di sini sebagai pembanding hasil.
"""
import inspect
import math
import sys

import pytest

from src import algorithms
from src.algorithms import (
    K,
    factorial_iterative,
    factorial_recursive,
    lineup_permutations,
)

FACTS = [factorial_iterative, factorial_recursive]


@pytest.mark.parametrize("f", FACTS)
def test_base_cases(f):
    assert f(0) == (1, 0)
    assert f(1) == (1, 0)


@pytest.mark.parametrize("f", FACTS)
@pytest.mark.parametrize("n", [2, 5, 11, 20, 35, 100])
def test_matches_math_factorial(f, n):
    nilai, perkalian = f(n)
    assert nilai == math.factorial(n)
    assert perkalian == n - 1


@pytest.mark.parametrize("f", FACTS)
def test_rejects_negative(f):
    with pytest.raises(ValueError):
        f(-1)


@pytest.mark.parametrize("f", FACTS)
@pytest.mark.parametrize("bad", [2.0, "5", True])
def test_rejects_non_int(f, bad):
    with pytest.raises(TypeError):
        f(bad)


def test_recursive_n_1000():
    lama = sys.getrecursionlimit()
    sys.setrecursionlimit(max(lama, 5000))
    try:
        assert factorial_recursive(1000)[0] == math.factorial(1000)
    finally:
        sys.setrecursionlimit(lama)


@pytest.mark.parametrize("f", FACTS)
@pytest.mark.parametrize("n", [11, 12, 25, 33])
def test_lineup_matches_math_perm(f, n):
    assert lineup_permutations(n, f)[0] == math.perm(n, K)


@pytest.mark.parametrize("f", FACTS)
def test_lineup_multiplication_count(f):
    assert lineup_permutations(25, f)[1] == 24 + 13


def test_lineup_exactly_eleven():
    assert lineup_permutations(11)[0] == math.factorial(11) == 39_916_800


@pytest.mark.parametrize("f", FACTS)
def test_lineup_small_squad(f):
    assert lineup_permutations(8, f) == (0, 0)


def test_no_builtin_math():
    sumber = inspect.getsource(algorithms)
    for terlarang in ("math.factorial", "math.perm", "math.comb", "math.prod", "reduce("):
        assert terlarang not in sumber
