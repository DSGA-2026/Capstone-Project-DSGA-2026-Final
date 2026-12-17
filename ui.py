from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent

# Ikon garis lokal agar tampilan tetap konsisten saat aplikasi dijalankan luring.
SYMBOLS = {
    "padi": '<path d="M5 22 18 5M9 17C5 17 3 14 4 9c4 1 6 4 5 8ZM13 12c-4-1-4-5-3-9 4 2 4 6 3 9ZM16 8c-1-4 1-6 6-7 0 4-2 7-6 7ZM13 13c3-3 6-3 10-1-2 4-7 4-10 1ZM9 18c3-1 7 0 9 3-4 2-8 1-9-3Z"/>',
    "pin": '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.8"/>',
    "chart": '<path d="M3 3v18h18M6 13l5-5 4 3 6-7M16 4h5v5M7 17v-1m5 1v-4m5 4v-3"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M7.5 3v4m9-4v4M3 10h18m-13 5 3 3 5-5"/>',
    "file": '<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-7-7Zm0 0v7h7M8 14h8M8 18h5"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    "external": '<path d="M6 18 18 6M6 6h12v12"/>',
    "layers": '<path d="m12 3 10 5-10 5L2 8l10-5Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
}


def symbol(name, size=20):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{SYMBOLS[name]}</svg>')
    code = b64encode(svg.encode()).decode("ascii")
    return (f'<span class="symbol" aria-hidden="true" style="width:{size}px;height:{size}px;'
            f'mask-image:url(data:image/svg+xml;base64,{code})"></span>')


def layout(pages, current):
    st.html(ROOT / "assets" / "style.css")
    with st.sidebar:
        st.html(f'<div class="brand">{symbol("padi", 33)}<span>Padi Sumatera</span></div>')
        st.html('<div class="nav-caption">Menu utama</div>')
        with st.container(key="menu", gap="xsmall"):
            for page in pages:
                key = "selected" if page.url_path == current.url_path else f"nav_{page.url_path or 'home'}"
                with st.container(key=key):
                    st.page_link(page, label=page.title, icon=page.icon, width="stretch")
        st.html(f'<div class="signature">{symbol("padi", 21)}'
                '<div><b>Kelompok 2</b><br>Capstone Project</div></div>')

    # Navigasi ringkas untuk layar sentuh.
    with st.container(key="mobile", gap="xsmall"):
        st.html(f'<div class="mobile-brand">{symbol("padi", 24)} Padi Sumatera</div>')
        cols = st.columns([1, 1, 1.25], gap="xsmall")
        for col, page, title in zip(cols, pages, ("Beranda", "Produksi", "Waktu tanam")):
            key = "mobile_active" if page.url_path == current.url_path else f"mobile_{title.replace(' ', '_')}"
            with col, st.container(key=key):
                st.page_link(page, label=title, width="stretch")


def heading(title, description, category):
    st.html(f'<header class="page-heading"><div class="eyebrow">{escape(category)}</div>'
            f'<h1>{escape(title)}</h1><p>{escape(description)}</p></header>')


def panel_title(icon, title, subtitle=""):
    text = f'<p>{escape(subtitle)}</p>' if subtitle else ""
    st.html(f'<div class="panel-head"><div class="badge {icon}">{symbol(icon, 22)}</div>'
            f'<div><h2>{escape(title)}</h2>{text}</div></div>')


def result_panel(label, value, detail, unit=""):
    st.html(f'<section class="answer" aria-live="polite">'
            f'<div class="answer-label">{symbol("check", 18)}{escape(label)}</div>'
            f'<div class="answer-value">{escape(value)} <span>{escape(unit)}</span></div>'
            f'<div class="answer-detail">{escape(detail)}</div></section>')


def number_id(value, decimals=0):
    return f"{value:,.{decimals}f}".translate(str.maketrans(".,", ",."))


def csv_bytes(frame):
    out = frame.copy()
    if "provinsi" in out:
        out["provinsi"] = out["provinsi"].map(
            lambda s: "'" + str(s) if str(s).lstrip().startswith(("=", "+", "-", "@")) else s
        )
    return out.to_csv(index=False).encode("utf-8-sig")
