"""Tab renderers and Owner Guide dialog for the YusufTech Cloud Streamlit dashboard."""
from __future__ import annotations

import streamlit as st

from streamlit_components.charts import (
    build_bep_chart,
    build_delay_histogram_chart,
    build_monthly_bars_chart,
    build_prediction_validation_chart,
    build_risk_matrix_chart,
    build_segment_donut_chart,
    build_simulation_projection_chart,
)
from streamlit_components.state import (
    SEGMENTS,
    TABS,
    build_report_bytes,
    format_compact_rp,
    format_rupiah,
    get_segment,
    simulate_target_profit,
)
from streamlit_components.styles import (
    esc,
    render_business_status_banner,
    render_html,
    render_kpi_card,
    render_matrix_insights,
    render_overdue_cards,
    render_priority_list,
    render_ranking_bars,
    render_section_head,
    render_styled_table,
)


@st.dialog("Cara membaca dashboard YusufTech Cloud", width="large")
def show_owner_guide() -> None:
    st.caption("Panduan cepat & kamus owner")
    st.write(
        "Pantau kesehatan keuangan, proyeksi untung-rugi, dan risiko pelanggan "
        "tanpa harus membaca rumus statistik."
    )
    st.subheader("Peta 5 tab yang tersedia")
    cols = st.columns(2)
    for idx, tab in enumerate(TABS):
        with cols[idx % 2]:
            st.markdown(f"**{idx + 1}. {tab['label']}**")
            st.caption(tab["description"])
    st.divider()
    st.markdown(
        "- **Batas periode default**: akhir bulan terakhir yang sudah selesai (WIB). "
        "Aktifkan **Sertakan bulan berjalan** di sidebar untuk membaca transaksi hingga hari ini.\n"
        "- **Keuangan hanya lunas**: menyaring transaksi berstatus `Paid` pada laporan keuangan, "
        "sementara tagihan jatuh tempo & skor risiko tetap memantau seluruh status.\n"
        "- **Skor Telat & Churn (0–100)**: indikator prioritas tindak lanjut dengan ambang **55**."
    )


def render_summary_tab(data: dict, isp_cost: int, hosting_price: int, forecast_months: int, dark_mode: bool) -> None:
    kpis = data["kpis"]
    summary = data["summary"]
    meta = data["meta"]
    metrics = data["bep"]["metrics"]

    last_actual_month = next(
        (r["month"] for r in reversed(data["bep"]["table"]) if r["period"] != "Forecast"),
        meta["end_month"],
    )
    test_r2 = metrics["test_r2"]
    proj_badge = "Uji terbatas" if test_r2 is None else ("R² uji negatif" if test_r2 < 0 else "Hybrid")
    proj_tone = "red" if kpis["projected_profit"] < 0 else ("green" if (test_r2 is not None and test_r2 > 0) else "yellow")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "BEP Internet / IP (Minimal)",
            f"{kpis['bep_isp_ceil']} Website / Bln",
            f"{format_rupiah(isp_cost)} ÷ {format_rupiah(hosting_price)}",
            f"{kpis['bep_isp_exact']} web",
            "green",
            "bep",
        )
    with c2:
        vs_bep = kpis["vs_bep"]
        render_kpi_card(
            f"Posisi Aktual ({last_actual_month})",
            f"{kpis['active_websites']} Website",
            f"{kpis['active_clients']} klien aktif",
            f"{'+' + str(vs_bep) if vs_bep >= 0 else vs_bep} vs BEP",
            "green" if vs_bep >= 0 else "red",
            "websites",
        )
    with c3:
        render_kpi_card(
            "Selisih Pemasukan dan Biaya",
            format_rupiah(kpis["total_net_profit"]),
            f"{meta['start_month']} – {meta['end_month']}",
            f"{kpis['profitable_months']} Untung / {kpis['loss_months']} Rugi",
            "green" if kpis["total_net_profit"] >= 0 else "red",
            "wallet",
        )
    with c4:
        render_kpi_card(
            f"Proyeksi Profit {forecast_months} Bln",
            format_rupiah(kpis["projected_profit"]),
            f"OLS murni: {format_rupiah(kpis['ols_pure'])}",
            proj_badge,
            proj_tone,
            "trend",
        )

    render_business_status_banner(data, isp_cost, hosting_price, forecast_months)

    render_section_head("", "Sorotan pada batas periode")
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        cnt = summary["overdue_clients_count"]
        render_kpi_card(
            "Klien Lewat Jatuh Tempo",
            f"{cnt} Klien",
            "Cek Tab Jatuh Tempo & Churn",
            "Segera Follow-up" if cnt else "Tidak ada tunggakan",
            "red" if cnt else "green",
            "overdue",
        )
    with s2:
        render_kpi_card(
            "Skor Churn ≥ 55",
            f"{summary['churn_risk_count']} Klien",
            "Potensi omzet terancam",
            f"{format_rupiah(summary['churn_risk_revenue'])}/bln",
            "yellow",
            "churn_shield",
        )
    with s3:
        ucnt = summary["unpaid_vendors_count"]
        render_kpi_card(
            "Tagihan Vendor Belum Lunas",
            f"{ucnt} Tagihan",
            "Seluruh tagihan vendor",
            format_rupiah(summary["unpaid_vendors_total"]),
            "yellow" if ucnt else "green",
            "receipt",
        )
    with s4:
        render_kpi_card(
            "BEP Biaya Rata-rata",
            f"{summary['bep_opex_6m']} Website / Bln",
            "Maks. 6 bulan terakhir",
            f"Biaya {format_rupiah(summary['opex_routine_6m'])}",
            "neutral",
            "gauge",
        )

    left, right = st.columns([1.55, 1.0], gap="medium")
    with left:
        render_section_head("Transaksi", "Pemasukan vs Pengeluaran Bulanan")
        st.altair_chart(build_monthly_bars_chart(summary["monthly_bars"], dark_mode), width="stretch")
    with right:
        render_section_head("", "Prioritas pelanggan aktif")
        render_priority_list(summary["priorities"])


