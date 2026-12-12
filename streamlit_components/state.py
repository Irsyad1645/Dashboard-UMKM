"""Adapter between backend analytics/data modules and Streamlit UI state."""
from __future__ import annotations

import io
import sys
from dataclasses import dataclass
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from data_service import (  # noqa: E402
    build_ready_template_excel,
    compute_dashboard_from_df,
    parse_uploaded_file,
)
from report_builder import build_interactive_report_excel  # noqa: E402

DEFAULT_DATASET = BACKEND_DIR / "Data_Transaksi_YusufTech_300_Updated.xlsx"
MAX_UPLOAD = 10 * 1024 * 1024
MAX_EXPANDED = 64 * 1024 * 1024

SEGMENTS = [
    {"label": "PT", "color": "#0BDA51"},
    {"label": "Perorangan", "color": "#FF9933"},
    {"label": "Lainnya", "color": "#C0022F"},
]

TABS = [
    {
        "id": "summary",
        "label": "Ringkasan Eksekutif",
        "description": "Status kesehatan bisnis, posisi BEP, dan prioritas tindakan hari ini.",
    },
    {
        "id": "bep",
        "label": "BEP & Proyeksi Profit",
        "description": "Cek minimal website aktif agar impas dan prediksi profit 1–12 bulan ke depan.",
    },
    {
        "id": "risk",
        "label": "Jatuh Tempo & Churn",
        "description": "Pantau klien lewat jatuh tempo, risiko telat bayar, dan berhenti langganan.",
    },
    {
        "id": "target",
        "label": "Simulasi Target & Validasi",
        "description": "Geser target website dan penjualan domain untuk melihat estimasi untung bulanan.",
    },
    {
        "id": "data",
        "label": "Data Pemasukan & Pengeluaran",
        "description": "Lihat segmen pelanggan, kontributor omzet, tagihan vendor, dan transaksi lengkap.",
    },
]


@dataclass
class DashboardParams:
    use_default_dataset: bool = True
    isp_cost: int = 277500
    hosting_price: int = 35000
    forecast_months: int = 6
    exclude_open_month: bool = True
    paid_only: bool = False
    target_websites: int | None = None
    target_domains: int | None = None
    domain_price: int | None = None


def get_segment(value: object) -> dict[str, str]:
    key = str(value or "").strip().lower()
    for seg in SEGMENTS:
        if seg["label"].lower() == key:
            return seg
    return SEGMENTS[-1]


def format_rupiah(value: float | int, with_sign: bool = False) -> str:
    rounded = round(float(value))
    abs_str = f"{abs(rounded):,}".replace(",", ".")
    if with_sign:
        return f"−Rp {abs_str}" if rounded < 0 else f"+Rp {abs_str}"
    return f"−Rp {abs_str}" if rounded < 0 else f"Rp {abs_str}"


def format_compact_rp(amount: float | int) -> str:
    if abs(amount) >= 1_000_000:
        val = f"{amount / 1_000_000:.1f}".replace(".", ",")
        return f"Rp {val} jt"
    return format_rupiah(amount)


@st.cache_data(show_spinner=False)
def _parse_default_dataset(path_str: str, modified_ns: int) -> pd.DataFrame:
    path = Path(path_str)
    return parse_uploaded_file(path.read_bytes(), path.name)


@st.cache_data(show_spinner=False)
def get_template_bytes() -> bytes:
    return build_ready_template_excel().getvalue()


def validate_and_parse_upload(raw: bytes, filename: str) -> pd.DataFrame:
    name = Path(filename or "").name
    if not name.lower().endswith((".xlsx", ".csv")):
        raise ValueError("Format file harus .xlsx atau .csv.")
    if len(raw) > MAX_UPLOAD:
        raise ValueError("Ukuran maksimum 10 MB.")
    if name.lower().endswith(".xlsx"):
        try:
            with ZipFile(io.BytesIO(raw)) as archive:
                if sum(part.file_size for part in archive.infolist()) > MAX_EXPANDED:
                    raise ValueError("Isi workbook terlalu besar.")
        except BadZipFile as exc:
            raise ValueError("File Excel tidak valid atau rusak.") from exc
    return parse_uploaded_file(raw, name)


