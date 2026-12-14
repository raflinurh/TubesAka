"""Aplikasi Streamlit: susunan starting lineup P(n, 11) dengan faktorial iteratif vs rekursif.

Jalankan: streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import tampilan as ui
from src.algorithms import (
    K, N_MAKS, dengan_stack_besar, factorial_iterative, factorial_recursive, lineup_permutations,
)
from src.benchmark import SCALE_SIZES, run_benchmark, squad_benchmark_sizes
from src.preprocess import available_editions, load_players, squad_sizes

KAGGLE_URL = "https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database"
PILIHAN_ALGORITMA = {
    "Iteratif": ("iterative",),
    "Rekursif": ("recursive",),
    "Keduanya": ("iterative", "recursive"),
}
FAKTORIAL = {"iterative": factorial_iterative, "recursive": factorial_recursive}
TITIK_SAPU = 15  # jumlah titik n untuk grafik pada mode satu skuad
TINGGI_GRAFIK = 430  # px, tinggi iframe panel grafik (HTML buatan aplikasi sendiri)


@st.cache_data
def muat_data(edition: str) -> pd.DataFrame:
    return load_players(edition)


def format_angka(x: int) -> str:
    """Format bilangan bulat dengan pemisah ribuan titik (gaya Indonesia)."""
    return f"{x:,}".replace(",", ".")


def ukuran_sapu(n: int) -> list[int]:
    """Hingga TITIK_SAPU nilai n merata dari K sampai n (selalu memuat n)."""
    if n <= K:
        return [n]
    langkah = (n - K) / (TITIK_SAPU - 1)
    return sorted({round(K + i * langkah) for i in range(TITIK_SAPU)} | {n})


def html(potongan: str) -> None:
    st.markdown(potongan, unsafe_allow_html=True)


def penjelasan() -> None:
    with st.expander("Cara kerja perhitungan"):
        st.markdown(
            f"""
Seorang pelatih punya skuad berisi **n pemain** dan harus memilih **{K} pemain untuk {K} posisi**.
Karena tiap posisi berbeda, menukar posisi dua pemain sudah menghasilkan susunan baru.
Jumlah semua susunan yang mungkin dihitung dengan rumus:

$$P(n, {K}) = \\frac{{n!}}{{(n-{K})!}}$$

Tanda **!** berarti faktorial, contohnya 4! = 4 × 3 × 2 × 1 = 24.
Jumlah pemain n diambil dari skuad tiap klub di data FIFA.

Aplikasi ini menghitung faktorial dengan dua cara lalu membandingkan kecepatannya:
- **Iteratif**: mengalikan angka satu per satu memakai perulangan.
- **Rekursif**: fungsi yang memanggil dirinya sendiri, n! = n × (n−1)!.

Menurut teori, waktu kedua cara naik sebanding dengan jumlah pemain. Ini ditulis **O(n)**.

**Kasus terbaik dan terburuk.** Untuk satu nilai n, faktorial selalu melakukan perkalian yang sama
banyak, apa pun isi datanya. Jadi kasus terbaik, rata-rata, dan terburuk sama-sama **Θ(n)**,
baik iteratif maupun rekursif. Bedanya hanya pada jumlah pemain:
- Kasus terbaik: skuad kurang dari {K} pemain. Hasilnya langsung 0 tanpa perkalian (**Θ(1)**).
- n = {K}: 11! / 0! butuh 10 perkalian.
- Kasus terburuk yang diuji: n = {format_angka(N_MAKS)}, butuh 9.999 + 9.988 = 19.987 perkalian.
  Versi rekursif memanggil dirinya sendiri sampai {format_angka(N_MAKS)} kali bertumpuk, sehingga butuh memori stack paling banyak.
