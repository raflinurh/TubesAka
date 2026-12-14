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
    "Iteratif (pakai perulangan)": ("iterative",),
    "Rekursif (fungsi memanggil dirinya sendiri)": ("recursive",),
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
            hovertemplate="%{x} pemain<br>%{y:.6f} ms<extra>" + LABELS[nama] + "</extra>",
        ))
        if teoretis:
            # Kurva c·n, c diskalakan agar melewati titik terukur pada n terbesar.
            c = df[kolom].iloc[-1] / df["n"].iloc[-1]
            fig.add_trace(go.Scatter(
                x=df["n"], y=c * df["n"], mode="lines", name=f"Acuan O(n) ({LABELS[nama]})",
                line=dict(color=COLORS[nama], width=2, dash="dash"), opacity=0.6,
                hovertemplate="%{x} pemain<br>acuan O(n): %{y:.6f} ms<extra></extra>",
            ))
    tipe = "log" if loglog else "linear"
    fig.update_layout(
        title="Waktu hitung terhadap jumlah pemain",
        xaxis=dict(title="Jumlah pemain dalam skuad (n)", type=tipe),
        yaxis=dict(title="Waktu satu kali hitung (ms)", type=tipe),
        hovermode="x unified", legend=dict(orientation="h", y=-0.25),
        margin=dict(t=50, b=10),
    )
    return fig


