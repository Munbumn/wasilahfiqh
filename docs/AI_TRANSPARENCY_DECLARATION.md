# LEMBAR PERNYATAAN INTEGRITAS AKADEMIK DAN TRANSPARANSI PENGGUNAAN AI
*(Sesuai Ketentuan Pasal 7.1 & 7.2 Panduan Tugas Besar ICT dan Islam)*

**Judul Proyek:** WasilahFiqh — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida  
**Mata Kuliah:** ICT dan Islam — Program Studi Teknik Informatika  
**Fakultas / Institusi:** Fakultas Sains dan Teknologi — UIN Sunan Gunung Djati Bandung  
**Anggota Kelompok:**
1. **Mochamad Fahmi Rizieq** — NIM `1237050074`
2. **Fauzan Ramdhani** — NIM `1237050045`
3. **Fatma Robbaniyah** — NIM `1237050030`  
**Tanggal:** 15 Desember 2026

---

## 1. Pernyataan Kejujuran Ilmiah (*Al-Shidq*)
Saya menyatakan dengan sebenar-benarnya bahwa:
1. Purwarupa perangkat lunak, repositori kode sumber, skenario pengujian, grafik evaluasi, dan laporan ilmiah yang diserahkan merupakan hasil pengerjaan nyata yang dapat direproduksi dan diverifikasi secara langsung.
2. Seluruh angka evaluasi kuantitatif (9/9 unit & RBAC tests; 45 skenario benchmark pada 100 fatwa / 198 *chunks* / 17.860 dimensi FAISS; latensi rata-rata 2,63 ms) merupakan keluaran aktual dari eksekusi `tests/test_wasilahfiqh.py` dan `eval/run_benchmark.py` tanpa manipulasi data.
3. Seluruh nomor Fatwa MUI & DSN-MUI, ayat Al-Qur'an, Hadis, dan Kaidah Fikih telah diverifikasi terhadap arsip resmi (`mui.or.id` & `dsnmui.or.id`), dilengkapi 2 salinan PDF resmi verbatim DSN-MUI di `data/pdfs/`.

---

## 2. Deklarasi Keterbukaan Penggunaan AI Asisten (*AI Transparency Declaration*)
Sesuai Pasal 7.2 Panduan Tugas Besar, berikut atribusi keterbukaan pemanfaatan AI generatif dalam pengerjaan proyek ini:

| Komponen Proyek | Peran AI Asisten | Peran & Verifikasi Mahasiswa |
| :--- | :--- | :--- |
| **Arsitektur & Implementasi Kode** | Membantu penulisan *boilerplate* modul Python (Starlette REST API, FAISS+BM25, Guardrail Syariah, RBAC Ustadz, dan UI Streamlit Mode Terang/Gelap). | Menetapkan desain peran & tampilan, meninjau seluruh logika kode, melakukan uji coba langsung di browser, melaporkan dan memverifikasi perbaikan bug UI/fungsional. |
| **Kurasi 100 Fatwa MUI & PDF** | Membantu penataan format JSON terstruktur dan skrip pengunduhan PDF resmi. | Memverifikasi kesesuaian nomor fatwa, tahun, lembaga, dalil syariah, dan keutuhan 2 PDF verbatim DSN-MUI. |
| **Evaluasi & Pengujian** | Membantu penyusunan skrip benchmark otomatis (`eval/run_benchmark.py`), unit test (`tests/test_wasilahfiqh.py`), dan generator grafik (`scripts/generate_charts.py`). | Menjalankan seluruh pengujian secara langsung dan memastikan konsistensi hasil pada laporan ilmiah. |
| **Laporan Ilmiah IEEE & Dokumentasi** | Membantu penyusunan draf format IEEE, skrip demo, dan penyuntingan bahasa akademis. | Melengkapi identitas, meninjau argumen etika syariah, dan mempertanggungjawabkan seluruh karya pada sidang presentasi. |

---

**Tanda Tangan Tim Mahasiswa,**

1. **Mochamad Fahmi Rizieq** (NIM: `1237050074`)
2. **Fauzan Ramdhani** (NIM: `1237050045`)
3. **Fatma Robbaniyah** (NIM: `1237050030`)
