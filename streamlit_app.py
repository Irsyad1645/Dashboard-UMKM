"""YusufTech Cloud — Financial & Risk Analytics Suite (Streamlit Edition)."""
from __future__ import annotations

import hashlib

import streamlit as st

from streamlit_components.state import (
    TABS,
    build_params_from_state,
    compute_payload,
    get_template_bytes,
    init_session_state,
    reset_simulation_overrides,
    resolve_active_dataframe,
    validate_and_parse_upload,
)
from streamlit_components.styles import esc, inject_styles, render_html
from streamlit_components.tabs import (
    render_bep_tab,
    render_data_tab,
    render_risk_tab,
    render_summary_tab,
    render_target_tab,
    show_owner_guide,
)

st.set_page_config(
    page_title="YusufTech Cloud — Financial & Risk Suite",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()

with st.sidebar:
    render_html("""
    <div class="brand-lockup">
        <div class="brand-mark">YT</div>
        <div>
            <div class="brand-name">YusufTech Cloud</div>
            <div class="brand-meta">Financial &amp; Risk Suite</div>
        </div>
    </div>
    """)

    dark_mode = st.toggle("Mode Gelap", key="dark_mode")

    with st.expander("Sumber Data", expanded=True, icon=":material/database:"):
        st.download_button(
            "Download Template Excel",
            data=get_template_bytes(),
            file_name="Template_Transaksi_YusufTech.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            width="stretch",
        )

        uploaded = st.file_uploader(
            "Upload File Transaksi (.xlsx / .csv)",
            type=["xlsx", "csv"],
            help="Maksimum 10 MB. Gunakan template resmi atau CSV dengan kolom Date & Amount.",
        )
        if uploaded is not None:
            raw = uploaded.getvalue()
            sig = f"{uploaded.name}:{len(raw)}:{hashlib.sha256(raw).hexdigest()}"
            if st.session_state.get("upload_signature") != sig:
                try:
                    parsed_df = validate_and_parse_upload(raw, uploaded.name)
                    st.session_state["uploaded_df"] = parsed_df
                    st.session_state["uploaded_name"] = uploaded.name
                    st.session_state["upload_signature"] = sig
                    st.session_state["use_default_dataset"] = False
                    st.session_state["upload_error"] = None
                    reset_simulation_overrides()
                    st.toast(f"File {uploaded.name} berhasil dimuat ({len(parsed_df)} baris).", icon="✅")
                except Exception as exc:
                    st.session_state["upload_error"] = str(exc)
        elif st.session_state.get("uploaded_df") is not None:
            st.session_state["uploaded_df"] = None
            st.session_state["uploaded_name"] = None
            st.session_state["upload_signature"] = None
            st.session_state["upload_error"] = None
            reset_simulation_overrides()

        if st.session_state.get("upload_error"):
            st.error(st.session_state["upload_error"])

        st.checkbox(
            "Gunakan Dataset Utama",
            key="use_default_dataset",
            on_change=reset_simulation_overrides,
        )
        st.checkbox(
            "Sertakan bulan berjalan",
            key="include_open_month",
            on_change=reset_simulation_overrides,
        )
        st.checkbox(
            "Keuangan hanya lunas",
            key="paid_only",
            on_change=reset_simulation_overrides,
        )

    active_name_preview = (
        st.session_state["uploaded_name"]
        if (not st.session_state.get("use_default_dataset", True) and st.session_state.get("uploaded_name"))
        else ("Belum ada file diunggah" if not st.session_state.get("use_default_dataset", True) else "Data_Transaksi_YusufTech_300_Updated.xlsx")
    )
    render_html(f"""
    <div class="sidebar-foot">
        <span>Dataset aktif</span>
        <strong>{esc(active_name_preview)}</strong>
    </div>
    """)

inject_styles(dark_mode=dark_mode)

top_left, top_right = st.columns([18, 1], vertical_alignment="center")
with top_right:
    if st.button("?", key="owner_guide_btn", help="Panduan Owner"):
        show_owner_guide()

params = build_params_from_state()

try:
    df, source_name = resolve_active_dataframe()
    payload = compute_payload(df, source_name, params)
except ValueError as exc:
    with top_left:
        render_html('<div class="dataset-scope"><span>Menunggu sumber data transaksi</span></div>')
    st.info(str(exc))
    st.stop()
except Exception as exc:
    with top_left:
        render_html('<div class="dataset-scope"><span>Gagal memuat data transaksi</span></div>')
    st.error(f"Data gagal dimuat: {exc}")
    st.stop()

meta = payload["meta"]
scope_label = "Lunas saja" if meta["paid_only"] else "Semua status"
dummy_badge = f"<strong>Termasuk {meta['dummy_rows']} transaksi dummy</strong>" if meta["dummy_rows"] > 0 else ""

with top_left:
    render_html(f"""
    <div class="dataset-scope">
        <span>{esc(meta['start_month'])} s.d. {esc(meta['cutoff_date'])} · {meta['included_rows']} dari {meta['total_rows']} transaksi · {esc(scope_label)}</span>
        {dummy_badge}
    </div>
    """)

tab_objs = st.tabs([t["label"] for t in TABS])

with tab_objs[0]:
    render_summary_tab(payload, params.isp_cost, params.hosting_price, params.forecast_months, dark_mode)

with tab_objs[1]:
    render_bep_tab(payload, params.isp_cost, params.hosting_price, params.forecast_months, dark_mode)

with tab_objs[2]:
    render_risk_tab(payload, dark_mode)

with tab_objs[3]:
    render_target_tab(payload, params.isp_cost, params.hosting_price, params.forecast_months, dark_mode)

with tab_objs[4]:
    render_data_tab(payload, dark_mode)
