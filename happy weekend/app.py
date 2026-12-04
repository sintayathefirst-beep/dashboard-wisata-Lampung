import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="Happy Weekend: Jelajah Wisata Lampung",
    page_icon="🌴",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Koordinat centroid tiap Kabupaten/Kota di Provinsi Lampung
LAMPUNG_CENTROIDS = {
    "Bandar Lampung": (-5.4292, 105.2610),
    "Metro": (-5.1131, 105.3067),
    "Lampung Selatan": (-5.6762, 105.5540),
    "Pesawaran": (-5.5364, 105.1342),
    "Pringsewu": (-5.3582, 104.9744),
    "Tanggamus": (-5.4150, 104.6230),
    "Pesisir Barat": (-5.1930, 103.9310),
    "Lampung Barat": (-5.0270, 104.1010),
    "Lampung Tengah": (-4.8750, 105.2350),
    "Lampung Timur": (-5.1130, 105.6800),
    "Lampung Utara": (-4.8250, 104.8800),
    "Way Kanan": (-4.4840, 104.5250),
    "Tulang Bawang": (-4.4420, 105.4580),
    "Tulang Bawang Barat": (-4.5270, 105.0520),
    "Mesuji": (-4.0430, 105.4010),
}

REGION_ALIASES = {
    "balam": "Bandar Lampung",
    "bandar lampung": "Bandar Lampung",
    "metro": "Metro",
    "lamsel": "Lampung Selatan",
    "lampung selatan": "Lampung Selatan",
    "pesawaran": "Pesawaran",
    "pringsewu": "Pringsewu",
    "tanggamus": "Tanggamus",
    "pesibar": "Pesisir Barat",
    "pesisir barat": "Pesisir Barat",
    "lambar": "Lampung Barat",
    "lampung barat": "Lampung Barat",
    "lamteng": "Lampung Tengah",
    "lampung tengah": "Lampung Tengah",
    "lamtim": "Lampung Timur",
    "lampung timur": "Lampung Timur",
    "lamut": "Lampung Utara",
    "lampung utara": "Lampung Utara",
    "way kanan": "Way Kanan",
    "waykanan": "Way Kanan",
    "tuba": "Tulang Bawang",
    "tulang bawang": "Tulang Bawang",
    "tubaba": "Tulang Bawang Barat",
    "tulang bawang barat": "Tulang Bawang Barat",
    "mesuji": "Mesuji",
}

PASTEL_DISCRETE_COLORS = [
    "#FF6F91",
    "#FF9671",
    "#FFC75F",
    "#4ECDC4",
    "#5B8DEF",
    "#A66DD4",
    "#FF85A1",
    "#45B7D1",
    "#96CEB4",
    "#F78FB3",
    "#778BEB",
    "#F8A5C2",
    "#63CDDA",
    "#F5CD79",
    "#CF6A87",
]