"""
        )


def main() -> None:
    st.set_page_config(page_title="Starting Lineup: Faktorial Iteratif vs Rekursif", layout="wide")
    html(ui.css())

    editions = available_editions()
    if not editions:
        st.error("Data pemain belum disiapkan. Jalankan `python src/preprocess.py` terlebih dahulu.")
        st.stop()

    kiri, kanan = st.columns([1, 2.3], gap="large")

    # ---- Panel kiri: pengaturan ----
    with kiri, st.container(key="panel"):
        html(f'<h2 style="margin: 0; padding: 0; {ui.JUDUL}; font-size: 30px; line-height: 1; '
             f'color: {ui.MERAH}">Pengaturan</h2>')
        edition = st.selectbox("Edisi FIFA", editions)
        df = muat_data(edition)
        skuad = squad_sizes(df)

        pilihan = st.segmented_control(
            "Cara menghitung faktorial", list(PILIHAN_ALGORITMA), default="Keduanya", required=True,
            help="Iteratif memakai perulangan. Rekursif memakai fungsi yang memanggil dirinya sendiri. "
                 "Keduanya: hitung dengan dua cara lalu bandingkan kecepatannya.",
        )
        algoritma = PILIHAN_ALGORITMA[pilihan]
        mode = st.segmented_control(
            "Jumlah skuad yang dilihat", ["Satu", "Banyak"], default="Satu", required=True,
            help="Satu: hitung untuk satu skuad. Banyak: bandingkan waktu hitung untuk banyak ukuran skuad.",
        )

        if mode == "Satu":
            sumber = st.segmented_control(
                "Jumlah pemain diambil dari", ["Klub", "Manual"], default="Klub", required=True,
                help="Klub: ambil jumlah pemain dari skuad klub di data FIFA. Manual: isi sendiri.",
            )
            klub = None
            if sumber == "Klub":
                klub = st.selectbox(
                    "Klub", skuad.index, format_func=lambda nama: f"{nama} ({skuad[nama]} pemain)"
                )
                n = int(skuad[klub])
            else:
                n = int(st.number_input("Jumlah pemain (n)", min_value=0, max_value=N_MAKS, value=25, step=1))
            sizes = ukuran_sapu(n)
            st.caption(f"Untuk grafik, waktu juga diukur pada skuad berisi {sizes} pemain.")
        else:
            set_pilihan = st.segmented_control(
                "Ukuran skuad yang diukur", ["FIFA", "Skala"], default="FIFA", required=True,
                help="FIFA: semua ukuran skuad yang ada di data. Skala: 1 sampai 10.000 pemain, "
                     "dari kasus terbaik (kurang dari 11 pemain, langsung 0) sampai kasus terburuk "
                     "yang diuji. Skuad asli hanya berisi puluhan pemain, jadi waktunya sangat kecil; "
                     "rentang lebar membuat pola kenaikan waktu lebih mudah terlihat.",
            )
            sizes = squad_benchmark_sizes(df) if set_pilihan == "FIFA" else SCALE_SIZES
            st.caption(f"Jumlah pemain yang diukur: {sizes}")
            n, klub = None, None

        tekan = st.button("Hitung", key="hitung")

    # ---- Kolom kanan: judul ----
    with kanan:
        html(ui.kepala(
            "Ada berapa cara menyusun starting lineup?", KAGGLE_URL,
            "FIFA Player Stats Database di Kaggle (bryanb)",
            [edition, f"{format_angka(len(df))} pemain", f"{format_angka(len(skuad))} klub"],
        ))
        penjelasan()

    if tekan:
        nomor = st.session_state.get("nomor_hitung", 0) + 1
        st.session_state.nomor_hitung = nomor
        hasil_df = None
        if n is None or n >= K:
            with kanan:
                bar = st.progress(0.0, text="Mengukur waktu hitung...")

                def maju(i: int, total: int, nilai_n: int) -> None:
                    bar.progress(i / total, text=f"Mengukur skuad {nilai_n} pemain ({i} dari {total})")

                hasil_df = run_benchmark(sizes, algorithms=algoritma, progress=maju)
                bar.empty()
        st.session_state.hasil = {"edisi": edition, "n": n, "klub": klub, "df": hasil_df,
                                  "algoritma": algoritma, "nomor": nomor}

    with kanan:
        hasil = st.session_state.get("hasil")
        if hasil and hasil.get("edisi") != edition:
            hasil = None  # hasil dari edisi lain tidak berlaku untuk data yang sedang dipilih
        tampilkan_hasil(hasil, df, mode)

    with st.expander("Lihat contoh data (20 pemain pertama)"):
        st.dataframe(df.head(20), width="stretch")


def tampilkan_hasil(hasil: dict | None, df: pd.DataFrame, mode: str) -> None:
    if not hasil:
        if mode == "Satu":
            html(ui.pita_hasil("?", "Jumlah susunan starting lineup",
                               "Pilih skuad di panel Pengaturan, lalu tekan Hitung."))
        st.iframe(ui.grafik_kosong(), height=TINGGI_GRAFIK)
        return

    n, klub, hasil_df, alg = hasil["n"], hasil["klub"], hasil["df"], hasil["algoritma"]

    # ---- Hasil P(n, 11) ----
    if n is not None:
        judul = f"Jumlah susunan starting lineup {klub if klub else f'skuad {n} pemain'}"
        if n < K:
            html(ui.pita_hasil("0", judul, f"Skuad ini hanya punya {n} pemain, kurang dari {K}, "
                                           "jadi tidak bisa membentuk starting lineup."))
        else:
            # Kedua cara selalu memberi angka yang sama; yang dibandingkan hanya kecepatannya.
            nilai, perkalian = dengan_stack_besar(lineup_permutations, n, FAKTORIAL[alg[0]])
            keterangan = (f"cara berbeda untuk menurunkan {K} pemain, dihitung dari {n}! / {n - K}! "
                          f"dengan {perkalian} kali perkalian.")
            if len(alg) > 1:
                keterangan += " Iteratif dan rekursif menghasilkan angka yang sama."
            html(ui.pita_hasil(format_angka(nilai), judul, keterangan))

    if hasil_df is None:
        pemain_klub(df, klub)
        return

    if hasil_df.empty:
        st.warning("Tidak ada ukuran skuad yang bisa diukur (semua skuad kurang dari 11 pemain).")
        return

    # ---- Ringkasan waktu pada n terbesar ----
    akhir = hasil_df.iloc[-1]
    for kol, nama in zip(st.columns(len(alg)), alg):
        teks = "iteratif" if nama == "iterative" else "rekursif"
        with kol:
            html(ui.chip_waktu(f"Waktu {teks} (n = {int(akhir['n'])})", akhir[f"{nama}_ms"],
                               gelap=nama == "recursive"))

    # ---- Grafik balap ----
    # Animasi motor hanya diputar sekali untuk tiap kali tombol Hitung ditekan.
    animasi = st.session_state.get("animasi_terakhir") != hasil["nomor"]
    st.session_state.animasi_terakhir = hasil["nomor"]
    st.iframe(
        ui.grafik_balap(hasil_df, alg, acuan=st.session_state.get("acuan", True),
                        berlipat=st.session_state.get("berlipat", False), animasi=animasi),
        height=TINGGI_GRAFIK,
    )
    k1, k2 = st.columns(2)
    k1.checkbox(
        "Tampilkan garis acuan O(n)", value=True, key="acuan",
        help="Garis putus-putus menunjukkan kenaikan waktu jika waktu naik tepat sebanding dengan "
             "jumlah pemain. Semakin dekat garis hasil ke garis ini, semakin cocok dengan teori.",
    )
    k2.checkbox(
        "Tampilan pola pertumbuhan", key="berlipat",
        help=(
            "Mengubah jarak angka pada kedua sumbu menjadi berlipat (10, 100, 1000, ...). "
            "Dengan tampilan ini, garis yang lurus dan sejajar garis acuan berarti waktu "
            "naik sebanding dengan n (O(n)). Garis yang lebih curam berarti waktu naik lebih cepat dari n."
        ),
    )

    # ---- Tabel running time ----
    j1, j2 = st.columns([2, 1], vertical_alignment="bottom")
    with j1:
        html(ui.judul_bagian("Tabel waktu hitung"))
    with j2:
        st.download_button(
            "Unduh tabel (CSV)", hasil_df.to_csv(index=False).encode("utf-8"),
            file_name="hasil_running_time.csv", mime="text/csv", key="unduh",
        )
    st.caption(
        "Setiap angka adalah waktu untuk satu kali hitung, dalam milidetik (1 ms = 1/1000 detik). "
        "Perbandingan waktu di bawah 1 berarti cara iteratif lebih cepat."
    )
    html(ui.tabel_html(hasil_df))
    pemain_klub(df, klub)


def pemain_klub(df: pd.DataFrame, klub: str | None) -> None:
    if not klub:
        return
    with st.expander(f"Daftar pemain {klub}"):
        st.dataframe(
            df.loc[df["Club"] == klub, ["Name", "Position", "Overall", "Age", "Nationality"]],
            width="stretch", hide_index=True,
            column_config={
                "Name": "Nama", "Position": "Posisi", "Overall": "Rating",
                "Age": "Umur", "Nationality": "Negara",
            },
        )


main()
