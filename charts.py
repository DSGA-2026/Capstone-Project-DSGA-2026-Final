import altair as alt

from waktu_tanam import label_bulan


def rainfall_chart(data):
    d = data.assign(Bulan=label_bulan(data))
    month_order = d.Bulan.tolist()
    bars = alt.Chart(d).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Bulan:N", sort=month_order, title=None, axis=alt.Axis(labelAngle=-45 if "tahun" in data else 0, labelOverlap="greedy")),
        y=alt.Y("curah_hujan:Q", title="Curah hujan (mm/bulan)"),
        color=alt.Color(
            "kategori_hujan:N", title="Kategori",
            scale=alt.Scale(domain=["BB", "BL", "BK"], range=["#23604C", "#BA913B", "#9B5E51"]),
            legend=alt.Legend(orient="top"),
        ),
        tooltip=[
            alt.Tooltip("Bulan:N", title="Bulan"),
            alt.Tooltip("curah_hujan:Q", title="Curah hujan (mm)", format=".2f"),
            alt.Tooltip("kategori_hujan:N", title="Kategori"),
        ],
    )
    rules = alt.Chart({"values": [{"batas": 100}, {"batas": 200}]}).mark_rule(
        strokeDash=[5, 4], color="#6D8278", strokeWidth=1.2
    ).encode(y="batas:Q")
    return (bars + rules).properties(height=275)


def climate_chart(data, field, label, color, suitability_field):
    d = data.assign(Bulan=label_bulan(data))
    return alt.Chart(d).mark_line(point=True, color=color, strokeWidth=2.5).encode(
        x=alt.X("Bulan:N", sort=d.Bulan.tolist(), title=None, axis=alt.Axis(labelAngle=-45 if "tahun" in data else 0, labelOverlap="greedy")),
        y=alt.Y(f"{field}:Q", title=label, scale=alt.Scale(zero=False)),
        tooltip=[
            alt.Tooltip("Bulan:N", title="Bulan"),
            alt.Tooltip(f"{field}:Q", title=label, format=".2f"),
            alt.Tooltip(f"{suitability_field}:N", title="Kelas"),
        ],
    ).properties(height=210)


def history_chart(history):
    """Produksi aktual dalam juta ton. Tooltip menyajikan satuan ton."""
    d = history[["Tahun", "Produksi"]].assign(
        volume=history["Produksi"] / 1_000_000,
        ton=history["Produksi"].map(lambda x: f"{x:,.0f}".replace(",", ".") + " ton"),
    )
    base = alt.Chart(d).encode(
        x=alt.X("Tahun:Q", scale=alt.Scale(zero=False, nice=False),
                axis=alt.Axis(title=None, format="d", grid=False, labelAngle=0,
                              values=[1993, 2000, 2007, 2014, 2020])),
        y=alt.Y("volume:Q", title=None, scale=alt.Scale(zero=True),
                axis=alt.Axis(tickCount=5, labelExpr="replace(format(datum.value, '~g'), '.', ',')")),
    )
    area = base.mark_area(color=alt.Gradient(
        gradient="linear", x1=0, x2=0, y1=0, y2=1,
        stops=[alt.GradientStop(color="#bfe5cf", offset=0),
               alt.GradientStop(color="#fafffc", offset=1)]))
    line = base.mark_line(color="#146e56", strokeWidth=2.5)
    dots = base.mark_circle(size=32, opacity=1, color="#146e56", stroke="white").encode(
        tooltip=[alt.Tooltip("Tahun:Q", format="d"), alt.Tooltip("ton:N", title="Produksi")])
    return (area + line + dots).properties(height=180, background="white").configure_view(stroke=None).configure_axis(
        labelColor="#587169", gridColor="#e8efeb", domain=False, ticks=False, labelPadding=8)