# ==============================================================================
# CUSTOM CSS: GRADASI PASTEL BERGERAK, ELEMEN MELAYANG, GLASSMORPHISM & FONT
# ==============================================================================
def inject_custom_css() -> None:
    """Menyuntikkan CSS tema Happy Weekend ke aplikasi Streamlit."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800&display=swap');

        /* Font ceria global */
        html, body, [class*="css"] {
            font-family: 'Nunito', sans-serif;
            color: #1F2937;
        }

        h1, h2, h3, .hero-title {
            font-family: 'Fredoka', sans-serif !important;
            letter-spacing: 0.2px;
        }

        /* Background gradasi pastel bergerak (oranye, pink, biru langit) */
        .stApp {
            background: linear-gradient(
                -45deg,
                #FFD6A5,
                #FFB5C5,
                #A0E7E5,
                #FFE5B4,
                #FFC6DF,
                #B5EAEA
            );
            background-size: 400% 400%;
            animation: pastelGradientShift 18s ease infinite;
        }

        @keyframes pastelGradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        /* Lapisan elemen melayang (awan, balon, emoji pantai) */
        .floating-elements {
            position: fixed;
            inset: 0;
            overflow: hidden;
            pointer-events: none;
            z-index: 0;
        }

        .floating-item {
            position: absolute;
            opacity: 0.55;
            user-select: none;
            filter: drop-shadow(0 6px 12px rgba(255, 255, 255, 0.45));
            animation: floatDrift var(--dur, 16s) ease-in-out infinite;
            animation-delay: var(--delay, 0s);
        }

        @keyframes floatDrift {
            0%, 100% {
                transform: translateY(0px) translateX(0px) rotate(0deg);
            }
            33% {
                transform: translateY(-22px) translateX(14px) rotate(5deg);
            }
            66% {
                transform: translateY(12px) translateX(-12px) rotate(-4deg);
            }
        }

        /* Pastikan konten utama berada di atas elemen melayang */
        .main .block-container {
            position: relative;
            z-index: 1;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        /* Sidebar bergaya glassmorphism */
        section[data-testid="stSidebar"] > div {
            background: rgba(255, 255, 255, 0.58) !important;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border-right: 1px solid rgba(255, 255, 255, 0.75);
        }

        /* Kartu Glassmorphism */
        .glass-card {
            background: rgba(255, 255, 255, 0.58);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1.5px solid rgba(255, 255, 255, 0.78);
            border-radius: 22px;
            padding: 1.25rem 1.5rem;
            box-shadow: 0 10px 30px rgba(255, 132, 168, 0.12);
            margin-bottom: 1rem;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        .glass-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 34px rgba(100, 181, 246, 0.18);
        }

        .hero-card {
            background: linear-gradient(
                135deg,
                rgba(255, 255, 255, 0.72),
                rgba(255, 240, 245, 0.62)
            );
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 2px solid rgba(255, 255, 255, 0.85);
            border-radius: 26px;
            padding: 1.6rem 2rem;
            box-shadow: 0 14px 36px rgba(255, 111, 145, 0.16);
            margin-bottom: 1.3rem;
            text-align: center;
        }

        .hero-title {
            font-size: clamp(1.75rem, 3.2vw, 2.7rem);
            font-weight: 700;
            background: linear-gradient(90deg, #FF6B6B, #FF8E53, #3B82F6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            line-height: 1.2;
        }

        .hero-subtitle {
            font-size: 1.05rem;
            color: #4B5563;
            font-weight: 600;
            margin-top: 0.45rem;
            margin-bottom: 0;
        }

        .kpi-card {
            background: rgba(255, 255, 255, 0.62);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1.5px solid rgba(255, 255, 255, 0.82);
            border-radius: 20px;
            padding: 1rem 1.2rem;
            box-shadow: 0 8px 24px rgba(31, 41, 55, 0.06);
            text-align: center;
        }

        .kpi-label {
            font-size: 0.88rem;
            font-weight: 700;
            color: #6B7280;
            margin-bottom: 0.2rem;
        }

        .kpi-value {
            font-family: 'Fredoka', sans-serif;
            font-size: 1.85rem;
            font-weight: 700;
            color: #1F2937;
            line-height: 1.15;
        }

        .kpi-sub {
            font-size: 0.8rem;
            color: #FF6F91;
            font-weight: 700;
            margin-top: 0.15rem;
        }

        /* Tab pills bergaya glassmorphism */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background: rgba(255, 255, 255, 0.45);
            padding: 8px;
            border-radius: 18px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.7);
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 12px;
            padding: 8px 18px;
            font-family: 'Fredoka', sans-serif;
            font-weight: 600;
            font-size: 1rem;
            color: #374151;
            background: transparent;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #FF9A8B, #FF6A88) !important;
            color: white !important;
            box-shadow: 0 4px 14px rgba(255, 106, 136, 0.32);
        }

        /* Tombol unduh & tombol utama */
        .stDownloadButton > button, .stButton > button {
            border-radius: 14px !important;
            border: 1px solid rgba(255, 255, 255, 0.85) !important;
            background: rgba(255, 255, 255, 0.72) !important;
            color: #1F2937 !important;
            font-weight: 700 !important;
            backdrop-filter: blur(8px);
            transition: all 0.2s ease;
        }

        .stDownloadButton > button:hover, .stButton > button:hover {
            background: linear-gradient(135deg, #FF9A8B, #FF6F91) !important;
            color: white !important;
            transform: translateY(-1px);
        }

        /* Dataframes & Chat */
        [data-testid="stDataFrame"], [data-testid="stChatMessage"] {
            background: rgba(255, 255, 255, 0.65) !important;
            backdrop-filter: blur(10px);
            border-radius: 16px !important;
            border: 1px solid rgba(255, 255, 255, 0.8);
            padding: 0.4rem;
        }
        </style>

        <div class="floating-elements" aria-hidden="true">
            <div class="floating-item" style="top: 6%; left: 5%; font-size: 2.8rem; --dur: 17s; --delay: 0s;">☁️</div>
            <div class="floating-item" style="top: 14%; right: 7%; font-size: 2.6rem; --dur: 15s; --delay: 2s;">🎈</div>
            <div class="floating-item" style="top: 32%; left: 3%; font-size: 2.4rem; --dur: 19s; --delay: 1s;">🌴</div>
            <div class="floating-item" style="top: 48%; right: 4%; font-size: 2.7rem; --dur: 16s; --delay: 3s;">☁️</div>
            <div class="floating-item" style="top: 68%; left: 6%; font-size: 2.4rem; --dur: 20s; --delay: 4s;">🏖️</div>
            <div class="floating-item" style="top: 78%; right: 9%; font-size: 2.3rem; --dur: 14s; --delay: 1.5s;">🐚</div>
            <div class="floating-item" style="top: 22%; left: 46%; font-size: 2.1rem; --dur: 22s; --delay: 2.5s;">☀️</div>
            <div class="floating-item" style="top: 86%; left: 38%; font-size: 2.2rem; --dur: 18s; --delay: 0.8s;">🌊</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# PEMROSESAN DATA
# ==============================================================================
def find_dataset_path() -> Optional[Path]:
    """Mencari file dataset Excel di folder aplikasi (mendukung data_rating.xlsx atau data rating.xlsx)."""
    base_dir = Path(__file__).resolve().parent
    candidates = [
        base_dir / "data_rating.xlsx",
        base_dir / "data_rating.xlsx",
        Path("data_rating.xlsx"),
        Path("data_rating.xlsx"),
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def parse_rating_string(raw_val: object) -> Tuple[Optional[float], Optional[int]]:
    """
    Memisahkan teks rating seperti '4.2 (5506)', '4,9 (10)', '4,5 (1,292)',
    '4.4 (1.098)', '4,3 (5,6 rbu)', atau format tidak standar menjadi (rating, jumlah_ulasan).
    """
    if pd.isna(raw_val):
        return None, None
    text = str(raw_val).strip()
    if not text:
        return None, None

    parts = text.split("(", 1)
    rating_part = parts[0].strip().replace(",", ".")
    match_rating = re.search(r"\d+(?:\.\d+)?", rating_part)
    rating = float(match_rating.group()) if match_rating else None

    # Menangani typo titik desimal yang hilang (misal '41' -> 4.1)
    if rating is not None and 10 <= rating <= 50:
        rating = round(rating / 10.0, 2)
    if rating is not None and (rating < 0 or rating > 5):
        rating = None

    reviews = None
    if len(parts) > 1:
        review_part = parts[1].lower().strip()
        if "rb" in review_part or "k" in review_part:
            match_rev = re.search(r"\d+(?:[.,]\d+)?", review_part)
            if match_rev:
                reviews = int(round(float(match_rev.group().replace(",", ".")) * 1000))
        else:
            digits = re.sub(r"[^\d]", "", review_part)
            if digits:
                reviews = int(digits)

    return rating, reviews


def _detect_header_row(excel_path: Path) -> int:
    """Mendeteksi baris header secara otomatis pada sheet Excel (jika ada baris kosong di atas)."""
    preview = pd.read_excel(excel_path, header=None, nrows=10, engine="openpyxl")
    for idx, row in preview.iterrows():
        row_text = " ".join(str(v).lower() for v in row.dropna().tolist())
        if "tempat" in row_text and ("kota" in row_text or "daerah" in row_text or "no" in row_text):
            return int(idx)
    return 0


@st.cache_data(show_spinner=False)
def load_and_clean_data(file_path_str: str) -> Tuple[pd.DataFrame, dict]:
    """Membaca, membersihkan nama kolom, memisahkan rating, dan memetakan koordinat."""
    excel_path = Path(file_path_str)
    header_row = _detect_header_row(excel_path)
    raw_df = pd.read_excel(excel_path, header=header_row, engine="openpyxl")
    raw_rows = len(raw_df)

    # Bersihkan nama kolom asli
    raw_df.columns = [re.sub(r"\s+", " ", str(col)).strip() for col in raw_df.columns]

    # Pemetaan kolom fleksibel berdasarkan kata kunci nama kolom
    col_map = {}
    for col in raw_df.columns:
        low = col.lower()
        if low == "no" or low.startswith("no"):
            col_map[col] = "no"
        elif "kota" in low or "daerah" in low or "kabupaten" in low:
            col_map[col] = "kabupaten_kota"
        elif "tempat" in low or "wisata" in low or "objek" in low:
            col_map[col] = "tempat"
        elif "rating" in low:
            col_map[col] = "rating_mentah"

    df = raw_df.rename(columns=col_map).copy()
    expected = ["no", "kabupaten_kota", "tempat", "rating_mentah"]
    for req in expected:
        if req not in df.columns:
            raise ValueError(f"Kolom wajib '{req}' tidak ditemukan pada dataset. Kolom terdeteksi: {list(df.columns)}")

    df = df[expected].copy()

    # Hapus baris kosong total & rapikan spasi teks
    df = df.dropna(subset=["kabupaten_kota", "tempat"]).copy()
    df["kabupaten_kota"] = df["kabupaten_kota"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    df["tempat"] = df["tempat"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)

    # Pisahkan kolom rating menjadi rating & jumlah_ulasan
    parsed = df["rating_mentah"].apply(parse_rating_string)
    df["rating"] = parsed.apply(lambda x: x[0])
    df["jumlah_ulasan"] = parsed.apply(lambda x: x[1])

    missing_rating_rows = int(df["rating"].isna().sum())
    missing_review_rows = int(df["jumlah_ulasan"].isna().sum())

    # Tangani data kosong: buang baris tanpa rating valid, isi ulasan kosong dengan 0
    df = df.dropna(subset=["rating"]).copy()
    df["rating"] = df["rating"].astype(float).round(2)
    df["jumlah_ulasan"] = df["jumlah_ulasan"].fillna(0).astype(int)
    df["no"] = pd.to_numeric(df["no"], errors="coerce").fillna(0).astype(int)

    # Tambahkan koordinat centroid tiap kabupaten/kota
    df["latitude"] = df["kabupaten_kota"].map(lambda k: LAMPUNG_CENTROIDS.get(k, (None, None))[0])
    df["longitude"] = df["kabupaten_kota"].map(lambda k: LAMPUNG_CENTROIDS.get(k, (None, None))[1])

    # Urutkan kembali kolom bersih
    df = df[
        [
            "no",
            "kabupaten_kota",
            "tempat",
            "rating",
            "jumlah_ulasan",
            "latitude",
            "longitude",
            "rating_mentah",
        ]
    ].reset_index(drop=True)

    cleaning_meta = {
        "raw_rows": raw_rows,
        "clean_rows": len(df),
        "missing_rating_dropped": missing_rating_rows,
        "missing_review_filled_zero": missing_review_rows,
        "file_name": excel_path.name,
    }
    return df, cleaning_meta


# ==============================================================================
# VISUALISASI PLOTLY
# ==============================================================================
def style_plotly_layout(fig, title: str, height: int = 470):
    """Menerapkan gaya visual pastel/glassmorphism konsisten pada grafik Plotly."""
    fig.update_layout(
        title=dict(text=title, font=dict(family="Fredoka, sans-serif", size=19, color="#1F2937")),
        height=height,
        paper_bgcolor="rgba(255, 255, 255, 0.55)",
        plot_bgcolor="rgba(255, 255, 255, 0.40)",
        font=dict(family="Nunito, sans-serif", color="#1F2937"),
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(
            bgcolor="rgba(255,255,255,0.65)",
            bordercolor="rgba(255,255,255,0.9)",
            borderwidth=1,
        ),
    )
    return fig


def build_scatter_chart(df: pd.DataFrame, use_log_y: bool) -> object:
    """Grafik sebar: Rating vs Jumlah Ulasan berwarna per Kabupaten/Kota."""
    fig = px.scatter(
        df,
        x="rating",
        y="jumlah_ulasan",
        color="kabupaten_kota",
        hover_name="tempat",
        hover_data={
            "kabupaten_kota": True,
            "rating": ":.2f",
            "jumlah_ulasan": ":,",
        },
        color_discrete_sequence=PASTEL_DISCRETE_COLORS,
        log_y=use_log_y,
        labels={
            "rating": "Rating Wisata (1.0 - 5.0)",
            "jumlah_ulasan": "Jumlah Ulasan" + (" (Skala Log)" if use_log_y else ""),
            "kabupaten_kota": "Kabupaten/Kota",
        },
    )
    fig.update_traces(marker=dict(size=10, opacity=0.82, line=dict(width=1, color="white")))
    fig.update_xaxes(showgrid=True, gridcolor="rgba(255,255,255,0.6)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.6)")
    return style_plotly_layout(fig, "✨ Sebaran Rating vs Jumlah Ulasan Destinasi Wisata", height=500)


def build_bar_chart(df: pd.DataFrame, metric_choice: str, sort_choice: str) -> object:
    """Diagram batang: Rata-rata Rating atau Jumlah Wisata per Kabupaten/Kota."""
    agg = (
        df.groupby("kabupaten_kota", as_index=False)
        .agg(
            jumlah_wisata=("tempat", "count"),
            rata_rata_rating=("rating", "mean"),
            total_ulasan=("jumlah_ulasan", "sum"),
        )
    )
    agg["rata_rata_rating"] = agg["rata_rata_rating"].round(2)

    y_col = "rata_rata_rating" if metric_choice == "Rata-rata Rating" else "jumlah_wisata"

    if sort_choice == "Tertinggi → Terendah":
        agg = agg.sort_values(y_col, ascending=False)
    elif sort_choice == "Terendah → Tertinggi":
        agg = agg.sort_values(y_col, ascending=True)
    else:
        agg = agg.sort_values("kabupaten_kota", ascending=True)

    fig = px.bar(
        agg,
        x="kabupaten_kota",
        y=y_col,
        color=y_col,
        text=y_col,
        color_continuous_scale=["#A0E7E5", "#FFB5C5", "#FF6F91"],
        hover_data={
            "jumlah_wisata": ":,",
            "rata_rata_rating": ":.2f",
            "total_ulasan": ":,",
        },
        labels={
            "kabupaten_kota": "Kabupaten/Kota",
            "rata_rata_rating": "Rata-rata Rating",
            "jumlah_wisata": "Jumlah Wisata",
            "total_ulasan": "Total Ulasan",
        },
    )
    text_fmt = "%{text:.2f}" if y_col == "rata_rata_rating" else "%{text:,}"
    fig.update_traces(texttemplate=text_fmt, textposition="outside", marker_line_color="white", marker_line_width=1.2)
    fig.update_xaxes(tickangle=-30)
    if y_col == "rata_rata_rating":
        fig.update_yaxes(range=[0, 5.4])
    return style_plotly_layout(fig, f"📊 {metric_choice} per Kabupaten/Kota", height=480)


def build_map_chart(df: pd.DataFrame) -> object:
    """Peta tematik gelembung Lampung: warna berdasarkan rata-rata rating, ukuran berdasarkan total ulasan."""
    map_df = (
        df.dropna(subset=["latitude", "longitude"])
        .groupby(["kabupaten_kota", "latitude", "longitude"], as_index=False)
        .agg(
            rata_rata_rating=("rating", "mean"),
            total_ulasan=("jumlah_ulasan", "sum"),
            jumlah_wisata=("tempat", "count"),
        )
    )
    map_df["rata_rata_rating"] = map_df["rata_rata_rating"].round(2)

    # Cari 1 tempat unggulan (skor kombinasi rating & ulasan) per kabupaten untuk hover
    top_spots = (
        df.sort_values(["rating", "jumlah_ulasan"], ascending=[False, False])
        .groupby("kabupaten_kota", as_index=False)
        .first()[["kabupaten_kota", "tempat"]]
        .rename(columns={"tempat": "wisata_unggulan"})
    )
    map_df = map_df.merge(top_spots, on="kabupaten_kota", how="left")
    map_df["ukuran_gelembung"] = map_df["total_ulasan"].clip(lower=1)

    scatter_fn = getattr(px, "scatter_map", None) or px.scatter_mapbox
    kwargs = dict(
        data_frame=map_df,
        lat="latitude",
        lon="longitude",
        color="rata_rata_rating",
        size="ukuran_gelembung",
        size_max=44,
        hover_name="kabupaten_kota",
        hover_data={
            "latitude": False,
            "longitude": False,
            "ukuran_gelembung": False,
            "rata_rata_rating": ":.2f",
            "total_ulasan": ":,",
            "jumlah_wisata": ":,",
            "wisata_unggulan": True,
        },
        color_continuous_scale=["#60A5FA", "#FBBF24", "#FF6F91"],
        zoom=7.4,
        center={"lat": -4.95, "lon": 104.95},
        labels={
            "rata_rata_rating": "Rata-rata Rating",
            "total_ulasan": "Total Ulasan",
            "jumlah_wisata": "Jumlah Wisata",
            "wisata_unggulan": "Wisata Rating Tertinggi",
        },
    )

    if scatter_fn is getattr(px, "scatter_map", None):
        kwargs["map_style"] = "open-street-map"
    else:
        kwargs["mapbox_style"] = "open-street-map"

    fig = scatter_fn(**kwargs)
    return style_plotly_layout(fig, "🗺️ Peta Tematik Wisata Lampung (Warna: Rata-rata Rating | Ukuran: Total Ulasan)", height=540)


# ==============================================================================
# CHATBOT: LOGIKA PANDAS + INTEGRASI OPSIONAL CLAUDE API
# ==============================================================================
def _detect_regions_in_query(query_lower: str, available_regions: list) -> list:
    """Mendeteksi nama kabupaten/kota yang disebut dalam pertanyaan pengguna."""
    found = []
    # Urutkan alias terpanjang dulu agar 'tulang bawang barat' cocok sebelum 'tulang bawang'
    for alias in sorted(REGION_ALIASES.keys(), key=len, reverse=True):
        canonical = REGION_ALIASES[alias]
        if re.search(rf"\b{re.escape(alias)}\b", query_lower):
            if canonical in available_regions and canonical not in found:
                found.append(canonical)
    return found


def _detect_category_keyword(query_lower: str) -> Optional[str]:
    """Mendeteksi kata kunci jenis wisata (pantai, pulau, air terjun, dll.)."""
    keywords = [
        "air terjun",
        "pantai",
        "pulau",
        "curup",
        "curug",
        "bukit",
        "gunung",
        "danau",
        "taman",
        "museum",
        "kolam",
        "bendungan",
        "gua",
        "goa",
        "hutan",
        "kebun",
        "embung",
        "teluk",
        "wisata alam",
        "agro",
    ]
    for kw in keywords:
        if kw in query_lower:
            return kw
    return None


def _format_places_markdown(sub_df: pd.DataFrame, limit: int = 5) -> str:
    """Memformat daftar destinasi menjadi bullet Markdown yang rapi."""
    lines = []
    for _, row in sub_df.head(limit).iterrows():
        lines.append(
            f"- **{row['tempat']}** ({row['kabupaten_kota']}) — ⭐ **{row['rating']:.1f}** ({row['jumlah_ulasan']:,} ulasan)"
        )
    return "\n".join(lines)


def answer_with_pandas(query: str, df_full: pd.DataFrame) -> str:
    """Menjawab pertanyaan berbasis dataset wisata Lampung menggunakan logika Pandas."""
    q = query.strip()
    q_low = q.lower()
    regions = _detect_regions_in_query(q_low, df_full["kabupaten_kota"].unique().tolist())
    category_kw = _detect_category_keyword(q_low)

    # Filter subset awal jika user menyebut kabupaten atau jenis tempat tertentu
    work_df = df_full.copy()
    scope_desc = "seluruh Provinsi Lampung"
    if regions:
        work_df = work_df[work_df["kabupaten_kota"].isin(regions)]
        scope_desc = ", ".join(regions)
    if category_kw:
        cat_match = work_df[work_df["tempat"].str.lower().str.contains(re.escape(category_kw), na=False)]
        if not cat_match.empty:
            work_df = cat_match
            scope_desc = f"kategori '{category_kw}' di {scope_desc}"

    if work_df.empty:
        return "Maaf, saya tidak menemukan data yang cocok dengan kriteria tersebut di dataset wisata Lampung."

    # 1. Perbandingan antar 2+ kabupaten
    if len(regions) >= 2 and any(w in q_low for w in ["banding", "vs", "dibanding", "perbandingan"]):
        comp = (
            work_df.groupby("kabupaten_kota", as_index=False)
            .agg(
                jumlah_wisata=("tempat", "count"),
                rata_rating=("rating", "mean"),
                total_ulasan=("jumlah_ulasan", "sum"),
            )
            .sort_values("rata_rating", ascending=False)
        )
        rows_md = "\n".join(
            f"- **{r['kabupaten_kota']}**: {r['jumlah_wisata']} destinasi | Rata-rata ⭐ **{r['rata_rating']:.2f}** | Total {r['total_ulasan']:,} ulasan"
            for _, r in comp.iterrows()
        )
        return f"Berikut perbandingan wisata untuk **{scope_desc}**:\n\n{rows_md}"

    # 2. Jumlah wisata per kabupaten
    if ("jumlah" in q_low or "berapa" in q_low or "banyak" in q_low) and any(
        w in q_low for w in ["per kabupaten", "tiap kabupaten", "setiap kabupaten", "per kota", "masing-masing", "daerah"]
    ):
        counts = (
            df_full.groupby("kabupaten_kota", as_index=False)
            .agg(jumlah_wisata=("tempat", "count"), rata_rating=("rating", "mean"))
            .sort_values("jumlah_wisata", ascending=False)
        )
        lines = [
            f"{i}. **{r['kabupaten_kota']}**: **{r['jumlah_wisata']}** wisata (rata-rata ⭐ {r['rata_rating']:.2f})"
            for i, (_, r) in enumerate(counts.iterrows(), start=1)
        ]
        return f"Total terdapat **{len(df_full):,}** destinasi wisata di **{len(counts)}** kabupaten/kota Lampung:\n\n" + "\n".join(lines)

    # 3. Rata-rata rating per kabupaten atau untuk kabupaten spesifik
    if "rata-rata" in q_low or "rata rata" in q_low or "average" in q_low:
        if not regions and ("kabupaten" in q_low or "daerah" in q_low or "kota" in q_low):
            avg_df = (
                df_full.groupby("kabupaten_kota", as_index=False)
                .agg(rata_rating=("rating", "mean"), jumlah_wisata=("tempat", "count"))
                .sort_values("rata_rating", ascending=False)
            )
            lines = [
                f"{i}. **{r['kabupaten_kota']}**: ⭐ **{r['rata_rating']:.2f}** ({r['jumlah_wisata']} wisata)"
                for i, (_, r) in enumerate(avg_df.iterrows(), start=1)
            ]
            return "Rata-rata rating wisata per kabupaten/kota di Lampung:\n\n" + "\n".join(lines)
        avg_val = work_df["rating"].mean()
        return (
            f"Rata-rata rating untuk **{scope_desc}** adalah ⭐ **{avg_val:.2f}** "
            f"(dari **{len(work_df):,}** destinasi dengan total **{work_df['jumlah_ulasan'].sum():,}** ulasan)."
        )

    # 4. Berapa jumlah wisata di kabupaten/kategori tertentu
    if any(w in q_low for w in ["berapa jumlah", "berapa banyak", "ada berapa", "total wisata"]):
        return (
            f"Terdapat **{len(work_df):,}** destinasi wisata pada **{scope_desc}**, "
            f"dengan rata-rata rating ⭐ **{work_df['rating'].mean():.2f}** dan total **{work_df['jumlah_ulasan'].sum():,}** ulasan."
        )

    # 5. Wisata ulasan terbanyak / terpopuler
    if any(w in q_low for w in ["ulasan terbanyak", "paling banyak ulasan", "paling populer", "paling ramai", "review terbanyak", "populer"]):
        top_rev = work_df.sort_values(["jumlah_ulasan", "rating"], ascending=[False, False])
        return f"Berikut destinasi dengan **ulasan terbanyak** di **{scope_desc}**:\n\n{_format_places_markdown(top_rev, limit=5)}"

    # 6. Wisata rating terendah
    if any(w in q_low for w in ["terendah", "paling rendah", "terburuk", "kurang bagus"]):
        low_df = work_df.sort_values(["rating", "jumlah_ulasan"], ascending=[True, False])
        return f"Berikut destinasi dengan **rating terendah** di **{scope_desc}**:\n\n{_format_places_markdown(low_df, limit=5)}"

    # 7. Wisata rating tertinggi / terbaik / rekomendasi
    if any(w in q_low for w in ["tertinggi", "terbaik", "paling bagus", "top", "rekomendasi", "rekomen", "bagus", "favorit"]):
        # Jika minta rating tertinggi murni vs berbobot ulasan, tampilkan keduanya agar informatif
        top_pure = work_df.sort_values(["rating", "jumlah_ulasan"], ascending=[False, False])
        msg = f"Berikut destinasi dengan **rating tertinggi** di **{scope_desc}**:\n\n{_format_places_markdown(top_pure, limit=5)}"
        popular_high = work_df[work_df["jumlah_ulasan"] >= 100].sort_values(["rating", "jumlah_ulasan"], ascending=[False, False])
        if not popular_high.empty and top_pure.iloc[0]["jumlah_ulasan"] < 50:
            msg += f"\n\n💡 *Pilihan populer (≥100 ulasan) dengan rating tertinggi:*\n{_format_places_markdown(popular_high, limit=3)}"
        return msg

    # 8. Pencarian nama tempat spesifik dari teks pertanyaan
    tokens = [t for t in re.findall(r"[a-zA-Z0-9]+", q_low) if len(t) >= 4 and t not in {"wisata", "tempat", "lampung", "rating", "dimana", "berapa"}]
    if tokens:
        pattern = "|".join(re.escape(t) for t in tokens)
        matched_places = work_df[work_df["tempat"].str.lower().str.contains(pattern, na=False)].sort_values(
            ["jumlah_ulasan", "rating"], ascending=[False, False]
        )
        if not matched_places.empty:
            return f"Saya menemukan **{len(matched_places)}** tempat yang relevan di dataset:\n\n{_format_places_markdown(matched_places, limit=5)}"

    # 9. Jika menyebut region/kategori tanpa intent khusus
    if regions or category_kw:
        top_spot = work_df.sort_values(["rating", "jumlah_ulasan"], ascending=[False, False])
        return (
            f"Ringkasan **{scope_desc}**: ada **{len(work_df):,}** destinasi dengan rata-rata rating ⭐ **{work_df['rating'].mean():.2f}**.\n\n"
            f"Top 5 destinasi:\n{_format_places_markdown(top_spot, limit=5)}"
        )

    # 10. Panduan fallback
    return (
        "Halo! Saya asisten wisata **Happy Weekend Lampung** 🌴. Kamu bisa bertanya seputar dataset, misalnya:\n"
        "- *\"Wisata dengan rating tertinggi di Pesawaran?\"*\n"
        "- *\"Berapa jumlah wisata per kabupaten?\"*\n"
        "- *\"Top 5 wisata paling banyak ulasan di Bandar Lampung?\"*\n"
        "- *\"Rekomendasi pantai terbaik di Lampung Selatan\"*\n"
        "- *\"Bandingkan Pesawaran dan Lampung Selatan\"*"
    )


def get_claude_api_key(user_input_key: str) -> Optional[str]:
    """Mengambil Anthropic API Key dari input pengguna, st.secrets, atau environment variable."""
    if user_input_key and user_input_key.strip():
        return user_input_key.strip()
    try:
        secret_key = st.secrets.get("ANTHROPIC_API_KEY")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass
    env_key = os.environ.get("ANTHROPIC_API_KEY")
    return env_key.strip() if env_key else None


def answer_with_claude(query: str, df_full: pd.DataFrame, api_key: str) -> Optional[str]:
    """Menjawab pertanyaan menggunakan Anthropic Claude API dengan konteks ringkas hasil Pandas."""
    q_low = query.lower()
    regions = _detect_regions_in_query(q_low, df_full["kabupaten_kota"].unique().tolist())
    summary_by_region = (
        df_full.groupby("kabupaten_kota", as_index=False)
        .agg(jumlah=("tempat", "count"), avg_rating=("rating", "mean"), total_ulasan=("jumlah_ulasan", "sum"))
        .round(2)
        .to_string(index=False)
    )

    context_df = df_full[df_full["kabupaten_kota"].isin(regions)] if regions else df_full
    top_rating_sample = context_df.sort_values(["rating", "jumlah_ulasan"], ascending=[False, False]).head(15)[
        ["kabupaten_kota", "tempat", "rating", "jumlah_ulasan"]
    ].to_string(index=False)
    top_review_sample = context_df.sort_values(["jumlah_ulasan", "rating"], ascending=[False, False]).head(15)[
        ["kabupaten_kota", "tempat", "rating", "jumlah_ulasan"]
    ].to_string(index=False)

    system_prompt = (
        "Kamu adalah asisten wisata ceria bernama Happy Weekend Lampung. "
        "Jawablah pertanyaan pengguna dalam Bahasa Indonesia secara akurat HANYA berdasarkan data berikut. "
        "Jangan mengarang angka atau tempat di luar data."
    )
    user_content = (
        f"Total baris dataset: {len(df_full)}\n\n"
        f"Ringkasan per kabupaten/kota:\n{summary_by_region}\n\n"
        f"Sampel rating tertinggi:\n{top_rating_sample}\n\n"
        f"Sampel ulasan terbanyak:\n{top_review_sample}\n\n"
        f"Pertanyaan pengguna: {query}"
    )

    payload = json.dumps(
        {
            "model": "claude-sonnet-5-5",
            "max_tokens": 512,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_content}],
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            blocks = data.get("content", [])
            texts = [b.get("text", "") for b in blocks if b.get("type") == "text"]
            return "\n".join(texts).strip() or None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError):
        return None


# ==============================================================================
# APLIKASI UTAMA
# ==============================================================================
def main() -> None:
    inject_custom_css()

    dataset_path = find_dataset_path()
    if dataset_path is None:
        st.error(
            "❌ File dataset `data_rating.xlsx` atau `data_rating.xlsx` tidak ditemukan di folder proyek. "
            "Pastikan file Excel berada satu folder dengan `app.py`."
        )
        st.stop()

    df, meta = load_and_clean_data(str(dataset_path))

    # Hero Header Glassmorphism
    st.markdown(
        """
        <div class="hero-card">
            <h1 class="hero-title">🌴 Happy Weekend: Jelajah Wisata Lampung</h1>
            <p class="hero-subtitle">
                Temukan destinasi liburan akhir pekan terbaik di Bumi Ruwa Jurai — eksplorasi rating, ulasan, peta interaktif, dan asisten wisata pintar! ☀️🏖️
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar Pencarian & Filter
    st.sidebar.markdown("## 🧭 Pencarian Wisata")
    all_regions = sorted(df["kabupaten_kota"].unique().tolist())
    selected_regions = st.sidebar.multiselect(
        "📍 Filter Kabupaten/Kota",
        options=all_regions,
        default=all_regions,
        help="Pilih satu atau beberapa kabupaten/kota di Lampung.",
    )

    min_r = float(df["rating"].min())
    max_r = float(df["rating"].max())
    rating_range = st.sidebar.slider(
        "⭐ Rentang Rating",
        min_value=min_r,
        max_value=max_r,
        value=(min_r, max_r),
        step=0.1,
    )

    search_query = st.sidebar.text_input(
        "🔍 Cari Nama Objek Wisata",
        placeholder="Misal: Pantai, Pulau, Curup...",
    ).strip()

    with st.sidebar.expander("🤖 Pengaturan Chatbot (Opsional)"):
        st.caption("Secara default chatbot berjalan otomatis menggunakan logika Pandas. Masukkan Claude API Key jika ingin mengaktifkan mode Claude AI.")
        manual_api_key = st.text_input("Anthropic API Key", type="password", placeholder="sk-ant-...")
    claude_key = get_claude_api_key(manual_api_key)

    # Terapkan filter
    filtered_df = df[
        (df["kabupaten_kota"].isin(selected_regions))
        & (df["rating"] >= rating_range[0])
        & (df["rating"] <= rating_range[1])
    ].copy()

    if search_query:
        filtered_df = filtered_df[
            filtered_df["tempat"].str.contains(re.escape(search_query), case=False, na=False)
        ]

    st.sidebar.markdown("---")
    st.sidebar.success(f"Menampilkan **{len(filtered_df):,}** dari **{len(df):,}** wisata")

    # Kartu KPI Ringkasan
    col1, col2, col3, col4 = st.columns(4)
    avg_rating_val = f"{filtered_df['rating'].mean():.2f}" if not filtered_df.empty else "-"
    total_reviews_val = f"{filtered_df['jumlah_ulasan'].sum():,}" if not filtered_df.empty else "0"
    region_count_val = f"{filtered_df['kabupaten_kota'].nunique()}" if not filtered_df.empty else "0"

    kpis = [
        (col1, "🏝️ Total Objek Wisata", f"{len(filtered_df):,}", f"dari {len(df):,} data bersih"),
        (col2, "⭐ Rata-rata Rating", avg_rating_val, f"Skala {rating_range[0]:.1f} - {rating_range[1]:.1f}"),
        (col3, "💬 Total Ulasan", total_reviews_val, "Akumulasi pengulas"),
        (col4, "📍 Kabupaten/Kota", region_count_val, "Wilayah aktif terpilih"),
    ]
    for col, label, value, sub in kpis:
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{value}</div>
                    <div class="kpi-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.write("")

    # Tab Utama
    tab_viz, tab_info, tab_chat = st.tabs(
        ["📊 Visualisasi Interaktif", "📋 Informasi Dataset", "🤖 Chatbot Wisata"]
    )

    # --------------------------------------------------------------------------
    # TAB 1: VISUALISASI INTERAKTIF (PLOTLY)
    # --------------------------------------------------------------------------
    with tab_viz:
        if filtered_df.empty:
            st.warning("Tidak ada objek wisata yang cocok dengan filter saat ini. Silakan ubah filter di sidebar.")
        else:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            use_log_scale = st.checkbox(
                "Gunakan skala logaritmik pada sumbu Jumlah Ulasan (mempermudah membaca tempat dengan puluhan hingga belasan ribu ulasan)",
                value=True,
            )
            st.plotly_chart(build_scatter_chart(filtered_df, use_log_scale), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            b_col1, b_col2 = st.columns(2)
            with b_col1:
                metric_opt = st.radio(
                    "Pilih Metrik Diagram Batang:",
                    options=["Rata-rata Rating", "Jumlah Wisata"],
                    horizontal=True,
                )
            with b_col2:
                sort_opt = st.selectbox(
                    "Urutkan Berdasarkan:",
                    options=["Tertinggi → Terendah", "Terendah → Tertinggi", "Abjad A → Z"],
                )
            st.plotly_chart(build_bar_chart(filtered_df, metric_opt, sort_opt), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.plotly_chart(build_map_chart(filtered_df), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # TAB 2: INFORMASI DATASET
    # --------------------------------------------------------------------------
    with tab_info:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📦 Ringkasan & Kualitas Dataset")

        scope_choice = st.radio(
            "Tampilkan informasi untuk:",
            options=["Data Terfilter (Sesuai Sidebar)", "Seluruh Dataset Bersih"],
            horizontal=True,
        )
        info_df = filtered_df if scope_choice.startswith("Data Terfilter") else df

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Jumlah Baris", f"{info_df.shape[0]:,}")
        m2.metric("Jumlah Kolom", f"{info_df.shape[1]}")
        m3.metric("Nilai Kosong (Null)", f"{int(info_df.isna().sum().sum())}")
        m4.metric("Sumber File", meta["file_name"])

        st.caption(
            f"Catatan pembersihan otomatis: dari {meta['raw_rows']:,} baris mentah, "
            f"{meta['clean_rows']:,} baris valid berhasil dimuat, "
            f"{meta['missing_review_filled_zero']} ulasan kosong diisi 0, "
            "serta koordinat centroid untuk 15 kabupaten/kota Lampung ditambahkan."
        )
        st.markdown("</div>", unsafe_allow_html=True)

        c_left, c_right = st.columns([1, 1.3])
        with c_left:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.subheader("🧬 Tipe Data Kolom")
            dtype_df = pd.DataFrame(
                {
                    "Nama Kolom": info_df.columns,
                    "Tipe Data": [str(t) for t in info_df.dtypes],
                    "Non-Null": [int(info_df[c].notna().sum()) for c in info_df.columns],
                    "Contoh Nilai": [
                        str(info_df[c].dropna().iloc[0]) if not info_df[c].dropna().empty else "-"
                        for c in info_df.columns
                    ],
                }
            )
            st.dataframe(dtype_df, width="stretch", hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c_right:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.subheader("📐 Statistik Deskriptif")
            if not info_df.empty:
                desc_df = info_df[["rating", "jumlah_ulasan", "latitude", "longitude"]].describe().round(2)
                st.dataframe(desc_df, width="stretch")
            else:
                st.info("Data kosong.")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("🔎 Pratinjau Tabel Dataset")
        display_cols = ["no", "kabupaten_kota", "tempat", "rating", "jumlah_ulasan", "latitude", "longitude"]
        st.dataframe(info_df[display_cols], width="stretch", hide_index=True, height=380)

        csv_bytes = info_df[display_cols].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇️ Unduh Dataset sebagai CSV",
            data=csv_bytes,
            file_name="wisata_lampung_bersih.csv",
            mime="text/csv",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # TAB 3: CHATBOT WISATA LAMPUNG
    # --------------------------------------------------------------------------
    with tab_chat:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        mode_label = "Claude API + Konteks Pandas" if claude_key else "Logika Pandas (Offline / Tanpa API Key)"
        st.subheader(f"💬 Tanya Asisten Wisata Lampung ({mode_label})")
        st.write("Tanyakan rekomendasi tempat wisata, statistik kabupaten/kota, rating tertinggi, atau jumlah ulasan!")

        # Contoh pertanyaan cepat
        sample_questions = [
            "Wisata dengan rating tertinggi di Pesawaran?",
            "Berapa jumlah wisata per kabupaten?",
            "Top 5 wisata paling banyak ulasan?",
            "Rekomendasi pantai terbaik di Lampung Selatan",
        ]
        q_cols = st.columns(len(sample_questions))
        clicked_prompt = None
        for idx, sq in enumerate(sample_questions):
            if q_cols[idx].button(sq, key=f"sample_q_{idx}", width="stretch"):
                clicked_prompt = sq
        st.markdown("</div>", unsafe_allow_html=True)

        if "chat_messages" not in st.session_state:
            st.session_state.chat_messages = [
                {
                    "role": "assistant",
                    "content": (
                        "Hai! Selamat berakhir pekan 🌴✨ Ada yang bisa saya bantu seputar **1.199 destinasi wisata di Lampung**? "
                        "Coba tanya seperti: *\"wisata dengan rating tertinggi di Pesawaran?\"* atau *\"berapa jumlah wisata per kabupaten?\"*"
                    ),
                }
            ]

        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        user_prompt = st.chat_input("Tulis pertanyaanmu tentang wisata Lampung di sini...")
        active_prompt = clicked_prompt or user_prompt

        if active_prompt:
            st.session_state.chat_messages.append({"role": "user", "content": active_prompt})
            with st.chat_message("user"):
                st.markdown(active_prompt)

            with st.chat_message("assistant"):
                with st.spinner("Mencari informasi wisata terbaik..."):
                    reply = None
                    if claude_key:
                        reply = answer_with_claude(active_prompt, df, claude_key)
                    if not reply:
                        reply = answer_with_pandas(active_prompt, df)
                    st.markdown(reply)

            st.session_state.chat_messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
