from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "random_expanding_smoter.joblib"

FEATURES = [
    "Curah hujan", "Kelembapan", "Suhu rata-rata",
    "Luas Panen", "Provinsi", "Tahun",
]


def load_model():
    # Hanya memuat artefak tepercaya milik proyek, bukan unggahan pengguna.
    artifact = joblib.load(MODEL_PATH)
    if not isinstance(artifact, dict) or "pipeline" not in artifact:
        raise ValueError("Format artefak model tidak sesuai.")
    if list(artifact.get("features", [])) != FEATURES or artifact.get("target") != "Produksi":
        raise ValueError("Fitur atau target model tidak sesuai dengan aplikasi.")
    return artifact


def provinces(artifact):
    encoder = artifact["pipeline"].named_steps["prep"].named_transformers_["province"]
    return encoder.categories_[0].tolist()


def predict_production(artifact, province, year, area, rain, humidity, temperature):
    if province not in provinces(artifact):
        raise ValueError("Provinsi tidak tersedia pada model.")
    numbers = np.array([year, area, rain, humidity, temperature], dtype=float)
    if not np.isfinite(numbers).all():
        raise ValueError("Input numerik harus berhingga.")
    if not 1 <= year <= 9999 or int(year) != year:
        raise ValueError("Masukkan tahun dalam bilangan bulat dari 1 sampai 9999.")
    if temperature == -999 or temperature < -273.15:
        raise ValueError("Periksa kembali suhu rata-rata tahunan.")
    if area <= 0 or rain < 0 or not 0 <= humidity <= 100:
        raise ValueError("Luas panen harus positif, curah hujan tidak negatif, dan kelembapan 0–100%.")
    row = pd.DataFrame([{
        "Provinsi": province,
        "Tahun": int(year),
        "Luas Panen": float(area),
        "Curah hujan": float(rain),
        "Kelembapan": float(humidity),
        "Suhu rata-rata": float(temperature),
    }], columns=artifact["features"])
    raw = float(artifact["pipeline"].predict(row)[0])
    if not np.isfinite(raw):
        raise ValueError("Model menghasilkan nilai yang tidak berhingga.")
    prediction = max(float(artifact.get("clip_min", 0)), raw)
    return row, prediction, raw != prediction
