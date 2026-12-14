"""Faktorial iteratif dan rekursif, serta permutasi susunan starting lineup.

Studi kasus: skuad berisi n pemain harus menurunkan 11 pemain pada 11 posisi berbeda.
Banyaknya susunan = P(n, 11) = n! / (n - 11)!.

Kedua implementasi faktorial ditulis manual (tanpa fungsi faktorial/permutasi bawaan modul math)
dan mengembalikan pasangan (nilai, jumlah_perkalian) agar operasi dasar bisa dihitung.
"""
from __future__ import annotations

from typing import Callable

K = 11  # jumlah pemain dalam satu starting lineup


def _validasi(n) -> None:
    """Pastikan n bilangan bulat >= 0 (bool ditolak walaupun turunan int)."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n harus bilangan bulat, bukan {type(n).__name__}")
    if n < 0:
        raise ValueError("n tidak boleh negatif")


def factorial_iterative(n: int) -> tuple[int, int]:
    """Hitung n! secara iteratif.

    Pseudocode:
        hasil <- 1
        for i <- 2 to n do
            hasil <- hasil * i
        return hasil

    Analisis:
        Operasi dasar = perkalian di dalam loop, dijalankan untuk i = 2..n:
        T(n) = sum_{i=2..n} 1 = n - 1  ->  Theta(n) waktu.
        Ruang tambahan O(1) (hanya variabel hasil dan i).

    Return: (n!, jumlah perkalian).
    """
    _validasi(n)
    hasil = 1
    perkalian = 0
    for i in range(2, n + 1):
        hasil *= i
        perkalian += 1
    return hasil, perkalian


def _rec(n: int) -> tuple[int, int]:
    """Inti rekursi: n! = n * (n-1)!, basis 0! = 1! = 1."""
    if n <= 1:
        return 1, 0
    nilai, perkalian = _rec(n - 1)
    return n * nilai, perkalian + 1


def factorial_recursive(n: int) -> tuple[int, int]:
    """Hitung n! secara rekursif.

    Pseudocode:
        function FAKTORIAL(n)
            if n <= 1 then return 1
            return n * FAKTORIAL(n - 1)

    Analisis:
        Rekurens: T(n) = T(n - 1) + c, T(1) = c
                  T(n) = T(n - 2) + 2c = ... = T(1) + (n - 1)c = cn  ->  Theta(n) waktu.
        Jumlah perkalian sama dengan versi iteratif: n - 1.
        Kedalaman rekursi n, sehingga ruang stack O(n); untuk n besar perlu
        sys.setrecursionlimit yang lebih tinggi dari bawaan Python (1000).

    Return: (n!, jumlah perkalian).
    """
    _validasi(n)
    return _rec(n)


def lineup_permutations(
    n: int,
    factorial: Callable[[int], tuple[int, int]] = factorial_iterative,
    k: int = K,
) -> tuple[int, int]:
    """Banyaknya susunan starting lineup P(n, k) = n! / (n - k)!.

    Dihitung lewat definisi dengan dua pemanggilan faktorial (n! dan (n - k)!).
    Untuk k = 11 dan n >= 12: (n - 1) + (n - 12) perkalian  ->  Theta(n).
    Skuad dengan n < k tidak bisa membentuk lineup: hasil (0, 0).

    Return: (P(n, k), total perkalian).
    """
    _validasi(n)
    if n < k:
        return 0, 0
    atas, op_atas = factorial(n)
    bawah, op_bawah = factorial(n - k)
    return atas // bawah, op_atas + op_bawah
