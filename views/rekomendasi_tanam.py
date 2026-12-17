"""Unggahan, pemilihan waktu, dan hasil rekomendasi dalam satu sesi."""
from html import escape
from io import BytesIO

import pandas as pd
import streamlit as st

from charts import climate_chart, rainfall_chart
from ui import ROOT, csv_bytes, heading, number_id, panel_title, result_panel, symbol
from waktu_tanam import analisis_data, baca_csv, daftar_provinsi, label_bulan, validasi_input

state = st.session_state
example = ROOT / "data" / "contoh_iklim_bulanan.csv"


def save_upload():
    source = state.get("source")
    if source is not None:
        state.uploaded_climate = (source.name, source.getvalue())
        state.pop("climate_selection", None)
        state.pop("planting_result", None)


def remove_upload():
    for key in ("uploaded_climate", "planting_result", "climate_selection", "source"):
        state.pop(key, None)


def guide():
    with st.container(key="guide"):
        panel_title("file", "Format CSV", "Satu baris per bulan untuk tiap lokasi.")
        rows = [
            ("provinsi", "Nama lokasi (opsional)"),
            ("tahun", "Tahun pengamatan"),
            ("bulan", "Angka 1–12"),
            ("curah_hujan", "Total (mm/bulan)"),
            ("suhu", "Rata-rata (°C)"),
            ("kelembapan", "Rata-rata (%)"),
        ]
        st.html("<dl>" + "".join(
            f'<div class="guide-row"><dt>{field}</dt><dd>{desc}</dd></div>'
            for field, desc in rows) + "</dl>")
        st.download_button("Unduh contoh CSV", example.read_bytes(), file_name=example.name,
                           mime="text/csv", on_click="ignore", width="stretch", icon=":material/download:")


def settings():
    panel_title("calendar", "Data iklim bulanan")
    source = state.get("uploaded_climate")
    saved = state.get("climate_selection", {})
    subset, location, first, last = None, None, None, None
    if source is None:
        st.file_uploader("Unggah data iklim bulanan", type=["csv"], key="source", on_change=save_upload,
                         label_visibility="collapsed", max_upload_size=5)
        st.caption("Gunakan bulan berurutan, misalnya Juli 2021 hingga Juni 2022. Kolom tahun opsional untuk satu tahun penuh dari Januari hingga Desember.")
    else:
        filename, content = source
        name, change = st.columns([3, 1.2], vertical_alignment="center")
        name.html(f'<div class="file-info">{symbol("file")}{escape(filename)}</div>')
        change.button("Ganti file", on_click=remove_upload, width="stretch")
        try:
            raw = baca_csv(BytesIO(content))
            locations = daftar_provinsi(raw)
            if locations:
                default = saved.get("location")
                location = st.selectbox("Provinsi", locations,
                                        index=locations.index(default) if default in locations else 0)
            data = validasi_input(raw, provinsi=location)
            labels = label_bulan(data).tolist()
            first, last = labels[0], labels[-1]
            if "tahun" in data and len(labels) > 1:
                if saved.get("location") == location and saved.get("first") in labels and saved.get("last") in labels:
                    first, last = saved["first"], saved["last"]
                a, b = st.columns(2)
                first = a.selectbox("Bulan awal", labels, index=labels.index(first))
                options = labels[labels.index(first):]
                last = b.selectbox("Bulan akhir", options, index=options.index(last) if last in options else len(options)-1)
            subset = data.iloc[labels.index(first):labels.index(last) + 1].reset_index(drop=True)
            st.caption(f"{len(subset)} bulan terpilih · {first} – {last}")
        except UnicodeDecodeError:
            st.error("Simpan file dalam format CSV UTF-8, lalu unggah kembali.")
        except (ValueError, TypeError, OverflowError) as exc:
            st.error(str(exc))

    durations = [3, 4, 5]
    duration = st.selectbox("Durasi tanam", durations, index=durations.index(saved.get("duration", 4)),
                            format_func=lambda n: f"{n} bulan", key="duration",
                            help="Pilih durasi sesuai umur panen varietas padi.")
    ready = subset is not None and len(subset) >= duration
    if subset is not None:
        state.climate_selection = dict(location=location, first=first, last=last, duration=duration)
        if not ready:
            st.warning(f"Pilih minimal {duration} bulan berurutan untuk durasi ini.")
    if st.button("Analisis waktu tanam", type="primary", width="stretch", disabled=not ready,
                 icon=":material/arrow_forward:", icon_position="right"):
        state.planting_result = analisis_data(subset, durasi=duration)
        st.rerun()


