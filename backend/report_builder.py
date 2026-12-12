import io
import math
import zipfile
from xml.etree import ElementTree as ET

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def _style_table_header(ws, row_idx: int, headers: list[str], fill_hex: str = "FF14532D"):
    header_fill = PatternFill("solid", fgColor=fill_hex)
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFFFF")
    thin = Side(style="thin", color="FFD6D3D1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col_idx, title in enumerate(headers, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=title)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[row_idx].height = 24


def _add_banner(ws, title: str, subtitle: str, max_col: int):
    end_col_letter = get_column_letter(max_col)
    ws.merge_cells(f"A1:{end_col_letter}1")
    ws.merge_cells(f"A2:{end_col_letter}2")

    title_cell = ws["A1"]
    title_cell.value = title
    title_cell.font = Font(name="Calibri", size=14, bold=True, color="FFFFFFFF")
    title_cell.fill = PatternFill("solid", fgColor="FF15803D")
    title_cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    sub_cell = ws["A2"]
    sub_cell.value = subtitle
    sub_cell.font = Font(name="Calibri", size=10, italic=True, color="FF14532D")
    sub_cell.fill = PatternFill("solid", fgColor="FFF0FDF4")
    sub_cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def _auto_fit_columns(ws, min_width: int = 13, max_width: int = 34):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        longest = 0
        for cell in col:
            if cell.row in (1, 2):
                continue
            val = str(cell.value or "")
            if val.startswith("="):
                longest = max(longest, 16)
            else:
                longest = max(longest, len(val))
        ws.column_dimensions[col_letter].width = max(min_width, min(max_width, longest + 4))


def _inject_cached_values(buf: io.BytesIO, sheet_caches: dict[str, dict[str, object]]) -> io.BytesIO:
    """Populate cached <v> values on formula cells so Protected View & previewers display them immediately."""
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ET.register_namespace("", ns)
    out = io.BytesIO()
    with zipfile.ZipFile(buf, "r") as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in sheet_caches and sheet_caches[item.filename]:
                cache = sheet_caches[item.filename]
                root = ET.fromstring(data)
                for cell in root.findall(f".//{{{ns}}}c"):
                    ref = cell.attrib.get("r")
                    if ref not in cache:
                        continue
                    val = cache[ref]
                    v_el = cell.find(f"{{{ns}}}v")
                    if v_el is None:
                        v_el = ET.SubElement(cell, f"{{{ns}}}v")
                    if isinstance(val, str):
                        cell.attrib["t"] = "str"
                        v_el.text = val
                    elif val is None:
                        cell.attrib["t"] = "str"
                        v_el.text = ""
                    else:
                        cell.attrib.pop("t", None)
                        v_el.text = str(val)
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            zout.writestr(item, data)
    out.seek(0)
    return out


def build_interactive_report_excel(payload: dict, isp_cost: float, hosting_price: float, forecast_months: int) -> io.BytesIO:
    wb = Workbook()
    wb.calculation.calcMode = "auto"
    wb.calculation.fullCalcOnLoad = True

    thin = Side(style="thin", color="FFE7E5DF")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    input_fill = PatternFill("solid", fgColor="FFFEF9C3")
    output_fill = PatternFill("solid", fgColor="FFF0FDF4")
    zebra_fill = PatternFill("solid", fgColor="FFFAFAF7")
    total_fill = PatternFill("solid", fgColor="FFDCFCE7")

    rp_fmt = '"Rp" #,##0;-"Rp" #,##0;"-"'
    int_fmt = "#,##0"
    dec_fmt = "#,##0.00"
    pct_fmt = "0.0%"

    sheet_caches: dict[str, dict[str, object]] = {
        "xl/worksheets/sheet1.xml": {},
        "xl/worksheets/sheet2.xml": {},
        "xl/worksheets/sheet3.xml": {},
        "xl/worksheets/sheet4.xml": {},
    }

    # =========================================================================
    # SHEET 1: Simulasi_BEP_Interaktif
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Simulasi_BEP_Interaktif"
    ws1.views.sheetView[0].showGridLines = True
    _add_banner(
        ws1,
        "YusufTech Cloud — Simulasi BEP & Target Profit Interaktif",
        "Ubah angka pada sel kuning (Parameter Input) untuk menghitung ulang BEP, estimasi profit, dan skenario secara otomatis.",
        6,
    )

    _style_table_header(ws1, 4, ["Parameter Input (Dapat Diubah)", "Nilai", "Satuan", "Keterangan"])
    sim = payload["simulation"]
    opex_6m = float(payload["summary"]["opex_routine_6m"])
    inputs = [
        ("Biaya Internet & Dedicated IP", float(isp_cost), "Rp / bulan", "Biaya tetap ISP bulanan", rp_fmt),
        ("Harga Hosting Normal / Website", float(hosting_price), "Rp / website", "Tarif rata-rata per website aktif", rp_fmt),
        ("Target Website Aktif", sim["target_websites"], "website", "Target jumlah website aktif bulanan", int_fmt),
        ("Target Penjualan / Renewal Domain", sim["target_domains"], "transaksi", "Estimasi transaksi domain per bulan", int_fmt),
        ("Biaya rata-rata maks. 6 bulan", opex_6m, "Rp / bulan", "Semua biaya sesuai filter", rp_fmt),
    ]
    for offset, (label, val, unit, note, num_fmt) in enumerate(inputs):
        r = 5 + offset
        ws1.cell(r, 1, label).font = Font(name="Calibri", size=10, bold=True, color="FF1C1917")
        c_val = ws1.cell(r, 2, val)
        c_val.fill = input_fill
        c_val.font = Font(name="Calibri", size=10, bold=True, color="FF854D0E")
        c_val.number_format = num_fmt
        c_val.alignment = Alignment(horizontal="right", vertical="center")
        ws1.cell(r, 3, unit).font = Font(name="Calibri", size=10, color="FF57534E")
        ws1.cell(r, 4, note).font = Font(name="Calibri", size=9, color="FF57534E")
        for col_i in range(1, 5):
            ws1.cell(r, col_i).border = cell_border

    for row, label, amount, unit, note in [
        (10, "Harga per domain", sim["target_domain_price"], "Rp / transaksi", "Tarif jual/renewal per domain"),
        (20, "Biaya lain / bulan", sim["other_cost"], "Rp / bulan", "Biaya tetap di luar ISP utama"),
    ]:
        ws1.cell(row, 1, label).font = Font(name="Calibri", size=10, bold=True, color="FF1C1917")
        c_val = ws1.cell(row, 2, amount)
        c_val.number_format = rp_fmt
        c_val.fill = input_fill
        c_val.font = Font(name="Calibri", size=10, bold=True, color="FF854D0E")
        c_val.alignment = Alignment(horizontal="right", vertical="center")
        ws1.cell(row, 3, unit).font = Font(name="Calibri", size=10, color="FF57534E")
        ws1.cell(row, 4, note).font = Font(name="Calibri", size=9, color="FF57534E")
        for col_i in range(1, 5):
            ws1.cell(row, col_i).border = cell_border

    safe_hp = max(float(hosting_price), 1.0)
    b12_val = float(isp_cost) / safe_hp
    b13_val = math.ceil(b12_val)
    b14_val = math.ceil(opex_6m / safe_hp)
    b15_val = int(sim["target_websites"]) - b13_val
    b16_val = "SUDAH BEP (AMAN)" if int(sim["target_websites"]) >= b13_val else "BELUM BEP"
    b17_val = (
        float(sim["target_websites"]) * float(hosting_price)
        + float(sim["target_domains"]) * float(sim["target_domain_price"])
        - float(isp_cost)
        - float(sim["other_cost"])
    )
    b18_val = b17_val * max(1, forecast_months)
    b19_val = "UNTUNG" if b17_val >= 0 else "RUGI"

    _style_table_header(ws1, 11, ["Hasil Perhitungan Otomatis (Formula)", "Nilai", "Satuan", "Formula Excel"])
    outputs = [
        ("BEP Internet / IP (Eksak)", "=B5/MAX(B6,1)", "website", "Biaya ISP ÷ Harga Hosting", dec_fmt, b12_val),
        ("BEP Internet / IP (Minimal)", "=ROUNDUP(B5/MAX(B6,1),0)", "website", "Pembulatan ke atas agar impas ISP", int_fmt, b13_val),
        ("BEP Biaya rata-rata (Minimal)", "=ROUNDUP(B9/MAX(B6,1),0)", "website", "Minimal website menutup biaya rata-rata", int_fmt, b14_val),
        ("Selisih Target vs BEP ISP", "=B7-B13", "website", "Surplus/defisit website di atas BEP", int_fmt, b15_val),
        ("Status BEP Target", '=IF(B7>=B13,"SUDAH BEP (AMAN)","BELUM BEP")', "status", "Evaluasi kecukupan target website", "@", b16_val),
        ("Estimasi Net Profit Bulanan", "=B7*B6+B8*B10-B5-B20", "Rp / bulan", "Hosting + domain − ISP − biaya lain", rp_fmt, b17_val),
        ("Proyeksi Akumulasi Target", f"=B17*{max(1, forecast_months)}", f"Rp ({max(1, forecast_months)} bln)", "Akumulasi sesuai horizon proyeksi", rp_fmt, b18_val),
        ("Status Untung / Rugi", '=IF(B17>=0,"UNTUNG","RUGI")', "status", "Evaluasi laba bersih bulanan", "@", b19_val),
    ]
    for offset, (label, formula, unit, note, num_fmt, cached_val) in enumerate(outputs):
        r = 12 + offset
        ws1.cell(r, 1, label).font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
        c_val = ws1.cell(r, 2, formula)
        c_val.fill = output_fill
        c_val.font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
        c_val.number_format = num_fmt
        c_val.alignment = Alignment(horizontal="right" if num_fmt != "@" else "center", vertical="center")
        ws1.cell(r, 3, unit).font = Font(name="Calibri", size=10, color="FF57534E")
        ws1.cell(r, 4, note).font = Font(name="Calibri", size=9, color="FF57534E")
        for col_i in range(1, 5):
            ws1.cell(r, col_i).border = cell_border
        sheet_caches["xl/worksheets/sheet1.xml"][f"B{r}"] = cached_val

    # Sensitivity Table
    ws1.cell(21, 1, "Simulasi Sensitivitas Titik Impas (Berdasarkan Input B5, B6, B9)").font = Font(
        name="Calibri", size=11, bold=True, color="FF14532D"
    )
    _style_table_header(
        ws1,
        22,
        ["Jumlah Website", "Pendapatan Hosting", "Biaya ISP", "Biaya rata-rata", "Surplus di Atas OpEx", "Status BEP"],
    )
    web_scenarios = [5, 10, 15, 20, 25, 31, 40, 50]
    for idx, w in enumerate(web_scenarios):
        r = 23 + idx
        rev_w = w * float(hosting_price)
        surplus_w = rev_w - opex_6m
        status_w = "Melampaui OpEx" if rev_w >= opex_6m else ("Tutup ISP" if rev_w >= float(isp_cost) else "Di Bawah BEP")
        ws1.cell(r, 1, w).number_format = int_fmt
        ws1.cell(r, 2, f"=A{r}*$B$6").number_format = rp_fmt
        ws1.cell(r, 3, "=$B$5").number_format = rp_fmt
        ws1.cell(r, 4, "=$B$9").number_format = rp_fmt
        ws1.cell(r, 5, f"=B{r}-D{r}").number_format = rp_fmt
        ws1.cell(r, 6, f'=IF(B{r}>=$B$9,"Melampaui OpEx",IF(B{r}>=$B$5,"Tutup ISP","Di Bawah BEP"))')
        sheet_caches["xl/worksheets/sheet1.xml"].update({
            f"B{r}": rev_w,
            f"C{r}": float(isp_cost),
            f"D{r}": opex_6m,
            f"E{r}": surplus_w,
            f"F{r}": status_w,
        })
        for c_i in range(1, 7):
            cell = ws1.cell(r, c_i)
            cell.border = cell_border
            if idx % 2 == 1:
                cell.fill = zebra_fill

    chart_bep = LineChart()
    chart_bep.title = "Kurva Titik Impas: Pendapatan Hosting vs Biaya Tetap"
    chart_bep.y_axis.title = "Nominal (Rp)"
    chart_bep.x_axis.title = "Jumlah Website Aktif"
    chart_bep.style = 10
    chart_bep.height = 11
    chart_bep.width = 18
    data_ref = Reference(ws1, min_col=2, max_col=4, min_row=22, max_row=22 + len(web_scenarios))
    cats_ref = Reference(ws1, min_col=1, min_row=23, max_row=22 + len(web_scenarios))
    chart_bep.add_data(data_ref, titles_from_data=True)
    chart_bep.set_categories(cats_ref)
    ws1.add_chart(chart_bep, "F4")
    ws1.freeze_panes = "A4"

    # =========================================================================
    # SHEET 2: Aktual_vs_Prediksi
    # =========================================================================
    ws2 = wb.create_sheet("Aktual_vs_Prediksi")
    _add_banner(
        ws2,
        "Tabel Perbandingan Sejajar: Aktual vs Prediksi",
        "Dilengkapi formula otomatis Net Profit, Selisih Prediksi, Ringkasan Total/Rata-rata, Filter, dan Grafik.",
        9,
    )

    headers2 = [
        "Bulan",
        "Periode",
        "Aktual Income",
        "Prediksi Income",
        "Aktual Expense",
        "Aktual Net Profit",
        "Prediksi Hybrid",
        "Selisih Income (Aktual - Prediksi)",
        "Status",
    ]
    _style_table_header(ws2, 4, headers2)

    all_rows = payload["bep"]["table"]
    start_r2 = 5
    in_sample_sums = {3: 0.0, 5: 0.0, 6: 0.0, 8: 0.0}
    forecast_sums = {4: 0.0, 7: 0.0}
    for idx, row in enumerate(all_rows):
        r = start_r2 + idx
        ws2.cell(r, 1, row["month"])
        ws2.cell(r, 2, row["period"])
        ai = row["actual_income"]
        ae = row["actual_expense"]
        pi = row["pred_income"]
        ph = row["pred_hybrid"]
        c_ai = ws2.cell(r, 3, ai if ai is not None else "")
        c_pi = ws2.cell(r, 4, pi)
        c_ae = ws2.cell(r, 5, ae if ae is not None else "")
        c_an = ws2.cell(r, 6, f'=IF(C{r}="","",C{r}-E{r})')
        c_ph = ws2.cell(r, 7, ph)
        c_df = ws2.cell(r, 8, f'=IF(C{r}="","",C{r}-D{r})')
        c_st = ws2.cell(r, 9, f'=IF(B{r}="Forecast","Prediksi",IF(F{r}>=0,"Untung","Rugi"))')

        net_cached = (ai - ae) if (ai is not None and ae is not None) else ""
        diff_cached = (ai - pi) if ai is not None else ""
        st_cached = "Prediksi" if row["period"] == "Forecast" else ("Untung" if (ai or 0) - (ae or 0) >= 0 else "Rugi")
        sheet_caches["xl/worksheets/sheet2.xml"].update({
            f"F{r}": net_cached,
            f"H{r}": diff_cached,
            f"I{r}": st_cached,
        })
        if row["period"] == "In-Sample":
            in_sample_sums[3] += float(ai or 0)
            in_sample_sums[5] += float(ae or 0)
            in_sample_sums[6] += float((ai or 0) - (ae or 0))
            in_sample_sums[8] += float((ai or 0) - pi)
        else:
            forecast_sums[4] += float(pi)
            forecast_sums[7] += float(ph)

        for num_cell in (c_ai, c_pi, c_ae, c_an, c_ph, c_df):
            num_cell.number_format = rp_fmt

        is_fc = row["period"] == "Forecast"
        for col_i in range(1, 10):
            cell = ws2.cell(r, col_i)
            cell.border = cell_border
            if is_fc:
                cell.fill = input_fill
            elif idx % 2 == 1:
                cell.fill = zebra_fill
        c_st.alignment = Alignment(horizontal="center", vertical="center")

    end_r2 = start_r2 + len(all_rows) - 1
    tot_r2 = end_r2 + 1
    ws2.cell(tot_r2, 1, "TOTAL PER PERIODE").font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
    for col_i in range(3, 9):
        col_let = get_column_letter(col_i)
        period = "Forecast" if col_i in (4, 7) else "In-Sample"
        c = ws2.cell(tot_r2, col_i, f'=SUMIF(B{start_r2}:B{end_r2},"{period}",{col_let}{start_r2}:{col_let}{end_r2})')
        c.number_format = rp_fmt
        c.font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
        sheet_caches["xl/worksheets/sheet2.xml"][f"{col_let}{tot_r2}"] = (
            forecast_sums[col_i] if col_i in forecast_sums else in_sample_sums[col_i]
        )
    for col_i in range(1, 10):
        ws2.cell(tot_r2, col_i).fill = total_fill
        ws2.cell(tot_r2, col_i).border = cell_border

    ws2.cell(tot_r2, 2).value = "D & G hanya proyeksi"
    ws2.auto_filter.ref = f"A4:I{end_r2}"
    ws2.freeze_panes = "A5"

    chart2 = BarChart()
    chart2.title = "Laba aktual dan proyeksi hybrid"
    chart2.y_axis.title = "Nominal (Rp)"
    chart2.style = 10
    chart2.height = 11
    chart2.width = 20
    data2 = Reference(ws2, min_col=6, max_col=7, min_row=4, max_row=end_r2)
    cats2 = Reference(ws2, min_col=1, min_row=start_r2, max_row=end_r2)
    chart2.add_data(data2, titles_from_data=True)
    chart2.set_categories(cats2)
    ws2.add_chart(chart2, f"A{tot_r2 + 2}")

    # =========================================================================
    # SHEET 3: Risiko_Pelanggan
    # =========================================================================
    ws3 = wb.create_sheet("Risiko_Pelanggan")
    _add_banner(
        ws3,
        "Pemantauan Risiko Pelanggan Aktif",
        "Klasifikasi zona otomatis memakai formula Excel. Gunakan filter header untuk menyaring segmen atau zona.",
        8,
    )

    headers3 = [
        "ID Klien",
        "Nama Pelanggan",
        "Segmen",
        "Website Aktif",
        "Skor Telat / 100",
        "Skor Churn / 100",
        "Status Tagihan",
        "Klasifikasi Zona (Otomatis)",
    ]
    _style_table_header(ws3, 4, headers3)

    matrix_rows = payload["risk"]["matrix"]
    zone_counts = {"Zona Kritis": 0, "Waspada Churn": 0, "Risiko Telat": 0, "Zona Aman": 0}
    zone_webs = {"Zona Kritis": 0, "Waspada Churn": 0, "Risiko Telat": 0, "Zona Aman": 0}
    for idx, pt in enumerate(matrix_rows):
        r = 5 + idx
        for col, key in enumerate(("id", "name", "segment"), start=1):
            ws3.cell(r, col, str(pt[key])).data_type = "s"
        c_web = ws3.cell(r, 4, pt["websites"])
        c_web.number_format = int_fmt
        c_x = ws3.cell(r, 5, pt["x"])
        c_y = ws3.cell(r, 6, pt["y"])
        c_x.number_format = dec_fmt
        c_y.number_format = dec_fmt
        ws3.cell(r, 7, pt["status"])
        ws3.cell(
            r,
            8,
            f'=IF(AND(E{r}>=55,F{r}>=55),"Zona Kritis",IF(F{r}>=55,"Waspada Churn",IF(E{r}>=55,"Risiko Telat","Zona Aman")))',
        )
        zone_name = (
            "Zona Kritis" if (pt["x"] >= 55 and pt["y"] >= 55)
            else ("Waspada Churn" if pt["y"] >= 55 else ("Risiko Telat" if pt["x"] >= 55 else "Zona Aman"))
        )
        zone_counts[zone_name] += 1
        zone_webs[zone_name] += int(pt["websites"])
        sheet_caches["xl/worksheets/sheet3.xml"][f"H{r}"] = zone_name
        for col_i in range(1, 9):
            cell = ws3.cell(r, col_i)
            cell.border = cell_border
            if idx % 2 == 1:
                cell.fill = zebra_fill

    end_r3 = max(5, 4 + len(matrix_rows))
    ws3.auto_filter.ref = f"A4:H{end_r3}"
    ws3.freeze_panes = "A5"

    sum_start = end_r3 + 2
    _style_table_header(ws3, sum_start, ["Ringkasan Zona Risiko", "Jumlah Klien", "Total Website"])
    zones = ["Zona Kritis", "Waspada Churn", "Risiko Telat", "Zona Aman"]
    for i, z in enumerate(zones):
        zr = sum_start + 1 + i
        ws3.cell(zr, 1, z).font = Font(name="Calibri", size=10, bold=True, color="FF1C1917")
        c_cnt = ws3.cell(zr, 2, f'=COUNTIF($H$5:$H${end_r3},A{zr})')
        c_web = ws3.cell(zr, 3, f'=SUMIF($H$5:$H${end_r3},A{zr},$D$5:$D${end_r3})')
        c_cnt.number_format = int_fmt
        c_web.number_format = int_fmt
        sheet_caches["xl/worksheets/sheet3.xml"][f"B{zr}"] = zone_counts[z]
        sheet_caches["xl/worksheets/sheet3.xml"][f"C{zr}"] = zone_webs[z]
        for col_i in range(1, 4):
            ws3.cell(zr, col_i).border = cell_border

    # =========================================================================
    # SHEET 4: Ringkasan_Arus_Kas
    # =========================================================================
    ws4 = wb.create_sheet("Ringkasan_Arus_Kas")
    _add_banner(
        ws4,
        "Ringkasan transaksi bulanan",
        "Selisih dan Margin dihitung otomatis melalui formula Excel.",
        5,
    )
    _style_table_header(ws4, 4, ["Bulan", "Pemasukan", "Pengeluaran", "Selisih", "Margin (%)"])
    bars = payload["summary"]["monthly_bars"]
    tot_inc4 = 0.0
    tot_exp4 = 0.0
    for idx, b in enumerate(bars):
        r = 5 + idx
        inc4 = float(b["income"])
        exp4 = float(b["expense"])
        net4 = inc4 - exp4
        tot_inc4 += inc4
        tot_exp4 += exp4
        ws4.cell(r, 1, b["month"])
        c_in = ws4.cell(r, 2, b["income"])
        c_ex = ws4.cell(r, 3, b["expense"])
        c_net = ws4.cell(r, 4, f"=B{r}-C{r}")
        c_mar = ws4.cell(r, 5, f"=IF(B{r}=0,\"\",D{r}/B{r})")
        c_in.number_format = rp_fmt
        c_ex.number_format = rp_fmt
        c_net.number_format = rp_fmt
        c_mar.number_format = pct_fmt
        sheet_caches["xl/worksheets/sheet4.xml"][f"D{r}"] = net4
        sheet_caches["xl/worksheets/sheet4.xml"][f"E{r}"] = (net4 / inc4) if inc4 != 0 else ""
        for col_i in range(1, 6):
            ws4.cell(r, col_i).border = cell_border
            if idx % 2 == 1:
                ws4.cell(r, col_i).fill = zebra_fill

    end_r4 = 4 + len(bars)
    tot_r4 = end_r4 + 1
    tot_net4 = tot_inc4 - tot_exp4
    ws4.cell(tot_r4, 1, "TOTAL").font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
    for col_i, cached_tot in ((2, tot_inc4), (3, tot_exp4), (4, tot_net4)):
        col_let = get_column_letter(col_i)
        c = ws4.cell(tot_r4, col_i, f"=SUM({col_let}5:{col_let}{end_r4})" if bars else 0)
        c.number_format = rp_fmt
        c.font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
        if bars:
            sheet_caches["xl/worksheets/sheet4.xml"][f"{col_let}{tot_r4}"] = cached_tot
    c_tm = ws4.cell(tot_r4, 5, f"=IF(B{tot_r4}=0,\"\",D{tot_r4}/B{tot_r4})")
    c_tm.number_format = pct_fmt
    c_tm.font = Font(name="Calibri", size=10, bold=True, color="FF14532D")
    sheet_caches["xl/worksheets/sheet4.xml"][f"E{tot_r4}"] = (tot_net4 / tot_inc4) if tot_inc4 != 0 else ""
    for col_i in range(1, 6):
        ws4.cell(tot_r4, col_i).fill = total_fill
        ws4.cell(tot_r4, col_i).border = cell_border

    chart4 = BarChart()
    chart4.title = "Pemasukan vs Pengeluaran Bulanan"
    chart4.y_axis.title = "Nominal (Rp)"
    chart4.style = 10
    chart4.height = 10
    chart4.width = 17
    data4 = Reference(ws4, min_col=2, max_col=3, min_row=4, max_row=end_r4)
    cats4 = Reference(ws4, min_col=1, min_row=5, max_row=end_r4)
    chart4.add_data(data4, titles_from_data=True)
    chart4.set_categories(cats4)
    ws4.add_chart(chart4, "G4")
    ws4.freeze_panes = "A5"

    meta = payload["meta"]
    scope = "Lunas" if meta["paid_only"] else "Semua status"
    ws2["A2"] = (f"{meta['start_month']} s.d. {meta['cutoff_date']} · {scope} · "
                 f"{meta['included_rows']} transaksi, termasuk {meta['dummy_rows']} dummy. "
                 "Total D dan G hanya mencakup proyeksi.")
    for ws in (ws1, ws2, ws3, ws4):
        _auto_fit_columns(ws)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return _inject_cached_values(buf, sheet_caches)
