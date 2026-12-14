"""Aplikasi Streamlit: susunan starting lineup P(n, 11) dengan faktorial iteratif vs rekursif.

Jalankan: streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.algorithms import K, factorial_iterative, factorial_recursive, lineup_permutations
from src.benchmark import COLORS, LABELS, SCALE_SIZES, run_benchmark, squad_benchmark_sizes
from src.preprocess import available_editions, load_players, squad_sizes

KAGGLE_URL = "https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database"
PILIHAN_ALGORITMA = {
    "Iteratif": ("iterative",),
    "Rekursif": ("recursive",),
    "Bandingkan keduanya": ("iterative", "recursive"),
}
FAKTORIAL = {"iterative": factorial_iterative, "recursive": factorial_recursive}
TITIK_SAPU = 15  # jumlah titik n untuk grafik pada mode satu skuad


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


def grafik(df: pd.DataFrame, algoritma: tuple[str, ...], teoretis: bool, loglog: bool) -> go.Figure:
    fig = go.Figure()
    for nama in algoritma:
        kolom = f"{nama}_ms"
        fig.add_trace(go.Scatter(
            x=df["n"], y=df[kolom], mode="lines+markers", name=LABELS[nama],
            line=dict(color=COLORS[nama], width=2), marker=dict(size=8),
            hovertemplate="n=%{x}<br>%{y:.6f} ms<extra>" + LABELS[nama] + "</extra>",
        ))
        if teoretis:
            # Kurva c·n, c diskalakan agar melewati titik terukur pada n terbesar.
            c = df[kolom].iloc[-1] / df["n"].iloc[-1]
            fig.add_trace(go.Scatter(
                x=df["n"], y=c * df["n"], mode="lines", name=f"Teoretis O(n) — {LABELS[nama]}",
                line=dict(color=COLORS[nama], width=2, dash="dash"), opacity=0.6,
                hovertemplate="n=%{x}<br>c·n = %{y:.6f} ms<extra></extra>",
            ))
    tipe = "log" if loglog else "linear"
    fig.update_layout(
        title="Running time P(n, 11) terhadap n",
        xaxis=dict(title="n (jumlah pemain skuad)", type=tipe),
        yaxis=dict(title="Waktu per panggilan (ms)", type=tipe),
        hovermode="x unified", legend=dict(orientation="h", y=-0.25),
        margin=dict(t=50, b=10),
    )
    return fig


def main() -> None:
    st.set_page_config(page_title="Starting Lineup: Faktorial Iteratif vs Rekursif", layout="wide")

    editions = available_editions()
    if not editions:
        st.error("Data belum diproses. Jalankan `python src/preprocess.py` terlebih dahulu.")
        st.stop()

    # ---- Sidebar: kontrol ----
    st.sidebar.header("Pengaturan")
    edition = st.sidebar.selectbox("Edisi dataset", editions)
    pilihan = st.sidebar.radio("Algoritma", list(PILIHAN_ALGORITMA))
    algoritma = PILIHAN_ALGORITMA[pilihan]
    mode = st.sidebar.radio("Mode", ["Satu skuad", "Benchmark banyak ukuran"])

    df = muat_data(edition)
    skuad = squad_sizes(df)

    # ---- Fitur 1: antarmuka utama ----
    st.title("Berapa banyak susunan starting lineup yang mungkin?")
    st.markdown(
        f"""
Seorang pelatih memiliki skuad berisi **n pemain** dan harus menurunkan **{K} pemain pada {K} posisi berbeda**.
Banyaknya susunan adalah permutasi

$$P(n, {K}) = \\frac{{n!}}{{(n-{K})!}}$$