def criteria():
    with st.expander("Bagaimana waktu tanam ditentukan?", icon=":material/info:"):
        st.markdown("""
**Curah hujan** mengikuti kriteria Oldeman. Bulan basah menerima lebih dari 200 mm hujan,
bulan lembap 100–200 mm, dan bulan kering kurang dari 100 mm.

**Suhu dan kelembapan** dinilai per bulan. Kelas yang lebih rendah dari kedua nilai menjadi kelas iklim bulan tersebut.
""")
        st.dataframe(pd.DataFrame([
            ["S1 · Sangat sesuai", "24–29 °C", "33–90%"],
            ["S2 · Cukup sesuai", "22 hingga <24 atau >29 hingga 32 °C", "30 hingga <33%"],
            ["S3 · Sesuai marginal", "18 hingga <22 atau >32 hingga 35 °C", "<30 atau >90%"],
            ["N · Tidak sesuai", "<18 atau >35 °C", "—"],
        ], columns=["Kelas", "Suhu", "Kelembapan"]), hide_index=True, width="stretch", height="content")
        st.markdown("""
**Pemilihan periode** dimulai dari bulan basah. Sepanjang periode, setiap bulan harus basah atau lembap
dan memiliki kelas S1, S2, atau S3.

**Urutan penilaian** mengutamakan jumlah bulan basah, lalu kelas iklim terendah yang lebih baik,
kemudian jumlah bulan S1. Periode dengan ketiga nilai yang sama berbagi peringkat.
""")
        st.caption("Kriteria suhu dan kelembapan mengadaptasi Ritung dkk. (2011, hlm. 31) untuk data bulanan. "
                   "Hasil menunjukkan kesesuaian iklim untuk padi sawah tadah hujan.")


def show_period(monthly, best, duration):
    if best.empty:
        st.warning("Belum ada periode yang sesuai. Buka tabel penilaian untuk melihat kondisi yang membatasi setiap periode.")
        return
    if len(best) > 1:
        selected = st.selectbox(f"{len(best)} periode sama-sama menempati peringkat pertama. Pilih periode untuk melihat rinciannya.",
                                best.periode.tolist())
        top = best.loc[best.periode == selected].iloc[0]
    else:
        top = best.iloc[0]
    labels = label_bulan(monthly)
    start = monthly.bulan.eq(top.bulan_awal)
    if "tahun" in monthly:
        start &= monthly.tahun.eq(top.tahun_awal)
    index = monthly.index[start][0]
    months = monthly.iloc[index:index + duration]
    rain = f"{int(top.BB)} bulan basah"
    if top.BL:
        rain += f" dan {int(top.BL)} bulan lembap"
    classes = {"S1": "sangat sesuai", "S2": "cukup sesuai", "S3": "sesuai marginal"}
    level = top.kelas_terburuk
    climate = (f"Suhu dan kelembapan {classes[level]} ({level}) sepanjang periode"
               if months.kelas_iklim.nunique() == 1 else f"Kelas iklim terendah {level} ({classes[level]})")
    result_panel("Rekomendasi waktu tanam", top.periode.replace("–", " – "), f"{rain} · {climate}")
    blocks = []
    for i, row in months.iterrows():
        wet = row.kategori_hujan == "BB"
        blocks.append(
            f'<div class="cycle-item {"" if wet else "mixed"}"><b>{escape(labels[i])}</b>'
            f'<span>{number_id(row.curah_hujan, 2)} mm</span>'
            f'<small>{"Basah" if wet else "Lembap"} · {row.kelas_iklim}</small></div>')
    st.html(f'<div class="cycle" style="--count:{duration}">' + "".join(blocks) + "</div>")


