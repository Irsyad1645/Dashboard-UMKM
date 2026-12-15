# YusufTech Cloud — Financial & Risk Analytics Suite

Dashboard analitik keuangan, Break-Even Point (BEP), proyeksi profit, simulasi target, dan pemantauan risiko jatuh tempo & churn pelanggan untuk layanan web hosting & domain berbasis **Streamlit**.

## Struktur Folder

```text
Dashboard/
├── .streamlit/
│   └── config.toml                          # Tema Botanical Pine & Warm Marigold & batas upload
├── streamlit_app.py                         # Entry point utama Streamlit (untuk deployment via GitHub)
├── requirements.txt                         # Daftar dependensi Python root untuk Streamlit Community Cloud
├── streamlit_components/                    # Modul UI, state, & visualisasi Streamlit
│   ├── __init__.py
│   ├── state.py                             # Adapter logika backend, validasi upload, & cache Streamlit
│   ├── styles.py                            # Desain sistem Botanical Pine & Warm Marigold (+ Mode Gelap)
│   ├── charts.py                            # Visualisasi interaktif Altair (BEP, Matriks Risiko, Proyeksi, Donut)
│   └── tabs.py                              # Render 5 tab dashboard & modal Panduan Owner
├── backend/                                 # Modul inti analitik, parser Excel/CSV, & generator laporan
│   ├── data_service.py                      # Generator template Excel, parser upload, & kalkulasi metrik dinamis
│   ├── analytics_service.py                 # Proyeksi dan skor risiko pelanggan
│   ├── report_builder.py                    # Generator laporan Excel interaktif (4 sheet + formula + grafik)
│   ├── test_dashboard.py                    # Unit test analitik, data, dan laporan
│   └── Data_Transaksi_YusufTech_300_Updated.xlsx  # Dataset utama transaksi
└── README.md
```

## Deploy ke Streamlit Community Cloud via GitHub

