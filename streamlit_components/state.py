"""Altair chart builders for the YusufTech Cloud Streamlit dashboard."""
from __future__ import annotations

import math

import altair as alt
import pandas as pd

from streamlit_components.state import SEGMENTS, format_rupiah, get_segment


def _style_chart(chart: alt.Chart, dark_mode: bool, height: int = 280) -> alt.Chart:
    axis_color = "#9ca8a1" if dark_mode else "#78716c"
    grid_color = "#2a3831" if dark_mode else "#e7e5df"
    title_color = "#f3f4f6" if dark_mode else "#1c1917"
    return (
        chart.properties(height=height)
        .configure(background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=axis_color,
            titleColor=title_color,
            gridColor=grid_color,
            gridDash=[3, 4],
            domainColor=grid_color,
            labelFont="Inter",
            titleFont="Inter",
            labelFontSize=11,
            titleFontSize=11,
        )
        .configure_legend(
            labelColor=title_color,
            titleColor=title_color,
            labelFont="Inter",
            titleFont="Inter",
            orient="top",
        )
    )


def build_monthly_bars_chart(bars: list[dict], dark_mode: bool = False) -> alt.Chart:
    rows = []
    for item in bars:
        rows.append({
            "Bulan": item["month"],
            "Jenis": "Income",
            "Nominal": item["income"],
            "NominalFmt": format_rupiah(item["income"]),
        })
        rows.append({
            "Bulan": item["month"],
            "Jenis": "Expense",
            "Nominal": item["expense"],
            "NominalFmt": format_rupiah(item["expense"]),
        })
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame([{"Bulan": "-", "Jenis": "Income", "Nominal": 0, "NominalFmt": "Rp 0"}])

    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=18)
        .encode(
            x=alt.X("Bulan:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Jenis:N", sort=["Income", "Expense"]),
            y=alt.Y("Nominal:Q", title=None, axis=alt.Axis(format="~s")),
            color=alt.Color(
                "Jenis:N",
                scale=alt.Scale(domain=["Income", "Expense"], range=["#15803d", "#dc2626"]),
                legend=alt.Legend(title=None),
            ),
            tooltip=[
                alt.Tooltip("Bulan:N", title="Bulan"),
                alt.Tooltip("Jenis:N", title="Jenis"),
                alt.Tooltip("NominalFmt:N", title="Nominal"),
            ],
        )
    )
    return _style_chart(chart, dark_mode, height=265)


