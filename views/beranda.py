import streamlit as st

from ui import symbol

st.html(f"""
<section class="hero">
    <div class="location">{symbol("pin", 17)} Pulau Sumatera</div>
    <h1>ESTIMASI HASIL PANEN<br>DAN REKOMENDASI WAKTU TANAM PADI</h1>
</section>
""")

features = [
    ("chart", "Prediksi produksi padi",
     "Hitung estimasi produksi dalam ton berdasarkan luas panen dan iklim tahunan di setiap provinsi.",
     "views/prediksi_produksi.py", "Prediksi produksi"),
    ("calendar", "Rekomendasi waktu tanam",
     "Pilih periode tanam padi sawah tadah hujan berdasarkan curah hujan, suhu, dan kelembapan bulanan.",
     "views/rekomendasi_tanam.py", "Tentukan waktu tanam"),
]
with st.container(key="features"):
    columns = st.columns(2, gap="medium", border=True)
    for column, (icon, title, description, path, action) in zip(columns, features):
        with column, st.container(height="stretch", vertical_alignment="distribute", gap="medium"):
            st.html(f'<div class="feature"><div class="badge {icon}">{symbol(icon, 26)}</div>'
                    f'<h2>{title}</h2><p>{description}</p></div>')
            st.page_link(path, label=action, icon=":material/arrow_forward:", icon_position="right")

st.html(f"""
<footer class="scope">
    <div><strong>Data dan ruang lingkup</strong>
    <p>Produksi padi di 8 provinsi (1993–2020) &nbsp;·&nbsp; Iklim bulanan dari CSV pengguna</p></div>
    <a href="https://www.kaggle.com/datasets/ardikasatria/datasettanamanpadisumatera/data"
       target="_blank" rel="noopener noreferrer">Dataset Kaggle {symbol("external", 15)}</a>
</footer>""")
