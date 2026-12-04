# 🌴 Happy Weekend: Jelajah Wisata Lampung

Dashboard interaktif berbasis **Streamlit** dan **Plotly** untuk mengeksplorasi destinasi wisata di Provinsi Lampung dengan tema pastel *Happy Weekend*, kartu glassmorphism, peta tematik, analisis dataset, dan chatbot berbasis Pandas (serta dukungan opsional Claude API).

## 📁 Struktur Folder

```text
happy-weekend/
├── app.py                  # Aplikasi utama Streamlit
├── requirements.txt        # Daftar dependensi Python
├── data rating.xlsx        # Dataset wisata Lampung (mendukung juga data_rating.xlsx)
├── README.md               # Dokumentasi & panduan deployment
└── .streamlit/
    └── config.toml         # Konfigurasi tema Streamlit
```

## 🚀 Menjalankan Secara Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

## ☁️ Deploy ke Streamlit Community Cloud

1. Buat repository baru di GitHub (misalnya `happy-weekend-lampung`) dan upload semua file (`app.py`, `requirements.txt`, `data rating.xlsx`, `.streamlit/config.toml`).
2. Buka [share.streamlit.io](https://share.streamlit.io) lalu masuk menggunakan akun GitHub.
3. Klik **Create app** → pilih repository, branch `main`, dan Main file path `app.py`.
4. (Opsional) Atur URL kustom di **Advanced settings** agar menjadi `https://namaapp.streamlit.app`, lalu klik **Deploy!**.