def build_bep_chart(
    isp_cost: int,
    hosting_price: int,
    bep_isp_ceil: int,
    bep_opex_6m: int,
    opex_routine_6m: int,
    dark_mode: bool = False,
) -> alt.Chart:
    safe_price = max(1, hosting_price)
    max_web = max(25, math.ceil((max(bep_isp_ceil, bep_opex_6m, 1) * 1.35) / 5) * 5)

    line_rows = []
    step = max(1, max_web // 25)
    webs = sorted(set(list(range(0, max_web + 1, step)) + [max_web]))
    for w in webs:
        rev = w * safe_price
        line_rows.extend([
            {"Web": w, "Seri": "Pendapatan Hosting", "Nilai": rev, "NilaiFmt": format_rupiah(rev)},
            {"Web": w, "Seri": "Biaya Tetap ISP", "Nilai": isp_cost, "NilaiFmt": format_rupiah(isp_cost)},
            {"Web": w, "Seri": "Biaya rata-rata", "Nilai": opex_routine_6m, "NilaiFmt": format_rupiah(opex_routine_6m)},
        ])
    df_lines = pd.DataFrame(line_rows)

    opex_color = "#4ade80" if dark_mode else "#14532d"
    lines = (
        alt.Chart(df_lines)
        .mark_line(strokeWidth=2.6)
        .encode(
            x=alt.X("Web:Q", title="Jumlah Website Aktif per Bulan", scale=alt.Scale(domain=[0, max_web])),
            y=alt.Y("Nilai:Q", title="Nominal (Rp)", axis=alt.Axis(format="~s")),
            color=alt.Color(
                "Seri:N",
                scale=alt.Scale(
                    domain=["Pendapatan Hosting", "Biaya Tetap ISP", "Biaya rata-rata"],
                    range=["#15803d", "#dc2626", opex_color],
                ),
                legend=alt.Legend(title=None),
            ),
            tooltip=[
                alt.Tooltip("Seri:N", title="Komponen"),
                alt.Tooltip("Web:Q", title="Website"),
                alt.Tooltip("NilaiFmt:N", title="Nominal"),
            ],
        )
    )

    pts_df = pd.DataFrame([
        {
            "Web": isp_cost / safe_price,
            "Nilai": isp_cost,
            "Label": f"BEP ISP · {bep_isp_ceil} web",
            "Judul": "BEP Internet / IP",
            "NominalFmt": format_rupiah(isp_cost),
            "WebInt": bep_isp_ceil,
        },
        {
            "Web": opex_routine_6m / safe_price,
            "Nilai": opex_routine_6m,
            "Label": f"BEP biaya · {bep_opex_6m} web",
            "Judul": "BEP biaya rata-rata",
            "NominalFmt": format_rupiah(opex_routine_6m),
            "WebInt": bep_opex_6m,
        },
    ])

    pts = (
        alt.Chart(pts_df)
        .mark_point(filled=True, size=110, color="#eab308", stroke="#ffffff", strokeWidth=2)
        .encode(
            x="Web:Q",
            y="Nilai:Q",
            tooltip=[
                alt.Tooltip("Judul:N", title="Titik Impas"),
                alt.Tooltip("WebInt:Q", title="Website (dibulatkan)"),
                alt.Tooltip("NominalFmt:N", title="Nominal"),
            ],
        )
    )

    lbl_color = "#fde047" if dark_mode else "#854d0e"
    labels = (
        alt.Chart(pts_df)
        .mark_text(align="left", dx=8, dy=12, fontSize=11, fontWeight="bold", color=lbl_color)
        .encode(x="Web:Q", y="Nilai:Q", text="Label:N")
    )

    return _style_chart((lines + pts + labels), dark_mode, height=300)


def build_risk_matrix_chart(points: list[dict], show_labels: bool = True, dark_mode: bool = False) -> alt.Chart:
    zones_df = pd.DataFrame([
        {"x1": 0, "x2": 55, "y1": 0, "y2": 55, "zona": "ZONA AMAN", "color": "rgba(34, 197, 94, 0.14)"},
        {"x1": 0, "x2": 55, "y1": 55, "y2": 100, "zona": "WASPADA CHURN", "color": "rgba(249, 115, 22, 0.15)"},
        {"x1": 55, "x2": 100, "y1": 0, "y2": 55, "zona": "RISIKO TELAT BAYAR", "color": "rgba(234, 179, 8, 0.17)"},
        {"x1": 55, "x2": 100, "y1": 55, "y2": 100, "zona": "ZONA KRITIS", "color": "rgba(239, 68, 68, 0.17)"},
    ])
    quads = (
        alt.Chart(zones_df)
        .mark_rect()
        .encode(
            x=alt.X("x1:Q", scale=alt.Scale(domain=[0, 100])),
            x2="x2:Q",
            y=alt.Y("y1:Q", scale=alt.Scale(domain=[0, 100])),
            y2="y2:Q",
            color=alt.Color("color:N", scale=None, legend=None),
        )
    )

    thresh_x = alt.Chart(pd.DataFrame({"x": [55]})).mark_rule(color="#dc2626", strokeDash=[5, 4], strokeWidth=1.4, opacity=0.75).encode(x="x:Q")
    thresh_y = alt.Chart(pd.DataFrame({"y": [55]})).mark_rule(color="#dc2626", strokeDash=[5, 4], strokeWidth=1.4, opacity=0.75).encode(y="y:Q")

    quad_labels_df = pd.DataFrame([
        {"x": 3, "y": 4, "text": "ZONA AMAN", "align": "left", "color": "#4ade80" if dark_mode else "#15803d"},
        {"x": 3, "y": 96, "text": "WASPADA CHURN", "align": "left", "color": "#fb923c" if dark_mode else "#c2410c"},
        {"x": 97, "y": 4, "text": "RISIKO TELAT BAYAR", "align": "right", "color": "#facc15" if dark_mode else "#a16207"},
        {"x": 97, "y": 96, "text": "ZONA KRITIS (TELAT & CHURN)", "align": "right", "color": "#f87171" if dark_mode else "#b91c1c"},
    ])
    q_text_layers = []
    for _, row in quad_labels_df.iterrows():
        q_text_layers.append(
            alt.Chart(pd.DataFrame([row.to_dict()]))
            .mark_text(align=row["align"], fontSize=10, fontWeight="bold", color=row["color"], opacity=0.9)
            .encode(x="x:Q", y="y:Q", text="text:N")
        )

    pts_rows = []
    for pt in points:
        seg = get_segment(pt.get("segment"))
        pts_rows.append({
            "id": pt["id"],
            "name": pt["name"],
            "label": f"{pt['name']} ({pt['websites']})",
            "segment": seg["label"],
            "websites": max(1, int(pt["websites"])),
            "websites_raw": int(pt["websites"]),
            "x": float(pt["x"]),
            "y": float(pt["y"]),
            "status": pt["status"],
        })
    df_pts = pd.DataFrame(pts_rows)

    layers = [quads, thresh_x, thresh_y, *q_text_layers]
    if not df_pts.empty:
        seg_domain = [s["label"] for s in SEGMENTS]
        seg_range = [s["color"] for s in SEGMENTS]
        scatter = (
            alt.Chart(df_pts)
            .mark_circle(opacity=0.88, stroke="#ffffff" if not dark_mode else "#141c18", strokeWidth=1.8)
            .encode(
                x=alt.X("x:Q", title="Skor Telat Bayar (0–100)", scale=alt.Scale(domain=[0, 100])),
                y=alt.Y("y:Q", title="Skor Tidak Lanjut / Churn (0–100)", scale=alt.Scale(domain=[0, 100])),
                size=alt.Size("websites:Q", scale=alt.Scale(range=[80, 720]), legend=None),
                color=alt.Color(
                    "segment:N",
                    scale=alt.Scale(domain=seg_domain, range=seg_range),
                    legend=alt.Legend(title="Segmen"),
                ),
                tooltip=[
                    alt.Tooltip("id:N", title="ID"),
                    alt.Tooltip("name:N", title="Pelanggan"),
                    alt.Tooltip("segment:N", title="Segmen"),
                    alt.Tooltip("websites_raw:Q", title="Website Aktif"),
                    alt.Tooltip("x:Q", title="Skor Telat", format=".1f"),
                    alt.Tooltip("y:Q", title="Skor Churn", format=".1f"),
                    alt.Tooltip("status:N", title="Status"),
                ],
            )
            .interactive()
        )
        layers.append(scatter)

        if show_labels:
            lbl_color = "#e5e7eb" if dark_mode else "#1c1917"
            pt_labels = (
                alt.Chart(df_pts)
                .mark_text(dx=10, dy=-6, align="left", fontSize=10, fontWeight=600, color=lbl_color)
                .encode(x="x:Q", y="y:Q", text="label:N")
            )
            layers.append(pt_labels)

    combined = alt.layer(*layers).encode(
        x=alt.X(scale=alt.Scale(domain=[0, 100]), title="Skor Telat Bayar (0–100)"),
        y=alt.Y(scale=alt.Scale(domain=[0, 100]), title="Skor Tidak Lanjut / Churn (0–100)"),
    )
    return _style_chart(combined, dark_mode, height=370)


def build_delay_histogram_chart(distribution: list[dict], dark_mode: bool = False) -> alt.Chart:
    tone_label = {"green": "Tepat Waktu (≤ 0 hr)", "yellow": "Telat 1–4 hr", "red": "Telat > 4 hr"}
    rows = [
        {
            "Hari": str(b["day"]),
            "HariNum": b["day"],
            "Invoice": b["invoices"],
            "Kategori": tone_label.get(b["tone"], "Tepat Waktu (≤ 0 hr)"),
        }
        for b in distribution
    ]
    df = pd.DataFrame(rows)
    bars = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Hari:N", sort=alt.SortField("HariNum", order="ascending"), title="Selisih Hari dari Jatuh Tempo", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Invoice:Q", title="Jumlah Invoice"),
            color=alt.Color(
                "Kategori:N",
                scale=alt.Scale(
                    domain=["Tepat Waktu (≤ 0 hr)", "Telat 1–4 hr", "Telat > 4 hr"],
                    range=["#059669", "#d97706", "#e11d48"],
                ),
                legend=alt.Legend(title=None),
            ),
            tooltip=[
                alt.Tooltip("HariNum:Q", title="Hari Keterlambatan"),
                alt.Tooltip("Invoice:Q", title="Jumlah Invoice"),
                alt.Tooltip("Kategori:N", title="Kategori"),
            ],
        )
    )
    return _style_chart(bars, dark_mode, height=255)


