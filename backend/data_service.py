import io
import math
from datetime import datetime, timedelta, timezone
from typing import Any

import numpy as np
import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from analytics_service import forecast, customer_risk


def build_ready_template_excel() -> io.BytesIO:
    """Membuat template Excel resmi siap pakai (multi-sheet + dropdown + formula Due_Date + panduan)."""
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="D6D3D1")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1C1917")
    zebra_fill = PatternFill("solid", fgColor="FAFAF7")

    # =========================================================================
    # SHEET 1: Transaksi_Pemasukan
    # =========================================================================
    ws_inc = wb.active
    ws_inc.title = "Transaksi_Pemasukan"
    inc_headers = [
        "Date",
        "Due_Date",
        "Payment_Date",
        "Customer_ID",
        "Customer",
        "Tipe_Pelanggan",
        "Jumlah_Website",
        "Service",
        "Amount",
        "Status",
    ]
    inc_samples = [
        ["2026-12-10", "=IF(A2=\"\",\"\",A2+7)", "2026-12-12", "CUST-002", "PT Digitalindo Academy Solusi Indonesia", "PT", 30, "Web Hosting (30 Website)", 1050000, "Paid"],
        ["2026-12-23", "=IF(A3=\"\",\"\",A3+7)", "2027-01-03", "CUST-013", "Damar Jati Widodo", "Perorangan", 1, "Web Hosting (1 Website) + Domain (.my.id)", 60000, "Paid"],
        ["2026-12-25", "=IF(A4=\"\",\"\",A4+7)", "", "CUST-001", "PT Digital Forte Indonesia", "PT", 2, "Web Hosting (2 Website)", 70000, "Unpaid"],
    ]

    ws_inc.append(inc_headers)
    for c_i in range(1, len(inc_headers) + 1):
        hc = ws_inc.cell(1, c_i)
        hc.fill = PatternFill("solid", fgColor="15803D")
        hc.font = header_font
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = cell_border
    ws_inc.row_dimensions[1].height = 24

    max_template_rows = 104
    for r_i in range(2, max_template_rows + 1):
        sample_idx = r_i - 2
        if sample_idx < len(inc_samples):
            row_vals = inc_samples[sample_idx]
            for c_i, val in enumerate(row_vals, start=1):
                ws_inc.cell(r_i, c_i, val)
        else:
            ws_inc.cell(r_i, 2, f'=IF(A{r_i}="","",A{r_i}+7)')

        for c_i in range(1, len(inc_headers) + 1):
            cell = ws_inc.cell(r_i, c_i)
            cell.font = body_font
            cell.border = cell_border
            if r_i % 2 == 1 and sample_idx < len(inc_samples):
                cell.fill = zebra_fill
            if c_i in (1, 2, 3):
                cell.number_format = "yyyy-mm-dd"
            elif c_i in (7, 9):
                cell.number_format = "#,##0"

    dv_segmen = DataValidation(type="list", formula1='"PT,Perorangan,Lainnya"', allow_blank=True)
    dv_status_inc = DataValidation(type="list", formula1='"Paid,Unpaid"', allow_blank=True)
    ws_inc.add_data_validation(dv_segmen)
    ws_inc.add_data_validation(dv_status_inc)
    dv_segmen.add(f"F2:F{max_template_rows}")
    dv_status_inc.add(f"J2:J{max_template_rows}")

    ws_inc.freeze_panes = "A2"
    ws_inc.auto_filter.ref = f"A1:J{max_template_rows}"
    inc_widths = [14, 14, 14, 14, 38, 16, 16, 36, 16, 12]
    for idx, w in enumerate(inc_widths, start=1):
        ws_inc.column_dimensions[get_column_letter(idx)].width = w

    # =========================================================================
    # SHEET 2: Transaksi_Pengeluaran
    # =========================================================================
    ws_exp = wb.create_sheet("Transaksi_Pengeluaran")
    exp_headers = [
        "Date",
        "Due_Date",
        "Payment_Date",
        "Vendor",
        "Keterangan_Pengeluaran",
        "Amount",
        "Status",
    ]
    exp_samples = [
        ["2026-12-24", "=IF(A2=\"\",\"\",A2+7)", "2026-12-25", "MyRepublic", "Internet (MyRepublic 100 Mbps + 1 Dedicated IPv4 Public)", 277500, "Paid"],
        ["2026-12-26", "=IF(A3=\"\",\"\",A3+7)", "2026-12-27", "PLN & Operasional Server", "Listrik Server 24/7 & Maintenance", 150000, "Paid"],
        ["2026-12-28", "=IF(A4=\"\",\"\",A4+7)", "", "Registrar Domain (PANDI/ICANN)", "Modal Pembelian/Renewal 1 Domain", 19000, "Unpaid"],
    ]

    ws_exp.append(exp_headers)
    for c_i in range(1, len(exp_headers) + 1):
        hc = ws_exp.cell(1, c_i)
        hc.fill = PatternFill("solid", fgColor="991B1B")
        hc.font = header_font
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = cell_border
    ws_exp.row_dimensions[1].height = 24

    for r_i in range(2, max_template_rows + 1):
        sample_idx = r_i - 2
        if sample_idx < len(exp_samples):
            for c_i, val in enumerate(exp_samples[sample_idx], start=1):
                ws_exp.cell(r_i, c_i, val)
        else:
            ws_exp.cell(r_i, 2, f'=IF(A{r_i}="","",A{r_i}+7)')

        for c_i in range(1, len(exp_headers) + 1):
            cell = ws_exp.cell(r_i, c_i)
            cell.font = body_font
            cell.border = cell_border
            if r_i % 2 == 1 and sample_idx < len(exp_samples):
                cell.fill = zebra_fill
            if c_i in (1, 2, 3):
                cell.number_format = "yyyy-mm-dd"
            elif c_i == 6:
                cell.number_format = "#,##0"

    dv_status_exp = DataValidation(type="list", formula1='"Paid,Unpaid"', allow_blank=True)
    ws_exp.add_data_validation(dv_status_exp)
    dv_status_exp.add(f"G2:G{max_template_rows}")

    ws_exp.freeze_panes = "A2"
    ws_exp.auto_filter.ref = f"A1:G{max_template_rows}"
    exp_widths = [14, 14, 14, 30, 44, 16, 12]
    for idx, w in enumerate(exp_widths, start=1):
        ws_exp.column_dimensions[get_column_letter(idx)].width = w

    # =========================================================================
    # SHEET 3: Daftar_Harga_Domain
    # =========================================================================
    ws_dom = wb.create_sheet("Daftar_Harga_Domain")
    dom_headers = ["Ekstensi_Domain", "Harga_Tahun_Pertama", "Harga_Tahun_Berikutnya", "Perlu_Dokumen"]
    dom_rows = [
        [".com", 160000, 250000, "Tidak"],
        [".id", 250000, 320000, "Tidak"],
        [".co.id", 350000, 500000, "Ya (NIB/AKTA/NPWP + KTP/Paspor)"],
        [".biz.id", 25000, 70000, "Tidak"],
        [".net", 300000, 350000, "Tidak"],
        [".sch.id", 70000, 85000, "Ya (Surat Institusi Sekolah)"],
        [".ac.id", 70000, 85000, "Ya (Surat Institusi Kampus)"],
        [".my.id", 25000, 50000, "Tidak"],
        [".org", 240000, 270000, "Tidak"],
        [".xyz", 50000, 220000, "Tidak"],
        [".io", 1500000, 2000000, "Tidak"],
    ]
    ws_dom.append(dom_headers)
    for c_i in range(1, len(dom_headers) + 1):
        hc = ws_dom.cell(1, c_i)
        hc.fill = PatternFill("solid", fgColor="14532D")
        hc.font = header_font
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = cell_border
    ws_dom.row_dimensions[1].height = 24

    for r_idx, row_vals in enumerate(dom_rows, start=2):
        for c_i, val in enumerate(row_vals, start=1):
            cell = ws_dom.cell(r_idx, c_i, val)
            cell.font = body_font
            cell.border = cell_border
            if c_i in (2, 3):
                cell.number_format = "#,##0"
            if r_idx % 2 == 1:
                cell.fill = zebra_fill
    ws_dom.freeze_panes = "A2"
    for idx, w in enumerate([18, 22, 24, 34], start=1):
        ws_dom.column_dimensions[get_column_letter(idx)].width = w

    # =========================================================================
    # SHEET 4: Panduan_Pengisian
    # =========================================================================
    ws_guide = wb.create_sheet("Panduan_Pengisian")
    ws_guide.merge_cells("A1:C1")
    ws_guide["A1"] = "Panduan Pengisian Template Transaksi YusufTech Cloud"
    ws_guide["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws_guide["A1"].fill = PatternFill("solid", fgColor="15803D")
    ws_guide["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_guide.row_dimensions[1].height = 28

    guide_rows = [
        ("1. Sheet Transaksi_Pemasukan", "Catat seluruh tagihan/pembayaran hosting & domain pelanggan di sini.", "Contoh sudah tersedia di baris 2–4, silakan timpa atau lanjutkan di baris 5 ke bawah."),
        ("2. Sheet Transaksi_Pengeluaran", "Catat seluruh biaya operasional (ISP, listrik/server, modal domain, hardware) di sini.", "Biaya Internet/ISP & OpEx akan dipakai otomatis pada analisis BEP & Arus Kas."),
        ("3. Kolom Date & Due_Date", "Format tanggal YYYY-MM-DD (misal 2026-12-10).", "Kolom Due_Date otomatis terisi Date + 7 hari (Net 7). Boleh ditimpa jika jatuh tempo berbeda."),
        ("4. Kolom Dropdown", "Tipe_Pelanggan (PT, Perorangan, Lainnya) & Status (Paid, Unpaid) sudah memakai dropdown.", "Jika Status = Unpaid dan melewati Due_Date, pelanggan otomatis muncul di Peringatan Jatuh Tempo."),
        ("5. Upload ke Dashboard", "Simpan file Excel lalu unggah melalui tombol 'Upload File Transaksi' di sidebar kiri.", "Dashboard akan otomatis memproses data transaksi dari file yang diunggah."),
    ]
    ws_guide.cell(3, 1, "Bagian").font = header_font
    ws_guide.cell(3, 2, "Penjelasan").font = header_font
    ws_guide.cell(3, 3, "Catatan Praktis").font = header_font
    for c_i in range(1, 4):
        ws_guide.cell(3, c_i).fill = PatternFill("solid", fgColor="14532D")
        ws_guide.cell(3, c_i).border = cell_border
    for idx, (col1, col2, col3) in enumerate(guide_rows, start=4):
        for c_i, val in enumerate((col1, col2, col3), start=1):
            c = ws_guide.cell(idx, c_i, val)
            c.font = body_font
            c.border = cell_border
            c.alignment = Alignment(vertical="top", wrap_text=True)
        ws_guide.row_dimensions[idx].height = 34
    for idx, w in enumerate([28, 48, 52], start=1):
        ws_guide.column_dimensions[get_column_letter(idx)].width = w

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out


def _normalize_frame(df_raw: pd.DataFrame, forced_type: str | None = None) -> pd.DataFrame:
    if df_raw is None or df_raw.empty:
        return pd.DataFrame()

    df = df_raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    rename_map = {
        "Tanggal": "Date",
        "Jatuh_Tempo": "Due_Date",
        "Tanggal_Bayar": "Payment_Date",
        "Nama_Pelanggan": "Customer",
        "Vendor": "Customer",
        "Segmen": "Tipe_Pelanggan",
        "Kategori": "Service",
        "Keterangan_Pengeluaran": "Service",
        "Nominal": "Amount",
        "Jenis": "Transaction_Type",
    }
    for src, dst in rename_map.items():
        if src in df.columns and dst not in df.columns:
            df[dst] = df[src]

    if "Date" not in df.columns or "Amount" not in df.columns:
        raise ValueError("Kolom Date/Tanggal dan Amount/Nominal wajib tersedia.")

    df = df.dropna(subset=["Date", "Amount"], how="all").copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed").dt.normalize()
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    # Abaikan baris template kosong yang hanya berisi formula Due_Date
    if df["Date"].isna().any() or not np.isfinite(df["Amount"]).all() or (df["Amount"] < 0).any():
        raise ValueError("Periksa Date dan Amount. Isi tanggal dan nominal positif di setiap baris transaksi.")
    if df["Date"].dt.year.lt(1900).any() or df["Date"].dt.year.gt(2200).any():
        raise ValueError("Gunakan tanggal antara 1900 dan 2200.")
    if df.empty:
        return pd.DataFrame()

    if "Due_Date" in df.columns:
        df["Due_Date"] = pd.to_datetime(df["Due_Date"], errors="coerce", format="mixed").dt.normalize()
    else:
        df["Due_Date"] = df["Date"] + pd.Timedelta(days=7)
    df["Due_Date"] = df["Due_Date"].fillna(df["Date"] + pd.Timedelta(days=7))

    if "Payment_Date" in df.columns:
        df["Payment_Date"] = pd.to_datetime(df["Payment_Date"], errors="coerce", format="mixed").dt.normalize()
    else:
        df["Payment_Date"] = pd.NaT

    if "Customer" not in df.columns:
        df["Customer"] = "Pelanggan Umum"
    df["Customer"] = df["Customer"].fillna("Pelanggan Umum").astype(str).str.strip()

    if "Customer_ID" not in df.columns:
        df["Customer_ID"] = ""
    df["Customer_ID"] = df["Customer_ID"].fillna("").astype(str).str.strip()

    df["Customer_ID"] = df["Customer_ID"].where(df["Customer_ID"] != "", df["Customer"])
    for key in ("Harga_Domain", "Data_Source"):
        if key not in df:
            df[key] = None
    df["Harga_Domain"] = pd.to_numeric(df["Harga_Domain"], errors="coerce").fillna(0)
    df["Data_Source"] = df["Data_Source"].fillna("").astype(str).str.strip()

    if "Tipe_Pelanggan" not in df.columns:
        df["Tipe_Pelanggan"] = "Lainnya"
    df["Tipe_Pelanggan"] = df["Tipe_Pelanggan"].fillna("Lainnya").astype(str).str.strip()

    if "Jumlah_Website" in df.columns:
        df["Jumlah_Website"] = pd.to_numeric(df["Jumlah_Website"], errors="coerce").fillna(0).clip(lower=0).astype(int)
    else:
        df["Jumlah_Website"] = 0

    if "Service" not in df.columns:
        df["Service"] = "Layanan Hosting"
    df["Service"] = df["Service"].fillna("Layanan Hosting").astype(str).str.strip()

    if "Transaction_Type" in df and not forced_type:
        kinds = df["Transaction_Type"].fillna("").astype(str).str.strip().str.lower()
        if not kinds.isin(["income", "expense", "pemasukan", "pengeluaran", "biaya", "masuk", "keluar"]).all():
            raise ValueError("Gunakan jenis transaksi Income atau Expense.")
    if forced_type:
        df["Transaction_Type"] = forced_type
    elif "Transaction_Type" not in df.columns:
        df["Transaction_Type"] = "Income"
    else:
        df["Transaction_Type"] = (
            df["Transaction_Type"]
            .fillna("Income")
            .astype(str)
            .apply(lambda v: "Expense" if any(k in v.lower() for k in ("exp", "keluar", "biaya")) else "Income")
        )

    if "Status" in df.columns:
        status = df["Status"].fillna("").astype(str).str.strip().str.lower()
        if not status.isin(["paid", "unpaid", "lunas", "belum lunas", "belum bayar", "belum dibayar", "dibayar"]).all():
            raise ValueError("Gunakan status Paid atau Unpaid.")
    if "Status" not in df.columns:
        df["Status"] = "Paid"
    df["Status"] = (
        df["Status"]
        .fillna("Paid")
        .astype(str)
        .apply(lambda v: "Unpaid" if "unpaid" in v.lower() or "belum" in v.lower() else "Paid")
    )

    cols = [
        "Harga_Domain", "Data_Source",
        "Date",
        "Due_Date",
        "Payment_Date",
        "Customer_ID",
        "Customer",
        "Tipe_Pelanggan",
        "Jumlah_Website",
        "Service",
        "Amount",
        "Transaction_Type",
        "Status",
    ]
    return df[cols].reset_index(drop=True)


def parse_uploaded_file(raw: bytes, filename: str) -> pd.DataFrame:
    """Membaca file template multi-sheet (Transaksi_Pemasukan & Transaksi_Pengeluaran) atau 1 sheet/CSV."""
    if filename.lower().endswith(".csv"):
        df_raw = pd.read_csv(io.BytesIO(raw))
        df_norm = _normalize_frame(df_raw)
        if df_norm.empty:
            raise ValueError("File CSV tidak memiliki baris transaksi valid (kolom Date/Tanggal & Amount/Nominal).")
        return df_norm

    xl = pd.ExcelFile(io.BytesIO(raw))
    lower_map = {s.lower().strip(): s for s in xl.sheet_names}
    inc_sheet = next((lower_map[k] for k in lower_map if "pemasukan" in k or k == "income"), None)
    exp_sheet = next((lower_map[k] for k in lower_map if "pengeluaran" in k or k == "expense"), None)

    parts: list[pd.DataFrame] = []
    if inc_sheet or exp_sheet:
        if inc_sheet:
            df_inc = _normalize_frame(pd.read_excel(xl, sheet_name=inc_sheet), forced_type="Income")
            if not df_inc.empty:
                parts.append(df_inc)
        if exp_sheet:
            df_exp = _normalize_frame(pd.read_excel(xl, sheet_name=exp_sheet), forced_type="Expense")
            if not df_exp.empty:
                parts.append(df_exp)
    else:
        first_sheet = xl.sheet_names[0]
        df_single = _normalize_frame(pd.read_excel(xl, sheet_name=first_sheet))
        if not df_single.empty:
            parts.append(df_single)

    if not parts:
        raise ValueError("Tidak ditemukan transaksi valid di file Excel. Pastikan kolom Date & Amount terisi.")

    combined = pd.concat(parts, ignore_index=True).sort_values("Date").reset_index(drop=True)
    if "data_pelanggan" in lower_map:
        master = pd.read_excel(xl, sheet_name=lower_map["data_pelanggan"])
        if not {"Customer_ID", "Status", "Jumlah_Website"}.issubset(master):
            raise ValueError("Data_Pelanggan memerlukan Customer_ID, Status dan Jumlah_Website.")
        master = master.dropna(subset=["Customer_ID"]).fillna("").copy()
        master["Customer_ID"] = master["Customer_ID"].astype(str).str.strip()
        master["Status"] = master["Status"].astype(str).str.strip().str.lower()
        if master["Customer_ID"].duplicated().any() or not master["Status"].isin(["aktif", "non-aktif", "nonaktif", "tidak aktif"]).all():
            raise ValueError("Periksa ID unik dan status Aktif / Non-Aktif di Data_Pelanggan.")
        combined.attrs["master"] = master.to_dict("records")
    return combined


def _fmt_date_id(dt: pd.Timestamp) -> str:
    months = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    return f"{dt.day:02d} {months[dt.month - 1]} {dt.year}"


def compute_dashboard_from_df(df: pd.DataFrame, source_name: str, params: Any, *, today=None) -> dict:
    now = pd.Timestamp(today or datetime.now(timezone(timedelta(hours=7))).date()).normalize()
    limit = now.replace(day=1) - pd.Timedelta(days=1) if params.exclude_open_month else now
    history = df[df.Date <= limit].copy()
    if history.empty:
        raise ValueError("Tidak ada transaksi sampai batas periode. Coba sertakan bulan berjalan.")
    # For historical uploads, use the end of the last observed month.
    cutoff = min(limit, history.Date.max() + pd.offsets.MonthEnd(0))
    history.loc[history.Payment_Date > cutoff, "Status"] = "Unpaid"
    history["Bulan"] = history.Date.dt.to_period("M")
    periods = pd.period_range(history.Bulan.min(), history.Bulan.max(), freq="M")
    risk = customer_risk(history[history.Transaction_Type == "Income"], df.attrs.get("master", []), cutoff, len(periods))
    work = history[history.Status == "Paid"] if params.paid_only else history
    if work.empty:
        raise ValueError("Tidak ada transaksi lunas pada periode ini. Nonaktifkan filter lunas.")
    inc_df = work[work.Transaction_Type == "Income"]
    exp_df = work[work.Transaction_Type == "Expense"]
    monthly = pd.DataFrame(index=periods)
    monthly["income"] = inc_df.groupby("Bulan").Amount.sum().reindex(periods, fill_value=0)
    monthly["expense"] = exp_df.groupby("Bulan").Amount.sum().reindex(periods, fill_value=0)
    monthly["net"] = monthly.income - monthly.expense
    recent = monthly.tail(6)
    avg_cost = round(float(recent.expense.mean()))
    bep_isp = params.isp_cost / params.hosting_price
    bep_cost = math.ceil(avg_cost / params.hosting_price)
    is_open_month = bool(len(periods) >= 2 and cutoff < periods[-1].to_timestamp(how="end").normalize())
    bep, baseline = forecast(monthly, params.forecast_months, open_last=is_open_month)
    bep.update(bep_total_expense=math.ceil(float(monthly.expense.mean()) / params.hosting_price),
               bep_opex_6m=bep_cost)
    forecasts = [r["pred_hybrid"] for r in bep["table"] if r["period"] == "Forecast"]
    websites = sum(point["websites"] for point in risk["matrix"])
    stats = risk["kpis"]
    unpaid = history[(history.Transaction_Type == "Expense") & (history.Status == "Unpaid")]

    # Keep non-ISP costs fixed for the scenario, avoid counting the primary ISP twice.
    primary_isp = exp_df.Service.str.contains(r"^internet *[(]|^isp$|^internet$|^biaya (?:internet|isp)$", case=False)
    other_costs = exp_df[~primary_isp & exp_df.Bulan.isin(recent.index)]
    # Template uploads can name the domain in Service without itemizing its price.
    priced = inc_df.Harga_Domain > 0
    domain_sales = priced | inc_df.Service.str.contains(r"\bdomain\b", case=False, na=False)
    recent_domains = domain_sales & inc_df.Bulan.isin(recent.index)
    domain_price = round(float(inc_df.loc[priced, "Harga_Domain"].mean())) if priced.any() else 0
    simulation = {
        "websites": websites,
        "domains": round(int(recent_domains.sum()) / len(recent)),
        "domain_price": domain_price,
        "other_cost": round(float(other_costs.Amount.sum()) / len(recent)),
    }
    for key in ("websites", "domains", "domain_price"):
        field = key if key == "domain_price" else "target_" + key
        value = getattr(params, field, None)
        simulation["target_" + key] = simulation[key] if value is None else value

    # Segments & Top Customers
    total_inc_sum = float(inc_df["Amount"].sum())
    seg_grp = inc_df.groupby("Tipe_Pelanggan")["Amount"].sum().sort_values(ascending=False)
    segments = [
        {
            "label": str(k),
            "amount": round(float(v)),
            "pct": round((float(v) / total_inc_sum) * 100) if total_inc_sum > 0 else 0,
        }
        for k, v in seg_grp.items()
    ]

    top_grp = inc_df.groupby("Customer_ID")["Amount"].sum().sort_values(ascending=False).head(5)
    names = inc_df.sort_values("Date").groupby("Customer_ID").Customer.last()
    max_cust_amt = float(top_grp.max()) if not top_grp.empty else 1.0
    top_customers = [
        {
            "name": str(names[k]),
            "amount": round(float(v)),
            "pct": round((float(v) / max(max_cust_amt, 1.0)) * 100),
        }
        for k, v in top_grp.items()
    ]

    recent_tx = work.sort_values("Date", ascending=False).head(15)
    income_rows = [
        {
            "date": _fmt_date_id(row["Date"]),
            "name": row["Customer"],
            "category": row["Service"],
            "type": "Pemasukan" if row["Transaction_Type"] == "Income" else "Pengeluaran",
            "amount": round(float(row["Amount"])) if row["Transaction_Type"] == "Income" else -round(float(row["Amount"])),
            "tone": "green" if row["Transaction_Type"] == "Income" else "red",
        }
        for _, row in recent_tx.iterrows()
    ]

    expense_rows = [
        {
            "date": _fmt_date_id(row["Date"]),
            "vendor": row["Customer"],
            "note": row["Service"],
            "status": row["Status"],
            "amount": round(float(row["Amount"])),
            "tone": "green" if row["Status"] == "Paid" else "yellow",
        }
        for _, row in exp_df.sort_values("Date", ascending=False).head(10).iterrows()
    ]

    priorities = []
    for client in risk["customers"]:
        if client["level"] != "Tinggi" or len(priorities) >= 3:
            continue
        debt = client["debt"]
        priorities.append({
            "rank": f"{len(priorities)+1:02d}", "name": client["name"],
            "badge": "Perlu tagih" if debt else "Perlu dipantau",
            "tone": "red" if debt else "yellow",
            "action": "Konfirmasi jadwal pembayaran." if debt else "Cek siklus tagihan dan kelanjutan layanan.",
            "impact": f"Tunggakan Rp {debt:,}".replace(",", ".") if debt else f"Skor telat {client['late']} · churn {client['churn']}",
        })
    return {
        "meta": {
            "source_name": source_name, "total_rows": len(df), "included_rows": len(work),
            "dummy_rows": int(work.Data_Source.str.lower().eq("dummy").sum()),
            "cutoff_date": cutoff.strftime("%Y-%m-%d"), "last_updated": _fmt_date_id(history.Date.max()),
            "start_month": str(periods[0]), "end_month": str(periods[-1]), "months": len(periods),
            "paid_only": params.paid_only, "has_master": bool(df.attrs.get("master")),
        },
        "kpis": {
            "bep_isp_ceil": math.ceil(bep_isp), "bep_isp_exact": round(bep_isp, 2),
            "active_websites": websites, "active_clients": stats["active_clients"],
            "vs_bep": websites - math.ceil(bep_isp),
            "total_net_profit": round(float(monthly.net.sum())),
            "profitable_months": int((monthly.net >= 0).sum()), "loss_months": int((monthly.net < 0).sum()),
            "projected_profit": sum(forecasts), "ols_pure": sum(baseline),
            "projected_profit_6m": sum(forecasts[:6]), "ols_pure_6m": sum(baseline[:6]),
        },
        "summary": {
            "overdue_clients_count": len(risk["overdue_alerts"]),
            "churn_risk_count": stats["churn_risk_count"], "churn_risk_revenue": stats["churn_risk_revenue"],
            "unpaid_vendors_count": len(unpaid), "unpaid_vendors_total": round(float(unpaid.Amount.sum())),
            "bep_opex_6m": bep_cost, "opex_routine_6m": avg_cost,
            "monthly_bars": [{"month": str(p), "income": round(float(row.income)), "expense": round(float(row.expense))}
                             for p, row in recent.iterrows()],
            "priorities": priorities,
        },
        "bep": bep, "risk": risk, "simulation": simulation,
        "data": {"segments": segments, "top_customers": top_customers,
                 "income_rows": income_rows, "expense_rows": expense_rows},
    }
