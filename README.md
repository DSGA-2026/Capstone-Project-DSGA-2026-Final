# ESTIMASI HASIL PANEN DAN REKOMENDASI WAKTU TANAM PADI

**Rice Production Estimation & Planting Time Recommendation System**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.55.0-FF4B4B?logo=streamlit&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.8.0-F7931E?logo=scikitlearn&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success)

**Capstone Project — Kelompok 2 | DSGA 2026**

---

## 📖 Project Overview

PadiSumatra merupakan aplikasi berbasis *machine learning* dan *rule-based decision support system* yang dikembangkan untuk mendukung estimasi produksi padi serta rekomendasi waktu tanam berdasarkan kondisi iklim di Pulau Sumatera.

Proyek ini mengintegrasikan analisis data historis produksi padi, pemodelan regresi, dan evaluasi kesesuaian iklim untuk menyediakan informasi pendukung perencanaan kegiatan pertanian berbasis data.

## ✨ Key Features

### 1. Rice Production Estimation

- Estimasi produksi padi tahunan dalam satuan ton.
- Mendukung delapan provinsi di Pulau Sumatera.
- Menggunakan model *Extra Trees Regressor*.
- Visualisasi riwayat produksi padi.
- Simulasi produksi berdasarkan luas panen dan kondisi iklim.

### 2. Planting Time Recommendation

- Analisis data iklim bulanan melalui unggahan CSV.
- Klasifikasi bulan berdasarkan curah hujan.
- Evaluasi kesesuaian suhu dan kelembapan.
- Rekomendasi periode tanam dengan durasi 3–5 bulan.
- Pemeringkatan periode tanam berdasarkan kriteria kesesuaian iklim.
- Visualisasi kondisi iklim dan hasil evaluasi bulanan.

## 📊 Dataset