def build_simulation_projection_chart(
    monthly_profit: float,
    baseline_monthly_profit: float,
    months: list[str],
    dark_mode: bool = False,
) -> alt.Chart:
    rows = []
    for idx, month in enumerate(months, start=1):
        sim_val = round(monthly_profit * idx)
        base_val = round(baseline_monthly_profit * idx)
        rows.append({"Bulan": month, "Skenario": "Target", "Kumulatif": sim_val, "Fmt": format_rupiah(sim_val)})
        rows.append({"Bulan": month, "Skenario": "Skenario awal", "Kumulatif": base_val, "Fmt": format_rupiah(base_val)})
    df = pd.DataFrame(rows)

    target_color = "#15803d" if monthly_profit >= 0 else "#dc2626"
    df_target = df[df["Skenario"] == "Target"]
    df_base = df[df["Skenario"] == "Skenario awal"]

    zero_rule = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(
        color="#9ca8a1" if dark_mode else "#57534e", strokeDash=[3, 4], strokeWidth=1
    ).encode(y="y:Q")

    area = (
        alt.Chart(df_target)
        .mark_area(opacity=0.14, color=target_color)
        .encode(
            x=alt.X("Bulan:N", sort=None, title=f"Proyeksi {len(months)} Bulan ke Depan (Kumulatif)", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Kumulatif:Q", title="Akumulasi Profit (Rp)", axis=alt.Axis(format="~s")),
        )
    )

    lines = (
        alt.Chart(df)
        .mark_line(point=True, strokeWidth=2.6)
        .encode(
            x=alt.X("Bulan:N", sort=None),
            y="Kumulatif:Q",
            color=alt.Color(
                "Skenario:N",
                scale=alt.Scale(domain=["Target", "Skenario awal"], range=[target_color, "#eab308"]),
                legend=alt.Legend(title=None),
            ),
            strokeDash=alt.StrokeDash(
                "Skenario:N",
                scale=alt.Scale(domain=["Target", "Skenario awal"], range=[[1, 0], [6, 5]]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Bulan:N", title="Bulan"),
                alt.Tooltip("Skenario:N", title="Skenario"),
                alt.Tooltip("Fmt:N", title="Akumulasi"),
            ],
        )
    )

    return _style_chart((zero_rule + area + lines), dark_mode, height=280)


def build_prediction_validation_chart(table: list[dict], dark_mode: bool = False) -> alt.Chart:
    rows = table[-24:]
    long_rows = []
    fc_months = []
    for r in rows:
        if r["period"] == "Forecast":
            fc_months.append(r["month"])
        if r.get("actual_net") is not None:
            long_rows.append({
                "Bulan": r["month"],
                "Seri": "Profit aktual",
                "Nilai": r["actual_net"],
                "Fmt": format_rupiah(r["actual_net"]),
            })
        long_rows.append({
            "Bulan": r["month"],
            "Seri": "Hybrid",
            "Nilai": r["pred_hybrid"],
            "Fmt": format_rupiah(r["pred_hybrid"]),
        })

    df = pd.DataFrame(long_rows)
    layers = []

    if fc_months:
        fc_bg = pd.DataFrame([{"x1": fc_months[0], "x2": fc_months[-1]}])
        layers.append(
            alt.Chart(fc_bg)
            .mark_rect(color="#eab308", opacity=0.10)
            .encode(x=alt.X("x1:N", sort=None), x2="x2:N")
        )
        layers.append(
            alt.Chart(pd.DataFrame([{"x": fc_months[0]}]))
            .mark_rule(color="#eab308", strokeDash=[4, 4], strokeWidth=1.3)
            .encode(x=alt.X("x:N", sort=None))
        )

    layers.append(
        alt.Chart(pd.DataFrame({"y": [0]}))
        .mark_rule(color="#9ca8a1" if dark_mode else "#57534e", strokeDash=[3, 4], strokeWidth=1)
        .encode(y="y:Q")
    )

    lines = (
        alt.Chart(df)
        .mark_line(point=True, strokeWidth=2.5)
        .encode(
            x=alt.X("Bulan:N", sort=None, title=None, axis=alt.Axis(labelAngle=-25)),
            y=alt.Y("Nilai:Q", title="Net Profit (Rp)", axis=alt.Axis(format="~s")),
            color=alt.Color(
                "Seri:N",
                scale=alt.Scale(domain=["Profit aktual", "Hybrid"], range=["#15803d", "#d99a12"]),
                legend=alt.Legend(title=None),
            ),
            strokeDash=alt.StrokeDash(
                "Seri:N",
                scale=alt.Scale(domain=["Profit aktual", "Hybrid"], range=[[1, 0], [5, 4]]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Bulan:N", title="Bulan"),
                alt.Tooltip("Seri:N", title="Seri"),
                alt.Tooltip("Fmt:N", title="Nominal"),
            ],
        )
    )
    layers.append(lines)
    return _style_chart(alt.layer(*layers), dark_mode, height=285)


def build_segment_donut_chart(segments: list[dict], dark_mode: bool = False) -> alt.Chart:
    rows = []
    for seg in segments:
        color = get_segment(seg["label"])["color"]
        rows.append({
            "Segmen": seg["label"],
            "Nominal": seg["amount"],
            "Persen": f"{seg['pct']}%",
            "Fmt": format_rupiah(seg["amount"]),
            "Color": color,
        })
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame([{"Segmen": "Lainnya", "Nominal": 1, "Persen": "0%", "Fmt": "Rp 0", "Color": "#C0022F"}])

    chart = (
        alt.Chart(df)
        .mark_arc(innerRadius=58, outerRadius=95, padAngle=0.02, cornerRadius=4)
        .encode(
            theta=alt.Theta("Nominal:Q", stack=True),
            color=alt.Color(
                "Segmen:N",
                scale=alt.Scale(domain=df["Segmen"].tolist(), range=df["Color"].tolist()),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Segmen:N", title="Segmen"),
                alt.Tooltip("Persen:N", title="Porsi"),
                alt.Tooltip("Fmt:N", title="Total Income"),
            ],
        )
    )
    return _style_chart(chart, dark_mode, height=235)