1. Push seluruh isi folder `Dashboard/` ke repository GitHub Anda (pastikan `streamlit_app.py`, `requirements.txt`, `.streamlit/config.toml`, `streamlit_components/`, dan `backend/` ikut ter-commit).
2. Buka [share.streamlit.io](https://share.streamlit.io) lalu pilih **New app**.
3. Pilih repository, branch, dan atur **Main file path** ke `streamlit_app.py`.
4. Klik **Deploy**. Streamlit Community Cloud akan membaca `requirements.txt` dan `.streamlit/config.toml` secara otomatis.

## Alur Template & Laporan Excel

1. Klik **Download Template Excel** di sidebar untuk mengunduh `Template_Transaksi_YusufTech.xlsx` yang sudah dilengkapi dropdown (`PT`/`Perorangan`/`Lainnya`, `Paid`/`Unpaid`), formula jatuh tempo otomatis (`Due_Date = Date + 7`), referensi harga domain, dan panduan pengisian.
2. Isi transaksi pemasukan & pengeluaran, lalu unggah melalui **Upload File Transaksi** di sidebar. Dashboard otomatis menghitung ulang metrik dari file unggahan.
3. Klik **Download Laporan Lengkap (.xlsx)** di tab **BEP & Proyeksi Profit** untuk mengunduh `Laporan_Interaktif_YusufTech.xlsx` berisi 4 sheet lengkap dengan formula simulasi BEP dan grafik bawaan Excel.

## Cara Membaca Angka

- Dashboard dan laporan memakai pembaca transaksi yang sama. File utama dibaca langsung dari folder `backend/`. Sheet ringkasan dan prediksi lama tidak dijumlahkan kembali.
- Batas bawaan adalah akhir bulan terakhir yang sudah selesai di WIB, paling jauh akhir bulan terakhir dalam data. Opsi **Sertakan bulan berjalan** menerima transaksi hingga hari ini. Bulan di antara dua bulan transaksi tanpa catatan dihitung nol. Setiap baris memakai tanggal transaksi.
- **Keuangan hanya lunas** memilih transaksi berstatus `Paid` sampai batas periode, tetap berdasarkan tanggal transaksi. Pembayaran yang tercatat setelah batas itu diperlakukan belum lunas. Ini bukan rekonsiliasi arus kas per tanggal bank. Tagihan dan skor risiko tetap melihat semua status.
- Pada data bawaan, banyak transaksi berlabel `Dummy`. Periksa jumlah yang tampil di atas panel. Untuk evaluasi usaha, gunakan file transaksi yang sudah diverifikasi.
- Status dan jumlah website mengikuti `Data_Pelanggan` melalui `Customer_ID`. Untuk ID yang tidak ada di master, status aktif berlaku bila tagihan terakhir berjarak paling lama 60 hari dari batas periode. Tanpa ID, pelanggan dikelompokkan berdasarkan nama.
- Skor telat adalah persentase keterlambatan untuk tagihan dengan hasil diketahui, dinaikkan ke 100 jika ada tunggakan. Skor churn adalah jumlah hari sejak tagihan terakhir dibagi 60, dikalikan 100 dan dibatasi hingga 100. Keduanya indikator untuk peninjauan manual, dengan ambang 55. Tanpa riwayat, skor awal 0. Aturan ini mengasumsikan siklus bulanan.
- Proyeksi hybrid adaptif mengevaluasi kandidat model secara kausal (damped Holt trend + EWMA biaya, rata-rata 6 bulan, dan musiman kuartal) dengan validasi satu langkah ke depan pada data sebelum periode yang diprediksi. Pembanding OLS memakai tren langsung selisih pemasukan dan biaya, dan hasil uji juga dibandingkan terhadap Naive Forecast. Baik R² latih maupun R² uji menggunakan skema satu langkah ke depan pada jendela waktu yang terpisah. R² uji negatif menandakan galat kuadrat melebihi pembanding rata-rata periode uji. Evaluasi ini belum mengukur akurasi ramalan 12 bulan sekaligus.
- Simulasi menghitung pendapatan hosting dan domain dikurangi ISP dan biaya lain tetap. Harga awal domain memakai rata-rata `Harga_Domain` positif. Setiap baris pemasukan dengan `Harga_Domain` positif atau kata “Domain” di `Service` dihitung sekali untuk menentukan rata-rata transaksi bulanan selama maksimal enam bulan terakhir. Jika harga tidak tercatat, isi harga per domain di panel simulasi.
- Jika jumlah awal transaksi domain 0, mengubah harga ke nilai positif memulai simulasi dengan 1 transaksi per bulan. Atur jumlah di Parameter 02. Pilihan manual, termasuk 0, tetap berlaku saat harga berubah. Riwayat transaksi tidak berubah.
- Biaya lain memakai rata-rata hingga enam bulan, termasuk modal domain. Gunakan nama layanan `ISP`, `Internet`, `Biaya ISP`, `Biaya Internet` atau `Internet (nama paket)` untuk memisahkan biaya ISP utama. Periksa asumsi tersebut sebelum memakai simulasi.
- Excel menyalin proyeksi ke sheet `Aktual_vs_Prediksi`. Perubahan sel input kuning pada sheet simulasi berlaku untuk skenario Excel saja. Unduh ulang setelah mengubah filter atau horizon di aplikasi.

## Unggahan Data

Unggah file Excel (`.xlsx`) atau CSV (`.csv`) maksimal 10 MB. Ganti atau hapus contoh pada template. Gunakan format tanggal `YYYY-MM-DD` dan nominal positif. CSV tanpa `Transaction_Type` dianggap pemasukan dan tanpa kolom `Status` dianggap lunas. Untuk transaksi campuran, gunakan `Income` atau `Expense` serta `Paid` atau `Unpaid`.

File unggahan diproses langsung di memori sesi (`st.session_state`) tanpa memerlukan database lokal maupun REST API terpisah.

## Pengujian

Dari folder `backend/` jalankan `python -m unittest -v test_dashboard`. Tes menggunakan workbook contoh asli dan database sementara.