def render_bep_tab(data: dict, isp_cost: int, hosting_price: int, forecast_months: int, dark_mode: bool) -> None:
    kpis = data["kpis"]
    bep = data["bep"]
    summary = data["summary"]
    meta = data["meta"]

    render_section_head("Bagian 01", "Analisis Titik Impas (Break-Even Point / BEP)")
    left, right = st.columns([0.92, 1.08], gap="medium")

    with left:
        is_above_bep = kpis["vs_bep"] >= 0
        is_above_total = kpis["active_websites"] >= bep["bep_total_expense"]
        max_bench = max(kpis["active_websites"], bep["bep_total_expense"], kpis["bep_isp_ceil"], 1)
        active_pct = min(100, round((kpis["active_websites"] / max_bench) * 100))
        bep_marker = min(96, max(4, round((kpis["bep_isp_ceil"] / max_bench) * 100)))
        badge_txt = f"+{kpis['vs_bep']} Web di Atas BEP" if is_above_bep else f"Kurang {abs(kpis['vs_bep'])} Web"
        foot_txt = "Melampaui BEP Total Pengeluaran" if is_above_total else f"BEP Total: {bep['bep_total_expense']} web/bln"

        render_html(f"""
        <div class="bep-calc-card {'bep-calc-card--warn' if not is_above_bep else ''}">
            <div class="bep-calc-head">
                <div>
                    <span class="section-eyebrow">Ringkasan BEP</span>
                    <span class="calculation-title">Ringkasan Perhitungan BEP</span>
                </div>
                <span class="pill pill--{'green' if is_above_bep else 'red'}">{esc(badge_txt)}</span>
            </div>
            <div class="bep-progress-box">
                <div class="bep-progress-top">
                    <span>Posisi Saat Ini: <strong>{kpis['active_websites']} website aktif</strong></span>
                    <span class="bep-progress-target">BEP ISP: <b>{kpis['bep_isp_ceil']} web</b></span>
                </div>
                <div class="bep-progress-track">
                    <div class="bep-progress-fill {'is-ok' if is_above_bep else 'is-warn'}" style="width:{active_pct}%"></div>
                    <span class="bep-progress-marker" style="left:{bep_marker}%"></span>
                </div>
                <div class="bep-progress-foot">
                    <span>0 web</span>
                    <span>{esc(foot_txt)}</span>
                </div>
            </div>
        </div>
        """)

        p1, p2 = st.columns(2)
        with p1:
            st.number_input(
                "Biaya Internet & Dedicated IP (Rp / bulan)",
                min_value=0,
                step=2500,
                key="isp_cost",
            )
        with p2:
            st.number_input(
                "Harga Hosting / Website (Rp / website)",
                min_value=1000,
                step=5000,
                key="hosting_price",
            )

        last_actual = next((r["month"] for r in reversed(bep["table"]) if r["period"] != "Forecast"), meta["end_month"])
        box_cls = "bep-success" if is_above_bep else "bep-warning-box"
        box_title = f"Status {last_actual}: Sudah melewati BEP" if is_above_bep else f"Status {last_actual}: Belum mencapai BEP ISP"
        box_body = (
            f"Dengan {kpis['active_websites']} website aktif, pendapatan hosting sudah melampaui BEP ISP ({kpis['bep_isp_ceil']} web)."
            if is_above_bep
            else f"Dengan {kpis['active_websites']} website aktif, masih butuh {abs(kpis['vs_bep'])} website lagi untuk mencapai BEP ISP ({kpis['bep_isp_ceil']} web)."
        )

        render_html(f"""
        <div class="bep-metric-rows">
            <div class="bep-metric-row">
                <span><i class="bep-dot bep-dot--pine"></i>Titik Impas Minimal ISP/IP</span>
                <div>{kpis['bep_isp_exact']} → <strong>{kpis['bep_isp_ceil']} website</strong></div>
            </div>
            <div class="bep-metric-row">
                <span><i class="bep-dot bep-dot--marigold"></i>BEP Rata-rata Total Pengeluaran</span>
                <div><strong>{bep['bep_total_expense']} website</strong> / bulan</div>
            </div>
            <div class="bep-metric-row">
                <span><i class="bep-dot bep-dot--dark"></i>BEP Biaya Rata-rata (maks. 6 bulan)</span>
                <div><strong>{bep['bep_opex_6m']} website</strong> / bulan</div>
            </div>
        </div>
        <div class="{box_cls}">
            <strong>{esc(box_title)}</strong>
            <p>{esc(box_body)}</p>
        </div>
        """)

    with right:
        render_section_head("", "Grafik Titik Impas: ISP/IP vs Biaya Rata-rata")
        st.altair_chart(
            build_bep_chart(isp_cost, hosting_price, kpis["bep_isp_ceil"], bep["bep_opex_6m"], summary["opex_routine_6m"], dark_mode),
            width="stretch",
        )

    st.divider()
    render_section_head("Perbandingan aktual", "Pemasukan vs Pengeluaran Bulanan")
    st.altair_chart(build_monthly_bars_chart(summary["monthly_bars"], dark_mode), width="stretch")

    st.divider()
    hdr_left, hdr_right = st.columns([3, 1.3], vertical_alignment="bottom")
    with hdr_left:
        render_section_head("Output model", "Tabel Perbandingan Sejajar: Aktual vs Prediksi")
    with hdr_right:
        report_bytes = build_report_bytes(data, isp_cost, hosting_price, forecast_months)
        st.download_button(
            "Download Laporan Lengkap (.xlsx)",
            data=report_bytes,
            file_name="Laporan_Interaktif_YusufTech.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            width="stretch",
        )

    st.caption("Hybrid menggunakan tren pemasukan dikurangi rata-rata biaya hingga enam bulan terakhir. Hasil historis adalah kecocokan model pada data latih.")
    if bep["metrics"]["test_r2"] is not None and bep["metrics"]["test_r2"] < 0:
        render_html('<div class="diagnostic-warning">R² uji negatif. Galat kuadrat model lebih besar daripada memakai rata-rata laba periode uji.</div>')

    headers = [
        ("Bulan", ""),
        ("Periode", ""),
        ("Aktual Income", "align-right"),
        ("Prediksi Income", "align-right"),
        ("Aktual Expense", "align-right"),
        ("Aktual Net Profit", "align-right"),
        ("Prediksi Hybrid", "align-right"),
        ("Status", ""),
    ]
    rows_html = []
    for row in bep["table"]:
        is_fc = row["period"] == "Forecast"
        act_inc = format_rupiah(row["actual_income"]) if row["actual_income"] is not None else "—"
        act_exp = format_rupiah(row["actual_expense"]) if row["actual_expense"] is not None else "—"
        act_net_val = row["actual_net"]
        act_net = format_rupiah(act_net_val) if act_net_val is not None else "—"
        net_cls = "align-right text-red" if (act_net_val is not None and act_net_val < 0) else "align-right text-green"
        rows_html.append(
            f'<tr class="{"forecast-row" if is_fc else ""}">'
            f"<td>{esc(row['month'])}</td>"
            f"<td>{esc(row['period'])}</td>"
            f'<td class="align-right">{esc(act_inc)}</td>'
            f'<td class="align-right">{esc(format_rupiah(row["pred_income"]))}</td>'
            f'<td class="align-right">{esc(act_exp)}</td>'
            f'<td class="{net_cls}">{esc(act_net)}</td>'
            f'<td class="align-right">{esc(format_rupiah(row["pred_hybrid"]))}</td>'
            f'<td><span class="pill pill--{esc(row["tone"])}">{esc(row["status"])}</span></td>'
            f"</tr>"
        )
    render_styled_table(headers, rows_html)