Data produksi padi diperoleh dari [Dataset Tanaman Padi Sumatera — Kaggle](https://www.kaggle.com/datasets/ardikasatria/datasettanamanpadisumatera/data).

| Attribute | Description |
|---|---|
| Total observations | 224 |
| Time coverage | 1993–2020 |
| Geographical coverage | 8 provinsi |
| Data frequency | Tahunan |
| Target variable | Produksi padi (ton) |

Wilayah penelitian mencakup Aceh, Sumatera Utara, Sumatera Barat, Riau, Jambi, Sumatera Selatan, Bengkulu, dan Lampung.

### Input Variables

| Variable | Unit |
|---|---|
| Provinsi | Kategorikal |
| Tahun | Tahun |
| Luas panen | ha |
| Curah hujan | mm/tahun |
| Kelembapan | % |
| Suhu rata-rata | °C |

## 🧠 Methodology

### Machine Learning

Pengembangan model dilakukan melalui beberapa tahapan:

1. Data Understanding
2. Data Preprocessing
3. Exploratory Data Analysis
4. Feature Engineering
5. Model Training
6. Cross-Validation
7. Hyperparameter Tuning
8. Model Evaluation
9. Deployment

Enam algoritma regresi yang digunakan dalam eksperimen meliputi:

- Ridge Regression
- Elastic Net
- Random Forest Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor
- Support Vector Regression (SVR)

Eksperimen dilakukan dengan mempertimbangkan variasi fitur, metode pembagian data, skema validasi, serta penerapan SMOTER (*Synthetic Minority Oversampling Technique for Regression*).

### Model Performance

Model yang diimplementasikan pada aplikasi adalah *Extra Trees Regressor* dengan konfigurasi berikut.

| Configuration | Selected Model |
|---|---|
| Algorithm | Extra Trees Regressor |
| Feature scenario | S4 |
| Data splitting | Random Split |
| Validation scheme | Expanding Window |
| Resampling | SMOTER |

| Evaluation Metric | Result |
|---|---:|
| R² | 0.9613 |
| MAE | 117,499 ton |
| RMSE | 253,682 ton |

Model disimpan dalam bentuk pipeline pada `models/random_expanding_smoter.joblib` untuk menjaga konsistensi transformasi data selama proses inferensi.

### Planting Time Recommendation

Rekomendasi waktu tanam menggunakan pendekatan berbasis aturan dengan mengadaptasi klasifikasi curah hujan Oldeman dan kriteria kesesuaian iklim Ritung dkk. (2011).

| Rainfall Classification | Monthly Rainfall |
|---|---|
| Bulan Basah (BB) | > 200 mm |
| Bulan Lembap (BL) | 100–200 mm |
| Bulan Kering (BK) | < 100 mm |

Kesesuaian suhu dan kelembapan diklasifikasikan menjadi:

- **S1** — Sangat sesuai
- **S2** — Cukup sesuai
- **S3** — Sesuai marginal
- **N** — Tidak sesuai

Periode tanam dievaluasi berdasarkan kontinuitas kondisi iklim, jumlah bulan basah, kelas kesesuaian terendah, dan jumlah bulan dengan kelas S1.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Streamlit | Web application |
| Scikit-learn | Machine learning |
| Pandas | Data processing |
| NumPy | Numerical computation |
| SciPy | Scientific computation |
| Altair | Data visualization |
| Joblib | Model serialization |
| HTML & CSS | User interface customization |

## 📁 Project Structure

```text
.
├── .streamlit/
│   └── config.toml
├── artifacts/
├── assets/
│   └── style.css
├── data/
├── models/
│   └── random_expanding_smoter.joblib
├── static/
├── tests/
├── views/
├── app.py
├── charts.py
├── produksi.py
├── waktu_tanam.py
├── ui.py
├── prediksi_produksi_padi.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12
- Git
- pip

### 1. Clone Repository

```bash
git clone https://github.com/DSGA-2026/Capstone-Project-DSGA-2026-Final.git
cd Capstone-Project-DSGA-2026-Final
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run Application

```bash
python -m streamlit run app.py
```

Aplikasi dapat diakses melalui:

`http://localhost:8501`

## 📋 Monthly Climate Data Format

Fitur rekomendasi waktu tanam menerima file CSV berukuran maksimal 5 MB dengan struktur berikut.

| Column | Data Type | Description |
|---|---|---|
| `provinsi` | String | Opsional untuk satu lokasi |
| `tahun` | Integer | Tahun pengamatan |
| `bulan` | Integer | Bulan 1–12 |
| `curah_hujan` | Float | Curah hujan bulanan (mm) |
| `suhu` | Float | Suhu rata-rata bulanan (°C) |
| `kelembapan` | Float | Kelembapan rata-rata bulanan (%) |

Kolom `tahun` dapat dihilangkan apabila data mencakup Januari–Desember dalam satu tahun.

Contoh dataset tersedia pada `data/contoh_iklim_bulanan.csv`.

## 🧪 Testing

Jalankan pengujian fungsional menggunakan perintah:

```bash
python -m unittest discover -s tests -v
```

## 🌐 Deployment

Aplikasi mendukung deployment melalui Streamlit Community Cloud dengan konfigurasi:

| Configuration | Value |
|---|---|
| Main file | `app.py` |
| Python version | 3.12 |
| Dependencies | `requirements.txt` |

## ⚠️ Limitations

- Model produksi menggunakan data historis periode 1993–2020.
- Performa model dengan pembagian acak merepresentasikan kemampuan estimasi pada data historis, bukan validasi prediksi tahun mendatang.
- Estimasi di luar rentang tahun dataset merupakan simulasi berdasarkan variabel masukan.
- Rekomendasi waktu tanam terbatas pada evaluasi kesesuaian iklim berdasarkan aturan yang digunakan.
- Faktor varietas, karakteristik tanah, irigasi, hama, dan kondisi lapangan belum dipertimbangkan secara langsung.

## 📚 References

- Dataset Tanaman Padi Sumatera — Kaggle.
- Klasifikasi agroklimat Oldeman.
- Ritung, S., dkk. (2011). *Petunjuk Teknis Evaluasi Lahan untuk Komoditas Pertanian*. Edisi Revisi.
- Geurts, P., Ernst, D., & Wehenkel, L. (2006). *Extremely Randomized Trees*.
- Torgo, L., dkk. (2013). *SMOTE for Regression*.

## 👥 Development Team

**Kelompok 2 — DSGA 2026**

Capstone Project — Data Science

---

*PadiSense — Smarter Insights, Better Harvests.*
