"# kelompok-ipsd-C" 
# Earthquake Monitoring Pipeline — IPSD Final Project

## Ringkasan Proyek
Proyek akhir mata kuliah IPSD ini membangun pipeline data gempa bumi end-to-end berbasis **USGS GeoJSON API**, **PySpark (Google Colab)**, **Supabase PostgreSQL (Session Pooler IPv4)**, **GitHub**, dan **Streamlit**. Data diambil menggunakan rentang waktu UTC (`starttime` dan `endtime`), melewati *quality gate* (pemisahan data bersih dan karantina) serta *enrichment*, lalu dimuat secara idempoten (`UPSERT`) ke project Supabase terpisah (`earthquake-final-ipsd`) beserta tabel ringkasan multidimensi (`earthquakes_summary_magnitude`, `earthquakes_summary_depth`, `earthquakes_summary_geo`, `earthquakes_summary_time`) dan log eksekusi `pipeline_run_audit`. Hasil akhirnya divisualisasikan pada dashboard Streamlit untuk memantau sebaran magnitudo, kedalaman, lokasi, tren waktu, dan status proses.

## Tim & Pembagian Peran
- **Role 1 — Naufal Inas Dzaki (L200240137):** Merancang parameterisasi window UTC, ekstraksi API, chunking/pagination, flattening JSON mentah, dan normalisasi tipe Python.
- **Role 2 — Cheeta Revo (L200240133):** Mengimplementasikan quality gate/aturan quarantine PySpark, feature engineering, agregasi multi-tabel, DDL Supabase, upsert yang idempotent, dan run-audit logging.
- **Role 3 — Meliana Chandria Saputri (L200240093):** Membangun aplikasi Streamlit multi-filter, visualisasi Plotly, peta geospasial, struktur repository GitHub, dan deployment Streamlit Cloud Secrets.
- **Role 4 — Bersama:** Merancang diagram arsitektur end-to-end, melakukan pengujian QA idempotency/edge-case, menyintesis insight analitik, dan menyunting laporan teknis akhir.

## Catatan Perubahan (Changelog)
- Penyesuaian tabel ringkasan: skrip *starter* / *practice* merujuk ke `public.earthquakes_summary`, sedangkan skema proyek akhir menggunakan `public.earthquakes_summary_magnitude` (beserta tabel ringkasan lain dan `public.pipeline_run_audit`) untuk menghindari error `UndefinedTable`.