def resolve_active_dataframe() -> tuple[pd.DataFrame, str]:
    use_default = st.session_state.get("use_default_dataset", True)
    uploaded_df = st.session_state.get("uploaded_df")
    uploaded_name = st.session_state.get("uploaded_name")

    if not use_default:
        if uploaded_df is not None and uploaded_name:
            return uploaded_df, uploaded_name
        raise ValueError("Belum ada file transaksi yang diunggah. Upload file .xlsx atau .csv di sidebar, atau centang kembali Gunakan Dataset Utama.")

    if not DEFAULT_DATASET.exists():
        raise FileNotFoundError("File dataset utama tidak ditemukan.")
    df = _parse_default_dataset(str(DEFAULT_DATASET), DEFAULT_DATASET.stat().st_mtime_ns)
    return df, DEFAULT_DATASET.name


def init_session_state() -> None:
    defaults = {
        "dark_mode": False,
        "use_default_dataset": True,
        "uploaded_df": None,
        "uploaded_name": None,
        "upload_signature": None,
        "upload_error": None,
        "upload_toast": None,
        "include_open_month": False,
        "paid_only": False,
        "isp_cost": 277500,
        "hosting_price": 35000,
        "forecast_months": 6,
        "sim_websites": None,
        "sim_domains": None,
        "sim_domain_price": None,
        "sim_domains_user_set": False,
        "sim_context_key": None,
        "sim_base_domains": 0,
        "sim_base_domain_price": 0,
        "risk_segment_filter": "Semua",
        "risk_show_labels": True,
        "risk_rank_metric": "Skor Telat",
        "risk_table_filter": "Semua",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def reset_simulation_overrides() -> None:
    st.session_state["sim_websites"] = None
    st.session_state["sim_domains"] = None
    st.session_state["sim_domain_price"] = None
    st.session_state["sim_domains_user_set"] = False
    for widget_key in ("w_web_num", "w_web_slider", "w_dom_num", "w_dom_slider", "w_dom_price"):
        st.session_state.pop(widget_key, None)


def build_params_from_state() -> DashboardParams:
    return DashboardParams(
        use_default_dataset=bool(st.session_state.get("use_default_dataset", True)),
        isp_cost=max(0, int(st.session_state.get("isp_cost", 277500))),
        hosting_price=max(1, int(st.session_state.get("hosting_price", 35000))),
        forecast_months=min(12, max(1, int(st.session_state.get("forecast_months", 6)))),
        exclude_open_month=not bool(st.session_state.get("include_open_month", False)),
        paid_only=bool(st.session_state.get("paid_only", False)),
        target_websites=st.session_state.get("sim_websites"),
        target_domains=st.session_state.get("sim_domains"),
        domain_price=st.session_state.get("sim_domain_price"),
    )


def compute_payload(df: pd.DataFrame, source_name: str, params: DashboardParams) -> dict:
    return compute_dashboard_from_df(df, source_name, params)


def build_report_bytes(payload: dict, isp_cost: int, hosting_price: int, forecast_months: int) -> bytes:
    buf = build_interactive_report_excel(payload, isp_cost, hosting_price, forecast_months)
    return buf.getvalue()


def simulate_target_profit(
    websites: int,
    domains: int,
    isp_cost: int,
    hosting_price: int,
    domain_price: int,
    other_cost: int,
) -> dict:
    net = websites * hosting_price + domains * domain_price - isp_cost - other_cost
    return {
        "websites": websites,
        "domains": domains,
        "estimated_net_profit": net,
        "status": "UNTUNG" if net >= 0 else "RUGI",
        "tone": "green" if net >= 0 else "red",
        "formula_note": "Hosting + domain − ISP − biaya lain (tetap)",
    }
