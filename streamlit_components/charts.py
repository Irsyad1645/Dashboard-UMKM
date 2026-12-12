"""Altair and interactive SVG chart builders for the YusufTech Cloud Streamlit dashboard."""
from __future__ import annotations

import json
import math

import altair as alt
import pandas as pd

from streamlit_components.state import SEGMENTS, format_rupiah, get_segment


def _style_chart(chart: alt.Chart, dark_mode: bool, height: int = 280) -> alt.Chart:
    axis_color = "#9ca8a1" if dark_mode else "#78716c"
    grid_color = "#2a3831" if dark_mode else "#e7e5df"
    title_color = "#f3f4f6" if dark_mode else "#1c1917"
    return (
        chart.properties(width="container", height=height)
        .configure(background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=axis_color,
            titleColor=title_color,
            gridColor=grid_color,
            gridDash=[3, 4],
            domain=False,
            ticks=False,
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
    if len(months) == 1:
        rows.append({"Bulan": "Awal", "Skenario": "Target", "Kumulatif": 0, "Fmt": format_rupiah(0)})
        rows.append({"Bulan": "Awal", "Skenario": "Skenario awal", "Kumulatif": 0, "Fmt": format_rupiah(0)})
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

    total_amount = sum(seg["amount"] for seg in segments)
    center_label = f"Rp {total_amount / 1_000_000:.1f}".replace(".", ",") + " jt" if abs(total_amount) >= 1_000_000 else format_rupiah(total_amount)

    arc = (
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
    txt_col = "#f3f4f6" if dark_mode else "#1c1917"
    muted_col = "#9ca8a1" if dark_mode else "#57534e"
    center_main = alt.Chart(pd.DataFrame([{"text": center_label}])).mark_text(
        fontSize=15, fontWeight="bold", dy=-6, color=txt_col
    ).encode(text="text:N")
    center_sub = alt.Chart(pd.DataFrame([{"text": f"Total ({len(segments)} segmen)"}])).mark_text(
        fontSize=10, dy=12, color=muted_col
    ).encode(text="text:N")
    return _style_chart((arc + center_main + center_sub), dark_mode, height=235)


def build_segment_donut_html(segments: list[dict], dark_mode: bool = False) -> str:
    """Interactive Donut chart with center total/percentage readout and hover/click legend."""
    from streamlit_components.state import format_compact_rp

    total_income = sum(int(seg["amount"]) for seg in segments)
    total_label = format_compact_rp(total_income)
    slices_payload = []
    for seg in segments:
        col = get_segment(seg["label"])["color"]
        slices_payload.append({
            "label": str(seg["label"]),
            "amount": int(seg["amount"]),
            "compact": format_compact_rp(seg["amount"]),
            "pct": int(seg["pct"]),
            "color": col,
        })

    slices_json = json.dumps(slices_payload)
    text_col = "#f3f4f6" if dark_mode else "#1c1917"
    muted_col = "#9ca8a1" if dark_mode else "#57534e"
    surface_col = "#141c18" if dark_mode else "#ffffff"
    track_col = "#2a3831" if dark_mode else "#e7e5df"
    hover_bg = "rgba(34, 197, 94, 0.12)" if dark_mode else "rgba(21, 128, 61, 0.06)"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; font-family: "Inter", system-ui, -apple-system, sans-serif; font-variant-numeric: tabular-nums; }}
  html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; color: {text_col}; }}
  .layout {{
    display: flex; align-items: center; justify-content: center; gap: 22px;
    min-height: 230px; padding: 6px 4px;
  }}
  .donut-wrap {{ position: relative; width: 204px; height: 204px; flex: 0 0 auto; }}
  svg {{ display: block; width: 100%; height: 100%; overflow: visible; }}
  .track {{ stroke: {track_col}; opacity: 0.45; }}
  .slice {{ cursor: pointer; outline: none; transition: stroke-width .2s cubic-bezier(.22,1,.36,1), opacity .2s ease, filter .2s ease; }}
  .slice.active {{ filter: drop-shadow(0 5px 12px rgba(0,0,0,0.22)); }}
  .slice.dimmed {{ opacity: 0.35; }}
  .center {{
    position: absolute; inset: 0; display: flex; flex-direction: column;
    align-items: center; justify-content: center; text-align: center;
    pointer-events: none; padding: 0 34px;
  }}
  .center strong {{
    font-family: "Plus Jakarta Sans", "Inter", sans-serif;
    font-size: 19px; font-weight: 800; letter-spacing: -.03em; line-height: 1.15; color: {text_col};
  }}
  .center strong.pct {{ font-size: 24px; }}
  .center span {{ margin-top: 3px; color: {muted_col}; font-size: 11.5px; font-weight: 700; }}
  .center small {{ margin-top: 2px; color: {muted_col}; font-size: 10.5px; font-weight: 600; }}
  .legend {{ flex: 1 1 200px; display: flex; flex-direction: column; gap: 8px; max-width: 310px; }}
  .legend-item {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    border: none; border-radius: 10px; background: {surface_col};
    padding: 10px 12px; color: {text_col}; cursor: pointer; text-align: left;
    transition: transform .18s ease, background-color .18s ease, opacity .18s ease;
  }}
  .legend-item:hover, .legend-item.active {{ transform: translateX(3px); background: {hover_bg}; }}
  .legend-item.dimmed {{ opacity: 0.5; }}
  .left {{ display: inline-flex; align-items: center; gap: 8px; font-size: 12.5px; font-weight: 600; color: {text_col}; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}
  .right {{ display: inline-flex; align-items: center; gap: 10px; }}
  .right small {{ color: {muted_col}; font-size: 11.5px; font-weight: 600; }}
  .right strong {{ color: {text_col}; font-size: 13px; font-weight: 800; min-width: 36px; text-align: right; }}
</style>
</head>
<body>
<div class="layout">
  <div class="donut-wrap">
    <svg id="donutSvg" viewBox="0 0 210 210"></svg>
    <div class="center" id="centerBox"></div>
  </div>
  <div class="legend" id="legendBox"></div>
</div>
<script>
const SLICES = {slices_json};
const TOTAL_INCOME = {total_income};
const TOTAL_LABEL = {json.dumps(total_label)};
const R = 74;
const C = 2 * Math.PI * R;

let hovered = null;
let selected = null;

function esc(s) {{
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}

function render() {{
  const activeIdx = hovered !== null ? hovered : selected;
  const svg = document.getElementById("donutSvg");
  const center = document.getElementById("centerBox");
  const legend = document.getElementById("legendBox");

  let cumDeg = -90;
  let svgHtml = `<circle class="track" cx="105" cy="105" r="${{R}}" fill="none" stroke-width="26" />`;

  SLICES.forEach((s, i) => {{
    const frac = TOTAL_INCOME > 0 ? s.amount / TOTAL_INCOME : s.pct / 100;
    const sweep = Math.max(0, frac * 360);
    const segLen = Math.max(0, frac * C);
    const gap = SLICES.length > 1 ? 2.5 : 0;
    const dashLen = Math.max(0, segLen - gap);
    const isAct = activeIdx === i;
    const isDim = activeIdx !== null && !isAct;
    svgHtml += `<circle class="slice ${{isAct ? 'active' : ''}} ${{isDim ? 'dimmed' : ''}}" ` +
      `data-idx="${{i}}" cx="105" cy="105" r="${{R}}" fill="none" stroke="${{s.color}}" ` +
      `stroke-width="${{isAct ? 33 : 26}}" stroke-dasharray="${{dashLen}} ${{C}}" ` +
      `transform="rotate(${{cumDeg}} 105 105)" />`;
    cumDeg += sweep;
  }});
  svg.innerHTML = svgHtml;

  if (activeIdx !== null && SLICES[activeIdx]) {{
    const s = SLICES[activeIdx];
    center.innerHTML = `<strong class="pct" style="color:${{s.color}}">${{s.pct}}%</strong><span>${{esc(s.label)}}</span><small>${{esc(s.compact)}}</small>`;
  }} else {{
    center.innerHTML = `<strong>${{esc(TOTAL_LABEL)}}</strong><span>Total Income</span><small>${{SLICES.length}} segmen</small>`;
  }}

  legend.innerHTML = SLICES.map((s, i) => {{
    const isAct = activeIdx === i;
    const isDim = activeIdx !== null && !isAct;
    return `<button type="button" class="legend-item ${{isAct ? 'active' : ''}} ${{isDim ? 'dimmed' : ''}}" data-idx="${{i}}">` +
      `<span class="left"><i class="dot" style="background:${{s.color}}"></i>${{esc(s.label)}}</span>` +
      `<span class="right"><small>${{esc(s.compact)}}</small><strong>${{s.pct}}%</strong></span>` +
      `</button>`;
  }}).join("");

  document.querySelectorAll("[data-idx]").forEach(el => {{
    const idx = Number(el.dataset.idx);
    el.addEventListener("mouseenter", () => {{ hovered = idx; render(); }});
    el.addEventListener("mouseleave", () => {{ hovered = null; render(); }});
    el.addEventListener("click", () => {{ selected = (selected === idx ? null : idx); render(); }});
  }});
}}

render();
</script>
</body>
</html>"""


def build_risk_matrix_html(points: list[dict], show_labels: bool = True, dark_mode: bool = False) -> str:
    """Interactive borderless SVG Risk Matrix with strict zoom bounds (span 15..100, clamped 0..100)."""
    pts_payload = []
    for pt in points:
        seg = get_segment(pt.get("segment"))
        pts_payload.append({
            "id": str(pt["id"]),
            "name": str(pt["name"]),
            "segment": seg["label"],
            "color": seg["color"],
            "websites": max(0, int(pt["websites"])),
            "x": float(pt["x"]),
            "y": float(pt["y"]),
            "status": str(pt["status"]),
        })

    pts_json = json.dumps(pts_payload)
    segs_json = json.dumps(SEGMENTS)
    show_labels_js = "true" if show_labels else "false"

    text_col = "#f3f4f6" if dark_mode else "#1c1917"
    muted_col = "#9ca8a1" if dark_mode else "#57534e"
    surface_col = "#141c18" if dark_mode else "#ffffff"
    subtle_col = "#1b2520" if dark_mode else "#f5f5f0"
    grid_col = "#2a3831" if dark_mode else "#e7e5df"
    pine_col = "#16a34a" if dark_mode else "#15803d"
    safe_fill = "rgba(34, 197, 94, 0.16)" if dark_mode else "rgba(34, 197, 94, 0.12)"
    churn_fill = "rgba(249, 115, 22, 0.18)" if dark_mode else "rgba(249, 115, 22, 0.13)"
    late_fill = "rgba(250, 204, 21, 0.15)" if dark_mode else "rgba(234, 179, 8, 0.15)"
    crit_fill = "rgba(239, 68, 68, 0.20)" if dark_mode else "rgba(239, 68, 68, 0.15)"
    safe_lbl = "#4ade80" if dark_mode else "#15803d"
    churn_lbl = "#fb923c" if dark_mode else "#c2410c"
    late_lbl = "#facc15" if dark_mode else "#a16207"
    crit_lbl = "#f87171" if dark_mode else "#b91c1c"
    tip_bg = "#141c18" if dark_mode else "#ffffff"
    tip_shadow = "0 8px 22px rgba(0,0,0,0.45)" if dark_mode else "0 8px 22px rgba(28,25,23,0.14)"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; font-family: "Inter", system-ui, -apple-system, sans-serif; font-variant-numeric: tabular-nums; }}
  html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; color: {text_col}; }}
  .wrap {{ width: 100%; position: relative; background: transparent; border: none; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 10px; padding: 4px 4px 8px;
  }}
  .legends {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; font-size: 12px; color: {muted_col}; }}
  .legends span {{ display: inline-flex; align-items: center; gap: 5px; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}
  .controls {{ display: flex; align-items: center; gap: 6px; }}
  .readout {{ font-size: 11.5px; font-weight: 600; color: {muted_col}; margin-right: 4px; }}
  .btn {{
    min-width: 30px; height: 28px; border: none; border-radius: 7px;
    background: {subtle_col}; color: {text_col}; font-size: 13px; font-weight: 700;
    padding: 0 9px; cursor: pointer; transition: background-color .16s ease, color .16s ease;
  }}
  .btn:hover:not(:disabled) {{ background: {pine_col}; color: #ffffff; }}
  .btn:disabled {{ opacity: 0.4; cursor: default; }}
  svg {{ display: block; width: 100%; height: 375px; user-select: none; touch-action: pan-y; }}
  svg.pannable {{ cursor: grab; touch-action: none; }}
  svg.dragging {{ cursor: grabbing; }}
  .gridline {{ stroke: {grid_col}; stroke-dasharray: 3 4; stroke-width: 1; }}
  .threshold {{ stroke: #dc2626; stroke-dasharray: 5 4; stroke-width: 1.5; opacity: 0.78; }}
  .tick {{ fill: {muted_col}; font-size: 10.5px; }}
  .ax-title {{ fill: {text_col}; font-size: 11px; font-weight: 700; }}
  .qlabel {{ font-size: 10px; font-weight: 800; letter-spacing: .06em; pointer-events: none; opacity: 0.92; }}
  .pt-label {{ fill: {text_col}; font-size: 10px; font-weight: 600; pointer-events: none; }}
  .pt-circle {{ cursor: pointer; transition: transform .14s ease; transform-box: fill-box; transform-origin: center; }}
  .pt-circle:hover {{ transform: scale(1.18); }}
  .tooltip {{
    position: fixed; z-index: 50; pointer-events: none; opacity: 0;
    background: {tip_bg}; color: {text_col}; border-radius: 9px;
    padding: 9px 11px; font-size: 11.5px; line-height: 1.45;
    box-shadow: {tip_shadow}; transition: opacity .1s ease; min-width: 175px;
  }}
  .tooltip strong {{ display: block; font-size: 12px; margin-bottom: 3px; }}
  .tooltip span {{ display: block; color: {muted_col}; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="toolbar">
    <div class="legends" id="legends"></div>
    <div class="controls">
      <span class="readout" id="readout">X 0–100 · Y 0–100</span>
      <button class="btn" id="zoomIn" title="Perbesar (maks. 15 unit)">+</button>
      <button class="btn" id="zoomOut" title="Perkecil">−</button>
      <button class="btn" id="resetBtn" style="font-size:11px;">Reset</button>
    </div>
  </div>
  <svg id="matrixSvg" viewBox="0 0 920 375" preserveAspectRatio="xMidYMid meet"></svg>
  <div class="tooltip" id="tooltip"></div>
</div>
<script>
const POINTS = {pts_json};
const SEGMENTS = {segs_json};
const SHOW_LABELS = {show_labels_js};
const MIN_SPAN = 15;
const MAX_SPAN = 100;

const plot = {{ left: 54, top: 14, width: 846, height: 312 }};
let view = {{ xMin: 0, xMax: 100, yMin: 0, yMax: 100 }};
let dragState = null;

const svg = document.getElementById("matrixSvg");
const readout = document.getElementById("readout");
const tooltip = document.getElementById("tooltip");
const zoomInBtn = document.getElementById("zoomIn");
const zoomOutBtn = document.getElementById("zoomOut");

const legendsEl = document.getElementById("legends");
legendsEl.innerHTML = '<span><strong style="color:{text_col}">Segmen:</strong></span>' +
  SEGMENTS.map(s => `<span><i class="dot" style="background:${{s.color}}"></i>${{s.label}}</span>`).join("");

function clampView(v) {{
  let w = Math.min(MAX_SPAN, Math.max(MIN_SPAN, v.xMax - v.xMin));
  let h = Math.min(MAX_SPAN, Math.max(MIN_SPAN, v.yMax - v.yMin));
  let xMin = Math.max(0, Math.min(100 - w, v.xMin));
  let yMin = Math.max(0, Math.min(100 - h, v.yMin));
  return {{ xMin, xMax: xMin + w, yMin, yMax: yMin + h }};
}}

function zoom(factor, fx = 0.5, fy = 0.5) {{
  const oldW = view.xMax - view.xMin;
  const oldH = view.yMax - view.yMin;
  const newW = Math.min(MAX_SPAN, Math.max(MIN_SPAN, oldW * factor));
  const newH = Math.min(MAX_SPAN, Math.max(MIN_SPAN, oldH * factor));
  if (Math.abs(newW - oldW) < 0.01 && Math.abs(newH - oldH) < 0.01) return false;
  const ax = view.xMin + fx * oldW;
  const ay = view.yMin + fy * oldH;
  view = clampView({{ xMin: ax - fx * newW, xMax: ax - fx * newW + newW, yMin: ay - fy * newH, yMax: ay - fy * newH + newH }});
  render();
  return true;
}}

function sx(v) {{ return plot.left + ((v - view.xMin) / (view.xMax - view.xMin)) * plot.width; }}
function sy(v) {{ return plot.top + plot.height - ((v - view.yMin) / (view.yMax - view.yMin)) * plot.height; }}

function esc(s) {{
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}

function render() {{
  const spanX = view.xMax - view.xMin;
  const isZoomed = spanX < 99.9 || (view.yMax - view.yMin) < 99.9;
  svg.classList.toggle("pannable", isZoomed);
  readout.textContent = `X ${{Math.round(view.xMin)}}–${{Math.round(view.xMax)}} · Y ${{Math.round(view.yMin)}}–${{Math.round(view.yMax)}}`;
  zoomInBtn.disabled = spanX <= MIN_SPAN + 0.1;
  zoomOutBtn.disabled = spanX >= MAX_SPAN - 0.1;

  const tx = sx(55);
  const ty = sy(55);
  const xTicks = Array.from({{length: 6}}, (_, i) => view.xMin + (spanX / 5) * i);
  const yTicks = Array.from({{length: 6}}, (_, i) => view.yMin + ((view.yMax - view.yMin) / 5) * i);

  let html = `<defs><clipPath id="clip"><rect x="${{plot.left}}" y="${{plot.top}}" width="${{plot.width}}" height="${{plot.height}}" /></clipPath></defs>`;
  html += `<g clip-path="url(#clip)">`;
  html += `<rect x="${{plot.left}}" y="${{ty}}" width="${{Math.max(0, tx - plot.left)}}" height="${{Math.max(0, plot.top + plot.height - ty)}}" fill="{safe_fill}" />`;
  html += `<rect x="${{plot.left}}" y="${{plot.top}}" width="${{Math.max(0, tx - plot.left)}}" height="${{Math.max(0, ty - plot.top)}}" fill="{churn_fill}" />`;
  html += `<rect x="${{tx}}" y="${{ty}}" width="${{Math.max(0, plot.left + plot.width - tx)}}" height="${{Math.max(0, plot.top + plot.height - ty)}}" fill="{late_fill}" />`;
  html += `<rect x="${{tx}}" y="${{plot.top}}" width="${{Math.max(0, plot.left + plot.width - tx)}}" height="${{Math.max(0, ty - plot.top)}}" fill="{crit_fill}" />`;
  html += `</g>`;

  for (const t of xTicks) {{
    const x = sx(t);
    html += `<line class="gridline" x1="${{x}}" x2="${{x}}" y1="${{plot.top}}" y2="${{plot.top + plot.height}}" />`;
    html += `<text class="tick" text-anchor="middle" x="${{x}}" y="${{plot.top + plot.height + 16}}">${{Math.round(t)}}</text>`;
  }}
  for (const t of yTicks) {{
    const y = sy(t);
    html += `<line class="gridline" x1="${{plot.left}}" x2="${{plot.left + plot.width}}" y1="${{y}}" y2="${{y}}" />`;
    html += `<text class="tick" text-anchor="end" x="${{plot.left - 8}}" y="${{y + 4}}">${{Math.round(t)}}</text>`;
  }}

  if (view.xMin <= 55 && view.xMax >= 55) html += `<line class="threshold" x1="${{tx}}" x2="${{tx}}" y1="${{plot.top}}" y2="${{plot.top + plot.height}}" />`;
  if (view.yMin <= 55 && view.yMax >= 55) html += `<line class="threshold" x1="${{plot.left}}" x2="${{plot.left + plot.width}}" y1="${{ty}}" y2="${{ty}}" />`;

  if (view.xMin <= 55 && view.xMax >= 55 && view.yMin <= 55 && view.yMax >= 55) {{
    html += `<text class="qlabel" fill="{safe_lbl}" x="${{plot.left + 10}}" y="${{plot.top + plot.height - 10}}">ZONA AMAN</text>`;
    html += `<text class="qlabel" fill="{churn_lbl}" x="${{plot.left + 10}}" y="${{plot.top + 18}}">WASPADA CHURN</text>`;
    html += `<text class="qlabel" fill="{late_lbl}" text-anchor="end" x="${{plot.left + plot.width - 10}}" y="${{plot.top + plot.height - 10}}">RISIKO TELAT BAYAR</text>`;
    html += `<text class="qlabel" fill="{crit_lbl}" text-anchor="end" x="${{plot.left + plot.width - 10}}" y="${{plot.top + 18}}">ZONA KRITIS (TELAT &amp; CHURN)</text>`;
  }}

  const visible = POINTS.filter(p => p.x >= view.xMin && p.x <= view.xMax && p.y >= view.yMin && p.y <= view.yMax);
  const placed = [];
  const layout = visible.map(p => {{
    const cx = sx(p.x);
    const cy = sy(p.y);
    const r = 5 + ((Math.sqrt(Math.max(1, p.websites)) - 1) / (Math.sqrt(30) - 1)) * 8;
    const nearRight = cx > plot.left + plot.width - 140;
    let dx = nearRight ? -(r + 6) : (r + 6);
    let dy = 3;
    for (const prev of placed) {{
      if (Math.abs(prev.x - cx) < 110 && Math.abs(prev.y - (cy + dy)) < 13) {{
        dy = prev.y > cy ? -11 : 13;
      }}
    }}
    placed.push({{ x: cx, y: cy + dy }});
    return {{ p, cx, cy, r, dx, dy, anchor: nearRight ? "end" : "start" }};
  }});

  if (SHOW_LABELS) {{
    html += `<g clip-path="url(#clip)">`;
    for (const item of layout) {{
      html += `<text class="pt-label" text-anchor="${{item.anchor}}" x="${{item.cx + item.dx}}" y="${{item.cy + item.dy}}">${{esc(item.p.name)}} (${{item.p.websites}})</text>`;
    }}
    html += `</g>`;
  }}

  html += `<g clip-path="url(#clip)">`;
  layout.forEach((item, idx) => {{
    const isCrit = item.p.x >= 55 && item.p.y >= 55;
    const isRisk = item.p.x >= 55 || item.p.y >= 55;
    const ringCol = isCrit ? "#DC2626" : (item.p.y >= 55 ? "#EA580C" : "#CA8A04");
    if (isRisk) {{
      html += `<circle cx="${{item.cx}}" cy="${{item.cy}}" r="${{item.r + 4.5}}" fill="none" stroke="${{ringCol}}" stroke-opacity="0.75" stroke-width="1.8" stroke-dasharray="2.5 2" />`;
    }}
    html += `<circle class="pt-circle" data-idx="${{idx}}" cx="${{item.cx}}" cy="${{item.cy}}" r="${{item.r}}" fill="${{item.p.color}}" stroke="{surface_col}" stroke-width="2" />`;
  }});
  html += `</g>`;

  html += `<text class="ax-title" text-anchor="middle" x="${{plot.left + plot.width / 2}}" y="366">Skor Telat Bayar (0–100)</text>`;
  html += `<text class="ax-title" text-anchor="middle" transform="translate(15 ${{plot.top + plot.height / 2}}) rotate(-90)">Skor Tidak Lanjut / Churn (0–100)</text>`;
  svg.innerHTML = html;

  svg.querySelectorAll(".pt-circle").forEach(el => {{
    const p = layout[Number(el.dataset.idx)].p;
    el.addEventListener("mouseenter", (e) => {{
      tooltip.innerHTML = `<strong>${{esc(p.id)}} · ${{esc(p.name)}}</strong>` +
        `<span>Segmen: ${{esc(p.segment)}} · ${{p.websites}} Web</span>` +
        `<span>Skor Telat: ${{p.x.toFixed(1)}}</span>` +
        `<span>Skor Churn: ${{p.y.toFixed(1)}}</span>` +
        `<span>Status: ${{esc(p.status)}}</span>`;
      tooltip.style.opacity = "1";
      moveTip(e);
    }});
    el.addEventListener("mousemove", moveTip);
    el.addEventListener("mouseleave", () => {{ tooltip.style.opacity = "0"; }});
  }});
}}

function moveTip(e) {{
  const x = Math.min(window.innerWidth - 200, e.clientX + 14);
  const y = Math.max(8, e.clientY - 24);
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
}}

svg.addEventListener("wheel", (e) => {{
  const isZoomOutAtMax = e.deltaY > 0 && (view.xMax - view.xMin) >= MAX_SPAN - 0.1;
  if (isZoomOutAtMax) return;
  e.preventDefault();
  const rect = svg.getBoundingClientRect();
  const svgX = ((e.clientX - rect.left) / rect.width) * 920;
  const svgY = ((e.clientY - rect.top) / rect.height) * 375;
  const fx = Math.min(1, Math.max(0, (svgX - plot.left) / plot.width));
  const fy = Math.min(1, Math.max(0, 1 - (svgY - plot.top) / plot.height));
  zoom(e.deltaY < 0 ? 0.85 : 1.18, fx, fy);
}}, {{ passive: false }});

svg.addEventListener("pointerdown", (e) => {{
  if (e.button !== 0 || e.target.classList.contains("pt-circle")) return;
  if ((view.xMax - view.xMin) >= 99.9 && (view.yMax - view.yMin) >= 99.9) return;
  dragState = {{ sx: e.clientX, sy: e.clientY, start: {{ ...view }} }};
  svg.classList.add("dragging");
  svg.setPointerCapture?.(e.pointerId);
}});

svg.addEventListener("pointermove", (e) => {{
  if (!dragState) return;
  const rect = svg.getBoundingClientRect();
  const spanX = dragState.start.xMax - dragState.start.xMin;
  const spanY = dragState.start.yMax - dragState.start.yMin;
  const pxW = (plot.width / 920) * rect.width;
  const pxH = (plot.height / 375) * rect.height;
  const dx = ((e.clientX - dragState.sx) / Math.max(1, pxW)) * spanX;
  const dy = ((e.clientY - dragState.sy) / Math.max(1, pxH)) * spanY;
  view = clampView({{ xMin: dragState.start.xMin - dx, xMax: dragState.start.xMin - dx + spanX, yMin: dragState.start.yMin + dy, yMax: dragState.start.yMin + dy + spanY }});
  render();
}});

function endDrag() {{ dragState = null; svg.classList.remove("dragging"); }}
svg.addEventListener("pointerup", endDrag);
svg.addEventListener("pointercancel", endDrag);

zoomInBtn.addEventListener("click", () => zoom(0.75));
zoomOutBtn.addEventListener("click", () => zoom(1.33));
document.getElementById("resetBtn").addEventListener("click", () => {{ view = {{ xMin: 0, xMax: 100, yMin: 0, yMax: 100 }}; render(); }});

render();
</script>
</body>
</html>"""