def render_risk_tab(data: dict, dark_mode: bool) -> None:
    risk = data["risk"]
    meta = data["meta"]
    rk = risk["kpis"]

    master_note = (
        " Status aktif mengikuti data master bila tersedia."
        if meta["has_master"]
        else " Aktif bila ada tagihan dalam 60 hari terakhir."
    )
    st.caption(
        "Skor 0–100 untuk prioritas tindak lanjut. Skor telat memakai persentase tagihan terlambat dengan hasil diketahui "
        "dan menjadi 100 bila ada tunggakan. Skor churn memakai jarak sejak tagihan terakhir dibagi 60 hari, "
        f"maksimum 100. Tanpa riwayat, skor awal 0. Skor ini bukan probabilitas terkalibrasi.{master_note}"
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        oc = len(risk["overdue_alerts"])
        render_kpi_card(
            "Lewat Jatuh Tempo",
            f"{oc} Pelanggan",
            f"Cutoff: {meta['cutoff_date']}",
            "Perlu Tagih" if oc > 0 else "Tidak ada tunggakan",
            "red" if oc > 0 else "green",
            "alert_tri",
        )
    with k2:
        hlp = rk["hist_late_pct"]
        badge = "Belum ada riwayat" if hlp is None else f"{str(hlp).replace('.', ',')}% historis telat"
        render_kpi_card(
            "Risiko Telat Bayar",
            f"{rk['late_risk_count']} / {rk['active_clients']} Aktif",
            "Skor ≥ 55",
            badge,
            "yellow" if rk["late_risk_count"] > 0 else "green",
            "clock",
        )
    with k3:
        render_kpi_card(
            "Skor Churn ≥ 55",
            f"{rk['churn_risk_count']} Pelanggan",
            "Potensi pendapatan terancam",
            f"{format_rupiah(rk['churn_risk_revenue'])}/bln",
            "red" if rk["churn_risk_count"] > 0 else "green",
            "user_x",
        )
    with k4:
        render_kpi_card(
            "Status Pelanggan",
            f"{rk['active_clients']} Aktif",
            "Total basis pelanggan",
            f"{rk['inactive_clients']} Non-Aktif",
            "neutral",
            "users",
        )

    render_section_head("", "Tagihan yang Sudah Melewati Jatuh Tempo")
    render_overdue_cards(risk["overdue_alerts"])

    st.divider()
    render_section_head("Visual risiko", "Matriks Risiko Pelanggan Aktif")
    seg_options = ["Semua"] + [s["label"] for s in SEGMENTS]
    seg_counts = {"Semua": len(risk["matrix"])}
    for s in SEGMENTS:
        seg_counts[s["label"]] = sum(1 for pt in risk["matrix"] if get_segment(pt["segment"])["label"] == s["label"])

    ctl_left, ctl_right = st.columns([2.2, 1], vertical_alignment="center")
    with ctl_left:
        seg_choice = st.segmented_control(
            "Filter Segmen",
            options=seg_options,
            format_func=lambda opt: f"{opt} ({seg_counts[opt]})",
            key="risk_segment_filter",
            label_visibility="collapsed",
        )
        if seg_choice is None:
            seg_choice = "Semua"
    with ctl_right:
        show_labels = st.toggle("Tampilkan nama klien", key="risk_show_labels")

    filtered_matrix = (
        risk["matrix"]
        if seg_choice == "Semua"
        else [pt for pt in risk["matrix"] if get_segment(pt["segment"])["label"] == seg_choice]
    )

    st.altair_chart(build_risk_matrix_chart(filtered_matrix, show_labels=show_labels, dark_mode=dark_mode), width="stretch")
    st.caption(
        "Besar titik mencerminkan jumlah website aktif per klien. Garis putus-putus merah menandai ambang risiko 55. "
        "Gunakan scroll/drag pada grafik untuk zoom & geser."
    )
    render_matrix_insights(filtered_matrix)

    st.divider()
    ins_left, ins_right = st.columns([1.05, 0.95], gap="medium")
    with ins_left:
        r_hdr, r_tog = st.columns([1.4, 1], vertical_alignment="bottom")
        with r_tog:
            rank_choice = st.segmented_control(
                "Metrik Peringkat",
                options=["Skor Telat", "Churn"],
                key="risk_rank_metric",
                label_visibility="collapsed",
            ) or "Skor Telat"
        is_late = rank_choice == "Skor Telat"
        with r_hdr:
            render_section_head("Peringkat pelanggan", "Skor Telat Bayar" if is_late else "Skor Churn Pelanggan")

        ranked = sorted(risk["customers"], key=lambda c: c["late"] if is_late else c["churn"], reverse=True)[:5]
        rank_rows = []
        for c in ranked:
            val = c["late"] if is_late else c["churn"]
            tone = "red" if val >= 55 else ("yellow" if val >= 30 else "green")
            rank_rows.append((c["name"], val, str(val), tone))
        render_ranking_bars(rank_rows)

    with ins_right:
        render_section_head("Ketepatan invoice", "Distribusi Hari Keterlambatan")
        st.altair_chart(build_delay_histogram_chart(risk["delay_distribution"], dark_mode), width="stretch")

    st.divider()
    tbl_hdr, tbl_filt = st.columns([1.5, 1], vertical_alignment="bottom")
    with tbl_hdr:
        render_section_head("Jadwal & rekomendasi", "Daftar Risiko Pelanggan")
    with tbl_filt:
        tbl_choice = st.segmented_control(
            "Filter Risiko",
            options=["Semua", "Risiko Tinggi", "Sedang / Rendah"],
            key="risk_table_filter",
            label_visibility="collapsed",
        ) or "Semua"

    filtered_custs = [
        c for c in risk["customers"]
        if tbl_choice == "Semua"
        or (tbl_choice == "Risiko Tinggi" and c["level"] == "Tinggi")
        or (tbl_choice == "Sedang / Rendah" and c["level"] != "Tinggi")
    ]
    cust_headers = [
        ("Pelanggan", ""),
        ("Status tagihan", ""),
        ("Total tagihan", "align-right"),
        ("Risiko telat", "align-right"),
        ("Risiko churn", "align-right"),
        ("Level", ""),
    ]
    cust_rows = []
    for c in filtered_custs:
        due_cls = "text-red" if c["tone"] == "red" else ""
        cust_rows.append(
            f"<tr>"
            f"<td><strong>{esc(c['name'])}</strong></td>"
            f'<td class="{due_cls}">{esc(c["due"])}</td>'
            f'<td class="align-right">{esc(format_rupiah(c["amount"]))}</td>'
            f'<td class="align-right">{c["late"]}</td>'
            f'<td class="align-right">{c["churn"]}</td>'
            f'<td><span class="pill pill--{esc(c["tone"])}">{esc(c["level"])}</span></td>'
            f"</tr>"
        )
    render_styled_table(cust_headers, cust_rows)


def _sync_pair(canonical_key: str, source_key: str, target_key: str, clamp_target_max: int | None = None, mark_domains_user: bool = False) -> None:
    val = int(st.session_state[source_key])
    st.session_state[canonical_key] = val
    st.session_state[target_key] = min(clamp_target_max, val) if clamp_target_max is not None else val
    if mark_domains_user:
        st.session_state["sim_domains_user_set"] = True


def _on_domain_price_change() -> None:
    new_price = int(st.session_state["w_dom_price"])
    st.session_state["sim_domain_price"] = new_price
    if (
        not st.session_state.get("sim_domains_user_set", False)
        and st.session_state.get("sim_base_domains", 0) == 0
        and new_price > 0
        and new_price != st.session_state.get("sim_base_domain_price", 0)
    ):
        st.session_state["sim_domains"] = 1
        st.session_state["w_dom_num"] = 1
        st.session_state["w_dom_slider"] = 1


def render_target_tab(data: dict, isp_cost: int, hosting_price: int, forecast_months: int, dark_mode: bool) -> None:
    sim = data["simulation"]
    bep = data["bep"]
    metrics = bep["metrics"]
    table = bep["table"]

    # Initialize or sync widget state when dataset/filters reset sim overrides
    if st.session_state.get("sim_websites") is None:
        st.session_state["sim_websites"] = int(sim["websites"])
        st.session_state["w_web_num"] = int(sim["websites"])
        st.session_state["w_web_slider"] = min(100, int(sim["websites"]))
    if st.session_state.get("sim_domains") is None:
        st.session_state["sim_domains"] = int(sim["domains"])
        st.session_state["w_dom_num"] = int(sim["domains"])
        st.session_state["w_dom_slider"] = min(30, int(sim["domains"]))
    if st.session_state.get("sim_domain_price") is None:
        st.session_state["sim_domain_price"] = int(sim["domain_price"])
        st.session_state["w_dom_price"] = int(sim["domain_price"])

    st.session_state["sim_base_domains"] = int(sim["domains"])
    st.session_state["sim_base_domain_price"] = int(sim["domain_price"])

    if "w_web_num" not in st.session_state:
        st.session_state["w_web_num"] = int(st.session_state["sim_websites"])
    if "w_web_slider" not in st.session_state:
        st.session_state["w_web_slider"] = min(100, int(st.session_state["sim_websites"]))
    if "w_dom_num" not in st.session_state:
        st.session_state["w_dom_num"] = int(st.session_state["sim_domains"])
    if "w_dom_slider" not in st.session_state:
        st.session_state["w_dom_slider"] = min(30, int(st.session_state["sim_domains"]))
    if "w_dom_price" not in st.session_state:
        st.session_state["w_dom_price"] = int(st.session_state["sim_domain_price"])
    if "w_fc_num" not in st.session_state:
        st.session_state["w_fc_num"] = int(forecast_months)
    if "w_fc_slider" not in st.session_state:
        st.session_state["w_fc_slider"] = int(forecast_months)

    render_section_head("Bagian 01", "Simulasi target bulanan")
    st.caption(
        "Atur target website aktif dan transaksi domain lewat slider atau ketik angkanya langsung "
        "untuk melihat dampak profit dan proyeksinya."
    )

    dp_col, info_col = st.columns([1, 2.2], vertical_alignment="center")
    with dp_col:
        st.number_input(
            "Harga per domain (Rp / transaksi)",
            min_value=0,
            step=1000,
            key="w_dom_price",
            on_change=_on_domain_price_change,
        )

    websites = int(st.session_state["sim_websites"])
    domains = int(st.session_state["sim_domains"])
    price = int(st.session_state["sim_domain_price"])
    other = int(sim["other_cost"])

    if domains == 0:
        domain_note = (
            "Ubah harga untuk menyimulasikan 1 transaksi domain per bulan, atau atur jumlahnya di Parameter 02."
            if not st.session_state.get("sim_domains_user_set", False)
            else "Jumlah transaksi domain 0. Naikkan jumlah di Parameter 02 agar harga memengaruhi laba."
        )
    elif price == 0:
        domain_note = "Masukkan harga per domain untuk menghitung pemasukan domain."
    else:
        domain_note = f"Pemasukan domain dari {domains} transaksi × {format_rupiah(price)} = {format_rupiah(domains * price)}/bulan."

    with info_col:
        st.caption(
            f"Hosting {format_rupiah(hosting_price)}/web · ISP {format_rupiah(isp_cost)}/bulan · "
            f"biaya lain tetap {format_rupiah(other)}/bulan, termasuk biaya domain.\n\n{domain_note}"
        )

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        render_section_head("Parameter 01", "Target Website Aktif / Bulan")
        st.number_input(
            "Target total website aktif",
            min_value=0,
            max_value=10000,
            step=1,
            key="w_web_num",
            on_change=_sync_pair,
            args=("sim_websites", "w_web_num", "w_web_slider", 100, False),
        )
        st.slider(
            "Slider website aktif",
            min_value=0,
            max_value=100,
            step=1,
            key="w_web_slider",
            label_visibility="collapsed",
            on_change=_sync_pair,
            args=("sim_websites", "w_web_slider", "w_web_num", None, False),
        )
    with c2:
        render_section_head("Parameter 02", "Penjualan / Renewal Domain")
        st.number_input(
            "Estimasi transaksi domain / bulan",
            min_value=0,
            max_value=10000,
            step=1,
            key="w_dom_num",
            on_change=_sync_pair,
            args=("sim_domains", "w_dom_num", "w_dom_slider", 30, True),
        )
        st.slider(
            "Slider transaksi domain",
            min_value=0,
            max_value=30,
            step=1,
            key="w_dom_slider",
            label_visibility="collapsed",
            on_change=_sync_pair,
            args=("sim_domains", "w_dom_slider", "w_dom_num", None, True),
        )
    with c3:
        render_section_head("Parameter 03", "Pengaturan Proyeksi")
        st.number_input(
            "Proyeksi ke depan (bulan)",
            min_value=1,
            max_value=12,
            step=1,
            key="w_fc_num",
            on_change=_sync_pair,
            args=("forecast_months", "w_fc_num", "w_fc_slider", 12, False),
        )
        st.slider(
            "Slider horizon proyeksi",
            min_value=1,
            max_value=12,
            step=1,
            key="w_fc_slider",
            label_visibility="collapsed",
            on_change=_sync_pair,
            args=("forecast_months", "w_fc_slider", "w_fc_num", None, False),
        )

    sim_res = simulate_target_profit(websites, domains, isp_cost, hosting_price, price, other)
    est_monthly = sim_res["estimated_net_profit"]
    base_monthly = sim["websites"] * hosting_price + sim["domains"] * sim["domain_price"] - isp_cost - other
    delta_monthly = est_monthly - base_monthly
    delta_cum = delta_monthly * forecast_months
    direction = "Naik" if delta_monthly > 0 else ("Turun" if delta_monthly < 0 else "Tetap")
    dir_tone = "red" if delta_monthly < 0 else ("green" if delta_monthly > 0 else "neutral")

    with c4:
        render_html(f"""
        <div class="sim-kpi-box">
            <span class="kpi-label">Estimasi Net Profit Bulanan</span>
            <strong class="sim-val">{esc(format_rupiah(est_monthly))}</strong>
            <span class="pill pill--{esc(sim_res['tone'])}">{esc(sim_res['status'])}</span>
            <p>{esc(sim_res['formula_note'])}</p>
        </div>
        """)

    st.divider()
    future = [r for r in table if r["period"] == "Forecast"]
    p_left, p_right = st.columns([3, 1], vertical_alignment="center")
    with p_left:
        render_section_head("Grafik proyeksi simulasi", f"Prediksi Akumulasi Profit {forecast_months} Bulan ke Depan")
    with p_right:
        render_html(f'<div style="text-align:right;"><span class="pill pill--{esc(dir_tone)}">Klasifikasi: {esc(direction)}</span></div>')

    st.altair_chart(
        build_simulation_projection_chart(est_monthly, base_monthly, [r["month"] for r in future], dark_mode),
        width="stretch",
    )
    summary_msg = (
        f"Selisih terhadap skenario awal ({sim['websites']} website, {sim['domains']} domain) "
        f"sebesar {format_rupiah(delta_monthly, True)}/bulan atau {format_rupiah(delta_cum, True)} dalam {forecast_months} bulan."
    )
    render_html(f"""
    <div class="context-strip {'context-strip--red' if delta_monthly < 0 else ''}">
        <div><strong>Klasifikasi Simulasi ({esc(direction)}):</strong> {esc(summary_msg)}</div>
    </div>
    """)

    st.divider()
    change = future[-1]["pred_hybrid"] - future[0]["pred_hybrid"] if len(future) > 1 else 0
    trend = "Satu bulan" if len(future) == 1 else ("Naik" if change > 0 else ("Turun" if change < 0 else "Tetap"))
    v_left, v_right = st.columns([3, 1], vertical_alignment="center")
    with v_left:
        render_section_head("Bagian 02", "Pemeriksaan Ketepatan Model & Kurva Prediksi")
    with v_right:
        render_html(f'<div style="text-align:right;"><span class="pill pill--{"red" if change < 0 else "neutral"}">Tren profit · {esc(trend)}</span></div>')

    st.caption("Grafik ini mengikuti riwayat transaksi. Target di atas hanya memengaruhi simulasi.")

    fmt_score = lambda v: "—" if v is None else f"{v:.3f}".replace(".", ",")
    with st.expander("Evaluasi profit bulanan", expanded=True):
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("R² latih", fmt_score(metrics["r2"]))
        m2.metric("R² uji", fmt_score(metrics["test_r2"]))
        m3.metric("MAE uji", "—" if metrics["mae"] is None else format_rupiah(metrics["mae"]))
        m4.metric("RMSE uji", "—" if metrics["rmse"] is None else format_rupiah(metrics["rmse"]))
        m5.metric("Periode uji", f"{metrics['test_months']} bulan")
        st.caption("Setiap prediksi uji memakai data sebelum bulan yang diuji. Tanda — berarti data belum cukup atau variasi laba nol.")

    if metrics["test_r2"] is not None and metrics["test_r2"] < 0:
        render_html('<div class="diagnostic-warning">R² uji negatif. Model kurang akurat pada periode uji. Gunakan proyeksi dengan hati-hati.</div>')

    st.altair_chart(build_prediction_validation_chart(table, dark_mode), width="stretch")
    if future:
        st.caption(
            f"Proyeksi {future[0]['month']} hingga {future[-1]['month']} memakai tren pemasukan dan rata-rata biaya hingga enam bulan terakhir."
        )


def render_data_tab(data: dict, dark_mode: bool) -> None:
    d = data["data"]
    segments = d["segments"]
    total_income = sum(seg["amount"] for seg in segments)

    left, right = st.columns(2, gap="medium")
    with left:
        render_section_head("Segmentasi", "Proporsi Pemasukan per Segmen Pelanggan")
        c_chart, c_leg = st.columns([1, 1.05], vertical_alignment="center")
        with c_chart:
            st.altair_chart(build_segment_donut_chart(segments, dark_mode), width="stretch")
        with c_leg:
            rows = []
            for seg in segments:
                col = get_segment(seg["label"])["color"]
                rows.append(f"""
                <div class="donut-legend-row">
                    <span class="donut-legend-left"><i class="dot" style="background:{esc(col)}"></i>{esc(seg['label'])}</span>
                    <span class="donut-legend-right"><small>{esc(format_compact_rp(seg['amount']))}</small><strong>{seg['pct']}%</strong></span>
                </div>
                """)
            render_html(
                f'<div style="margin-bottom:8px;font-size:12px;color:var(--muted);">Total Income: <strong style="color:var(--text);">{esc(format_compact_rp(total_income))}</strong> ({len(segments)} segmen)</div>'
                f'<div class="donut-legend-list">{"".join(rows)}</div>'
            )

    with right:
        render_section_head("Kontribusi omzet", "Top Pelanggan Berdasarkan Pemasukan")
        top_rows = []
        for cust in d["top_customers"]:
            amt = cust["amount"]
            val_txt = f"{amt / 1_000_000:.1f}".replace(".", ",") + " jt" if amt >= 1_000_000 else f"{round(amt / 1_000)} rb"
            top_rows.append((cust["name"], cust["pct"], val_txt, ""))
        render_ranking_bars(top_rows)

    st.divider()
    render_section_head("Transaksi", "15 Transaksi Terakhir")
    tx_headers = [
        ("Tanggal", ""),
        ("Nama", ""),
        ("Kategori", ""),
        ("Jenis", ""),
        ("Nominal", "align-right"),
    ]
    tx_rows = []
    for item in d["income_rows"]:
        amt_cls = "align-right text-red" if item["tone"] == "red" else "align-right text-green"
        tx_rows.append(
            f"<tr>"
            f"<td>{esc(item['date'])}</td>"
            f"<td><strong>{esc(item['name'])}</strong></td>"
            f"<td>{esc(item['category'])}</td>"
            f'<td><span class="pill pill--{esc(item["tone"])}">{esc(item["type"])}</span></td>'
            f'<td class="{amt_cls}"><strong>{esc(format_rupiah(item["amount"], True))}</strong></td>'
            f"</tr>"
        )
    render_styled_table(tx_headers, tx_rows)

    if d.get("expense_rows"):
        with st.expander("10 Pengeluaran Terakhir", expanded=False):
            exp_headers = [
                ("Tanggal", ""),
                ("Vendor", ""),
                ("Keterangan", ""),
                ("Status", ""),
                ("Nominal", "align-right"),
            ]
            exp_rows = []
            for item in d["expense_rows"]:
                exp_rows.append(
                    f"<tr>"
                    f"<td>{esc(item['date'])}</td>"
                    f"<td><strong>{esc(item['vendor'])}</strong></td>"
                    f"<td>{esc(item['note'])}</td>"
                    f'<td><span class="pill pill--{esc(item["tone"])}">{esc(item["status"])}</span></td>'
                    f'<td class="align-right"><strong>{esc(format_rupiah(item["amount"]))}</strong></td>'
                    f"</tr>"
                )
            render_styled_table(exp_headers, exp_rows)