def main() -> None:
    st.set_page_config(page_title="Starting Lineup: Faktorial Iteratif vs Rekursif", layout="wide")

    editions = available_editions()
    if not editions:
        st.error("Data pemain belum disiapkan. Jalankan `python src/preprocess.py` terlebih dahulu.")
        st.stop()

    # ---- Sidebar: kontrol ----
    st.sidebar.header("Pengaturan")
    edition = st.sidebar.selectbox("Edisi FIFA", editions)
    pilihan = st.sidebar.radio("Cara menghitung faktorial", list(PILIHAN_ALGORITMA))
    algoritma = PILIHAN_ALGORITMA[pilihan]
    mode = st.sidebar.radio("Yang ingin dilihat", ["Satu skuad", "Perbandingan banyak ukuran skuad"])

    df = muat_data(edition)
    skuad = squad_sizes(df)

    # ---- Fitur 1: antarmuka utama ----
    st.title("Ada berapa cara menyusun starting lineup?")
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
"""
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Edisi", edition)
    c2.metric("Jumlah pemain", format_angka(len(df)))
    c3.metric("Jumlah klub", format_angka(len(skuad)))
    st.caption(f"Sumber data: [FIFA Player Stats Database di Kaggle (bryanb)]({KAGGLE_URL})")
    with st.expander("Lihat contoh data (20 pemain pertama)"):
        st.dataframe(df.head(20), width="stretch")

    # ---- Fitur 2 & 3: input ----
    st.header("Pilih skuad")
    if mode == "Satu skuad":
        sumber = st.radio("Jumlah pemain diambil dari", ["Klub di data FIFA", "Isi sendiri"], horizontal=True)
        klub = None
        if sumber == "Klub di data FIFA":
            klub = st.selectbox(
                "Klub", skuad.index, format_func=lambda nama: f"{nama} ({skuad[nama]} pemain)"
            )
            n = int(skuad[klub])
        else:
            n = int(st.number_input("Jumlah pemain (n)", min_value=0, max_value=1000, value=25, step=1))
        sizes = ukuran_sapu(n)
        st.caption(f"Untuk grafik, waktu juga diukur pada skuad berisi {sizes} pemain.")
    else:
        set_pilihan = st.radio(
            "Ukuran skuad yang diukur",
            ["Semua ukuran skuad di data FIFA", "Ukuran besar (100 sampai 1000 pemain)"],
            horizontal=True,
            help="Skuad asli hanya berisi puluhan pemain, jadi waktunya sangat kecil. "
                 "Ukuran besar dipakai agar pola kenaikan waktu lebih mudah terlihat.",
        )
        sizes = squad_benchmark_sizes(df) if set_pilihan.startswith("Semua") else SCALE_SIZES
        st.caption(f"Jumlah pemain yang diukur: {sizes}")
        n, klub = None, None

    if st.button("Hitung", type="primary"):
        if n is not None and n < K:
            st.session_state.hasil = {"n": n, "klub": klub, "df": None, "algoritma": algoritma}
        else:
            bar = st.progress(0.0, text="Mengukur waktu hitung...")

            def maju(i: int, total: int, nilai_n: int) -> None:
                bar.progress(i / total, text=f"Mengukur skuad {nilai_n} pemain ({i} dari {total})")

            hasil_df = run_benchmark(sizes, algorithms=algoritma, progress=maju)
            bar.empty()
            st.session_state.hasil = {"n": n, "klub": klub, "df": hasil_df, "algoritma": algoritma}

    hasil = st.session_state.get("hasil")
    if not hasil:
        st.info("Pilih skuad, lalu tekan **Hitung**.")
        return

    n, klub, hasil_df, alg = hasil["n"], hasil["klub"], hasil["df"], hasil["algoritma"]

    # ---- Fitur tambahan: hasil P(n, 11) ----
    if n is not None:
        st.subheader(f"Hasil untuk skuad {n} pemain" + (f" ({klub})" if klub else ""))
        if n < K:
            st.warning(f"Skuad ini hanya punya {n} pemain, kurang dari {K}, jadi tidak bisa membentuk starting lineup.")
        else:
            for nama in alg:
                nilai, perkalian = lineup_permutations(n, FAKTORIAL[nama])
                st.metric(
                    f"Jumlah susunan ({LABELS[nama]})", format_angka(nilai),
                    help=f"Dihitung dari {n}! / {n - K}! dengan {perkalian} kali perkalian.",
                )
            if len(alg) > 1:
                st.caption("Kedua cara selalu menghasilkan angka yang sama. Yang dibandingkan hanya kecepatannya.")
        if klub:
            with st.expander(f"Daftar pemain {klub}"):
                st.dataframe(
                    df.loc[df["Club"] == klub, ["Name", "Position", "Overall", "Age", "Nationality"]],
                    width="stretch", hide_index=True,
                    column_config={
                        "Name": "Nama", "Position": "Posisi", "Overall": "Rating",
                        "Age": "Umur", "Nationality": "Negara",
                    },
                )

    if hasil_df is None:
        return

    # ---- Fitur 4: tabel running time ----
    st.subheader("Waktu hitung")
    st.caption(
        "Setiap angka adalah waktu untuk satu kali hitung, dalam milidetik (1 ms = 1/1000 detik). "
        "Perbandingan waktu di bawah 1 berarti cara iteratif lebih cepat."
    )
    # Kolom algoritma yang tidak dijalankan (semua NaN) tidak ditampilkan.
    st.dataframe(
        hasil_df.dropna(axis=1, how="all"), width="stretch", hide_index=True,
        column_config={
            "n": "jumlah pemain (n)",
            "iterative_ms": st.column_config.NumberColumn("waktu iteratif (ms)", format="%.6f"),
            "recursive_ms": st.column_config.NumberColumn("waktu rekursif (ms)", format="%.6f"),
            "ratio": st.column_config.NumberColumn("perbandingan waktu (iteratif ÷ rekursif)", format="%.3f"),
            "iterative_multiplications": "jumlah perkalian iteratif",
            "recursive_multiplications": "jumlah perkalian rekursif",
        },
    )
    st.download_button(
        "Unduh tabel (CSV)", hasil_df.to_csv(index=False).encode("utf-8"),
        file_name="hasil_running_time.csv", mime="text/csv",
    )

    # ---- Fitur 5: grafik ----
    k1, k2 = st.columns(2)
    teoretis = k1.checkbox(
        "Tampilkan garis acuan O(n)", value=True,
        help="Garis putus-putus menunjukkan kenaikan waktu jika waktu naik tepat sebanding dengan "
             "jumlah pemain. Semakin dekat garis hasil ke garis ini, semakin cocok dengan teori.",
    )
    loglog = k2.checkbox(
        "Tampilan pola pertumbuhan",
        help=(
            "Mengubah jarak angka pada kedua sumbu menjadi berlipat (10, 100, 1000, ...). "
            "Dengan tampilan ini, garis yang lurus dan sejajar garis acuan berarti waktu "
            "naik sebanding dengan n (O(n)). Garis yang lebih curam berarti waktu naik lebih cepat dari n."
        ),
    )
    st.plotly_chart(grafik(hasil_df, alg, teoretis, loglog), width="stretch")


main()
