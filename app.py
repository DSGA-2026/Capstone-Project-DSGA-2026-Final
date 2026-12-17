import streamlit as st

from ui import layout

st.set_page_config(
    page_title="PadiSumatera",
    page_icon=":material/grass:",
    layout="wide",
    initial_sidebar_state="auto",
)
pages = [
    st.Page("views/beranda.py", title="Beranda", icon=":material/home:", default=True),
    st.Page("views/prediksi_produksi.py", title="Produksi Padi",
            icon=":material/monitoring:"),
    st.Page("views/rekomendasi_tanam.py", title="Waktu Tanam",
            icon=":material/calendar_month:"),
]
current = st.navigation(pages, position="hidden")
layout(pages, current)
current.run()