Nilai n diambil dari ukuran skuad klub di dataset. Faktorial dihitung dengan dua cara,
**iteratif** dan **rekursif**, yang keduanya berkompleksitas waktu **O(n)**.
"""
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Edisi", edition)
    c2.metric("Jumlah pemain", format_angka(len(df)))
    c3.metric("Jumlah klub", format_angka(len(skuad)))
    st.caption(f"Sumber: [FIFA Player Stats Database (Kaggle, bryanb)]({KAGGLE_URL})")
    with st.expander("Preview dataset (20 baris pertama)"):
        st.dataframe(df.head(20), width="stretch")

    # ---- Fitur 2 & 3: input ----
    st.header("Hitung")
    if mode == "Satu skuad":
        sumber = st.radio("Sumber n", ["Pilih klub", "Manual"], horizontal=True)
        klub = None
        if sumber == "Pilih klub":
            klub = st.selectbox(
                "Klub", skuad.index, format_func=lambda nama: f"{nama} ({skuad[nama]} pemain)"
            )
            n = int(skuad[klub])
        else:
            n = int(st.number_input("n (jumlah pemain)", min_value=0, max_value=1000, value=25, step=1))
        sizes = ukuran_sapu(n)
        st.caption(f"Grafik running time diukur untuk n = {sizes}.")
    else:
        set_pilihan = st.radio(
            "Set ukuran input", ["Ukuran skuad dataset", "Uji skala (100–1000)"], horizontal=True
        )
        sizes = squad_benchmark_sizes(df) if set_pilihan.startswith("Ukuran") else SCALE_SIZES
        st.caption(f"n = {sizes}")
        n, klub = None, None

    if st.button("Hitung", type="primary"):
        if n is not None and n < K:
            st.session_state.hasil = {"n": n, "klub": klub, "df": None, "algoritma": algoritma}
        else:
            bar = st.progress(0.0, text="Mengukur running time...")

            def maju(i: int, total: int, nilai_n: int) -> None:
                bar.progress(i / total, text=f"Mengukur n = {nilai_n} ({i}/{total})")

            hasil_df = run_benchmark(sizes, algorithms=algoritma, progress=maju)
            bar.empty()
            st.session_state.hasil = {"n": n, "klub": klub, "df": hasil_df, "algoritma": algoritma}

    hasil = st.session_state.get("hasil")
    if not hasil:
        st.info("Atur input lalu tekan **Hitung**.")
        return

    n, klub, hasil_df, alg = hasil["n"], hasil["klub"], hasil["df"], hasil["algoritma"]

    # ---- Fitur tambahan: hasil P(n, 11) ----
    if n is not None:
        st.subheader(f"Hasil untuk n = {n}" + (f" ({klub})" if klub else ""))
        if n < K:
            st.warning(f"Skuad hanya {n} pemain, kurang dari {K}: tidak ada susunan starting lineup (P = 0).")
        else:
            for nama in alg:
                nilai, perkalian = lineup_permutations(n, FAKTORIAL[nama])
                st.metric(
                    f"P({n}, {K}) — {LABELS[nama]}", format_angka(nilai),
                    help=f"{n}! / {n - K}!, total {perkalian} perkalian",
                )
        if klub:
            with st.expander(f"Daftar pemain {klub}"):
                st.dataframe(
                    df.loc[df["Club"] == klub, ["Name", "Position", "Overall", "Age", "Nationality"]],
                    width="stretch", hide_index=True,
                )

    if hasil_df is None:
        return

    # ---- Fitur 4: tabel running time ----
    st.subheader("Running time")
    # Kolom algoritma yang tidak dijalankan (semua NaN) tidak ditampilkan.
    st.dataframe(
        hasil_df.dropna(axis=1, how="all"), width="stretch", hide_index=True,
        column_config={
            "iterative_ms": st.column_config.NumberColumn("iteratif (ms)", format="%.6f"),
            "recursive_ms": st.column_config.NumberColumn("rekursif (ms)", format="%.6f"),
            "ratio": st.column_config.NumberColumn("rasio iter/rek", format="%.3f"),
            "iterative_multiplications": "perkalian iteratif",
            "recursive_multiplications": "perkalian rekursif",
        },
    )
    st.download_button(
        "Download CSV", hasil_df.to_csv(index=False).encode("utf-8"),
        file_name="hasil_running_time.csv", mime="text/csv",
    )

    # ---- Fitur 5: grafik ----
    k1, k2 = st.columns(2)
    teoretis = k1.checkbox("Tampilkan kurva teoretis O(n)", value=True)
    loglog = k2.checkbox(
        "Tampilan pola pertumbuhan",
        help=(
            "Mengubah jarak angka pada kedua sumbu menjadi berlipat (10, 100, 1000, ...). "
            "Dengan tampilan ini, garis yang lurus dan sejajar kurva teoretis berarti waktu "
            "naik sebanding dengan n (O(n)). Garis yang lebih curam berarti waktu naik lebih cepat dari n."
        ),
    )
    st.plotly_chart(grafik(hasil_df, alg, teoretis, loglog), width="stretch")


main()