def results(monthly, candidates, best):
    choice = state.climate_selection
    labels = label_bulan(monthly)
    context = [choice["location"], f"{labels.iloc[0]} – {labels.iloc[-1]}", f'Durasi {choice["duration"]} bulan']
    head, edit = st.columns([3, 1], vertical_alignment="center")
    with head:
        heading("Hasil analisis waktu tanam", " · ".join(x for x in context if x), "Data bulanan")
    edit.button("Ubah data", icon=":material/edit:", width="stretch",
                on_click=lambda: state.pop("planting_result", None))
    show_period(monthly, best, choice["duration"])
    with st.container(key="results"):
        ranking, plots, details = st.tabs(["Penilaian periode", "Grafik iklim", "Data bulanan"])
        with ranking:
            st.subheader(f"{int(candidates.lolos.sum())} dari {len(candidates)} periode memenuhi kriteria")
            table = candidates[["peringkat", "periode", "BB", "BL", "BK", "kelas_terburuk",
                                "jumlah_S1", "alasan"]].copy()
            table["peringkat"] = table.peringkat.astype("string").fillna("—")
            table.columns = ["Peringkat", "Periode", "Basah", "Lembap", "Kering", "Kelas terendah",
                             "Bulan S1", "Keterangan"]
            st.dataframe(table, hide_index=True, width="stretch", height="content" if len(table) <= 8 else 320)
            st.caption("Basah, lembap, dan kering menunjukkan jumlah bulan dalam setiap periode.")
            st.download_button("Unduh penilaian periode", csv_bytes(candidates), "penilaian_periode.csv",
                               "text/csv", on_click="ignore", icon=":material/download:")
        with plots:
            st.subheader("Curah hujan bulanan")
            st.altair_chart(rainfall_chart(monthly), width="stretch")
            st.caption("BB · Basah di atas 200 mm     |     BL · Lembap 100–200 mm     |     BK · Kering di bawah 100 mm")
            a, b = st.columns(2, gap="medium")
            with a:
                st.subheader("Suhu rata-rata")
                st.altair_chart(climate_chart(monthly, "suhu", "Suhu (°C)", "#A16C35", "kelas_suhu"), width="stretch")
            with b:
                st.subheader("Kelembapan rata-rata")
                st.altair_chart(climate_chart(monthly, "kelembapan", "Kelembapan (%)",
                                              "#226E72", "kelas_kelembapan"), width="stretch")
        with details:
            detail = monthly.assign(Periode=labels)[["Periode", "curah_hujan", "suhu", "kelembapan",
                                                       "kategori_hujan", "kelas_suhu", "kelas_kelembapan", "kelas_iklim"]]
            detail.columns = ["Bulan", "Hujan (mm)", "Suhu (°C)", "Kelembapan (%)", "Kategori hujan",
                              "Kelas suhu", "Kelas kelembapan", "Kelas iklim"]
            st.dataframe(detail, hide_index=True, width="stretch")
            st.download_button("Unduh data bulanan", csv_bytes(monthly), "klasifikasi_bulanan.csv",
                               "text/csv", on_click="ignore", icon=":material/download:")


if "planting_result" in state:
    results(*state.planting_result)
else:
    heading("Rekomendasi waktu tanam",
            "Unggah data iklim untuk memilih periode tanam padi sawah tadah hujan yang paling sesuai.",
            "Data bulanan")
    with st.container(key="workspace"):
        left, right = st.columns([1.26, 1], gap="medium")
    with left, st.container(key="upload"):
        settings()
    with right:
        guide()
criteria()
