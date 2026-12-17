"""Estimasi tahunan dengan riwayat produksi provinsi sebagai konteks."""
import logging

import pandas as pd
import streamlit as st

from charts import history_chart
from produksi import load_model, predict_production, provinces
from ui import ROOT, csv_bytes, heading, number_id, panel_title, result_panel


@st.cache_resource(show_spinner=False)
def get_model():
    return load_model()


@st.cache_data(show_spinner=False)
def read_history():
    return pd.read_csv(ROOT / "data" / "produksi_sumatera.csv")


heading("Prediksi produksi padi",
        "Masukkan luas panen dan kondisi iklim tahunan untuk memperkirakan total produksi di satu provinsi.",
        "Data tahunan")
try:
    artifact = get_model()
    data = read_history()
except (OSError, ValueError, ImportError, AttributeError):
    logging.exception("Gagal memuat artefak produksi")
    st.error("Data produksi belum tersedia. Hubungi pengelola aplikasi.")
    st.stop()

state = st.session_state
fields = {"area": "Luas Panen", "rain": "Curah hujan",
          "humidity": "Kelembapan", "temperature": "Suhu rata-rata"}


def reset_inputs():
    history = data.loc[data.Provinsi == state.province]
    state.year = int(history.Tahun.max())
    for key, column in fields.items():
        state[key] = round(float(history[column].median()), 2)
    state.pop("production_result", None)


# Pisahkan data yang dipertahankan lintas halaman dari siklus widget Streamlit.
if "province" not in state:
    saved = state.get("annual_inputs")
    if saved:
        state.update(saved)
    else:
        state.province = provinces(artifact)[0]
        reset_inputs()

with st.container(key="workspace"):
    left, right = st.columns([1.25, 1], gap="medium")
with left, st.container(key="entry"):
    panel_title("layers", "Data provinsi")
    col1, col2 = st.columns([1.3, 1])
    province = col1.selectbox("Provinsi", provinces(artifact), key="province", on_change=reset_inputs)
    year = col2.number_input("Tahun", min_value=1, max_value=9999, step=1, value=None, key="year")
    history = data.loc[data.Provinsi == province].sort_values("Tahun")
    start, end = int(history.Tahun.min()), int(history.Tahun.max())
    col1, col2 = st.columns(2)
    area = col1.number_input("Luas panen (ha)", min_value=0.0, step=1000.0, value=None,
                             format="%.2f", key="area")
    rain = col2.number_input("Curah hujan (mm/tahun)", min_value=0.0, step=100.0, value=None,
                             format="%.2f", key="rain", help="Total curah hujan selama satu tahun.")
    col1, col2 = st.columns(2)
    humidity = col1.number_input("Kelembapan rata-rata (%)", min_value=0.0, max_value=100.0,
                                 step=1.0, value=None, format="%.2f", key="humidity")
    temperature = col2.number_input("Suhu rata-rata (°C)", step=0.1, value=None,
                                    format="%.2f", key="temperature")
    st.caption(f"Nilai awal luas panen dan iklim mengikuti median {province} selama {start}–{end}.")
    current = {key: state[key] for key in ("province", "year", *fields)}
    if state.get("annual_inputs") != current:
        state.pop("production_result", None)
    state.annual_inputs = current
    complete = all(x is not None for x in current.values())
    if not complete:
        st.warning("Lengkapi semua kolom untuk menghitung estimasi.")
    elif area <= 0:
        st.warning("Masukkan luas panen lebih dari 0 ha.")
    actions, clear = st.columns([2.3, 1])
    submit = actions.button("Prediksi produksi", type="primary", width="stretch",
                            disabled=not complete or area <= 0, icon=":material/monitoring:")
    clear.button("Atur ulang", on_click=reset_inputs, width="stretch")
    if submit:
        try:
            state.production_result = predict_production(
                artifact, province, year, area, rain, humidity, temperature)
        except (ValueError, TypeError, OverflowError) as exc:
            state.pop("production_result", None)
            st.error(str(exc))

with right:
    if "production_result" in state:
        row, prediction, clipped = state.production_result
        result_panel("Estimasi produksi", number_id(prediction, 2),
                     f"{province} · {year} · {number_id(area, 2)} ha", "ton")
        if year < start or year > end:
            st.warning(f"Data historis mencakup {start}–{end}. Gunakan estimasi tahun {year} sebagai simulasi.")
        outside = [col.lower() for key, col in fields.items()
                   if not data[col].min() <= current[key] <= data[col].max()]
        if outside:
            st.warning("Periksa " + ", ".join(outside) +
                       ". Nilai di luar rentang data delapan provinsi membuat estimasi lebih tidak pasti.")
        if clipped:
            st.warning("Hasil perhitungan di bawah nol ditampilkan sebagai 0 ton.")
        output = row.assign(**{"Estimasi produksi (ton)": round(prediction, 2)})
        st.download_button("Unduh hasil prediksi", csv_bytes(output), f"prediksi_{province}_{year}.csv",
                           "text/csv", icon=":material/download:", on_click="ignore", width="stretch")
    with st.container(key="history"):
        panel_title("chart", "Riwayat produksi", f"{province} · {start}–{end} · Juta ton")
        st.altair_chart(history_chart(history), theme=None, width="stretch")
        actual = history[history.Tahun == year]
        if not actual.empty:
            st.metric(f"Produksi tercatat tahun {year}", f"{number_id(actual.Produksi.iloc[0], 2)} ton")
        else:
            st.metric(f"Produksi tercatat tahun {end}", f"{number_id(history.Produksi.iloc[-1], 2)} ton")
        st.caption("Data historis bersumber dari Kaggle.")
