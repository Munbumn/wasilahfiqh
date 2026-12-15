# PROPOSAL PROYEK TUGAS BESAR (MILESTONE 1 — MINGGU KE-9)
## WasilahFiqh: Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida untuk Mitigasi Halusinasi Teks Keagamaan

**Mata Kuliah:** ICT dan Islam  
**Program Studi:** Teknik Informatika — Fakultas Sains dan Teknologi  
**Institusi:** UIN Sunan Gunung Djati Bandung  
**Tahun Akademik:** 2026/2027  
**Pilihan Topik:** Topik A — Pembangunan Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida  
**Tim Pelaksana Proyek (3 Mahasiswa):**
1. **Mochamad Fahmi Rizieq** (`1237050074`) — *Project Leader, Lead Software/AI Engineer & Sharia Compliance Analyst*
2. **Fauzan Ramdhani** (`1237050045`) — *Data Engineer (Kurasi 100 Fatwa MUI & Indeks FAISS) & Quality Assurance*
3. **Fatma Robbaniyah** (`1237050030`) — *UI/UX Designer, Sharia Ethics Reviewer & Technical Writer*

---

## 1. Latar Belakang dan Urgensi Masalah
Penggunaan *Large Language Models* (LLM) generatif umum untuk mencari hukum Islam (fikih) menghadapi tiga ancaman etis dan epistemologis utama:
1. **Halusinasi Teks Keagamaan:** LLM cenderung mengarang nomor fatwa, mencampuradukkan ayat Al-Qur'an/Hadis, atau merumuskan hukum tanpa dasar rujukan otoritatif.
2. **Distorsi Otoritas Keulamaan:** Jawaban mesin yang terdengar meyakinkan berisiko diperlakukan seolah-olah fatwa mufti independen, padahal AI tidak memiliki *ahliyah* (kapasitas keilmuan & tanggung jawab moral syar'i).
3. **Ketiadaan Mekanisme *Tabayyun* & Eskalasi Ahli:** Sistem tanya-jawab generik umumnya tidak membatasi jawaban pada korpus fatwa terkurasi, tidak memiliki penolakan aman (*abstention*) untuk topik di luar korpus, dan tidak menyediakan jalur verifikasi ulama (*Human-in-the-Loop*).

**WasilahFiqh** hadir sebagai solusi rekayasa perangkat lunak berbasis **Model Fatwa Hibrida** yang memosisikan AI semata-mata sebagai **instrumen bantu penelusuran (*wasilah*)** atas **100 Fatwa Resmi MUI & DSN-MUI**, dilengkapi *Guardrail* Maqashid Syariah eksplisit dalam kode program, pelacakan sitasi (*Source Citation Tracking*), serta antrean verifikasi ahli (*Human-in-the-Loop*) terproteksi role khusus Ustadz.

---

## 2. Rumusan Masalah
1. Bagaimana merancang pipeline *Retrieval-Augmented Generation* (RAG) hibrida berbasis indeks vektor **FAISS** (`IndexFlatIP`) dan **BM25** atas korpus **100 Fatwa MUI & DSN-MUI** (termasuk ekstraksi PDF resmi via PyMuPDF) agar menghasilkan penelusuran rujukan yang presisi beserta nomor halaman?
2. Bagaimana mengimplementasikan prinsip *Maqashid Syariah* (*Hifz al-Din*, *Hifz al-Aql*) dan *Digital Tabayyun* secara eksplisit dalam kode melalui mekanisme *abstention* anti-halusinasi, deteksi kasus ijtihad sensitif, dan verifikasi integritas sitasi?
3. Bagaimana membangun alur kerja *Human-in-the-Loop* (HITL) dengan autentikasi role khusus Ustadz (*anti-spoofing*) dan *Verified Knowledge Cache* yang terintegrasi dengan antarmuka web modern bergaya *conversational AI*?

---

## 3. Tujuan dan Ruang Lingkup Korpus
- **Tujuan:** Menghasilkan purwarupa kerja nyata **WasilahFiqh** (REST API Starlette + Swagger UI OpenAPI 3.0 + antarmuka web Streamlit Mode Terang/Gelap + SQLite HITL) yang teruji secara fungsional, etis, dan kuantitatif.
- **Ruang Lingkup Korpus:** **100 Fatwa Resmi MUI & DSN-MUI** (tahun 2000–2023) mencakup 4 klaster utama — (1) Akad Dasar & Perbankan Syariah, (2) Ekonomi Digital, Fintech, HKI Software & E-Commerce, (3) Pasar Modal, Sukuk & Asuransi Syariah, serta (4) Zakat, Wakaf, Kesehatan & Etika Media Sosial — ditambah **2 dokumen PDF resmi verbatim DSN-MUI** (No. 116/2017 & No. 117/2018, 26 halaman) yang diindeks menjadi **198 *chunks*** (17.860 dimensi vektor FAISS).

---

## 4. Landasan Syariat dan Pemetaan Maqashid Syariah ke Kode Program

| Prinsip / Dalil Syariah | Rujukan Otoritatif | Implementasi Eksplisit dalam Kode Program |
| :--- | :--- | :--- |
| **Hifz al-Din** (Penjagaan Kemurnian Agama) | **QS. An-Nahl (16): 43** (*Perintah bertanya kepada ahli ilmu*) | `backend/sharia_guardrails.py`: Deteksi otomatis kasus ijtihad sensitif (talak, waris, takfir, nikah khusus, aborsi) untuk menolak fatwa otonom AI & mengeskalasi ke antrean Ustadz (`ESCALATED_SENSITIVE`), disertai penafian wajib *Wasilah*. |
| **Hifz al-Aql** (Penjagaan Nalar Publik) | **QS. Al-Isra (17): 36** & **HR. Muslim No. 5** | `backend/sharia_guardrails.py` & `backend/rag_service.py`: *Similarity Threshold Abstention* ($\tau = 0{,}25$) yang menolak mengarang jawaban untuk kueri di luar korpus (`ABSTAINED_NO_REFERENCE`). |
| **Digital Tabayyun & Sanad** | **QS. Al-Hujurat (49): 6** | `backend/citation_tracker.py`: Kewajiban tag `[FATWA_ID, hlm. X]`, verifikasi anti-sitasi fiktif, dan panel *Tabayyun* kutipan asli (*verbatim*). |
| **Amanah & Otoritas Verifikator (HITL)** | **QS. An-Nisa (4): 58** | `backend/auth.py` & `backend/hitl_db.py`: Autentikasi *Bearer Token* role khusus Ustadz yang mengunci nama verifikator sesuai akun login + *Verified Knowledge Cache*. |
| **Kaidah Fikih Muamalah** | *Al-ashlu fil mu'amalah al-ibahah* & *La dharar wa la dhirar* | Kerangka kurasi 100 Fatwa MUI & DSN-MUI yang bebas riba, gharar, maysir, tadlis, dan dharar. |

---

## 5. Arsitektur Sistem
*(Visualisasi resolusi tinggi tersedia pada `docs/figures/fig1_architecture.png`)*

```mermaid
flowchart TD
    U["Pengguna / Mahasiswa"] --> UI["UI Web Streamlit (Gemini Style · Palet UIN SGD)"]
    UI --> API["REST API Starlette + Swagger /docs"]
    API --> META{"Pertanyaan Korpus / Audit Etika?"}
    META -- "Ya" --> TRANS["Jawaban Transparansi Langsung dari Backend"]
    META -- "Tidak" --> VC{"Cek Verified Cache (HITL)?"}
    VC -- "Cocok" --> OUT["Respons Terverifikasi Ulama + Log Audit"]
    VC -- "Tidak" --> SENS{"Guardrail 1: Topik Sensitif?"}
    SENS -- "Ya" --> ESC["Eskalasi Otomatis ke Antrean HITL"]
    SENS -- "Tidak" --> RET["Hybrid Retrieval: FAISS IndexFlatIP + BM25 (100 Fatwa)"]
    RET --> THR{"Guardrail 2: Skor >= 0.25?"}
    THR -- "Tidak" --> ABS["Abstention Anti-Halusinasi + Tiket HITL"]
    THR -- "Ya" --> LLM["Grounded Generator + Verifikasi Sitasi Sanad"]
    LLM --> LOG["SQLite Audit Trail & HITL Queue"]
    LOG --> OUT
    UST["Role Khusus Ustadz (Login via ☰)"] --> HITL["Panel Verifikator HITL"]
    HITL --> LOG
```

---

## 6. Rancangan Dataset Evaluasi & Jadwal Pelaksanaan
- **Dataset Uji (`eval/test_questions.json`):** **45 skenario uji** (35 pertanyaan *In-Domain*, 5 pertanyaan *Out-of-Domain*, dan 5 pertanyaan *Sensitif HITL*) + **9 kasus uji unit & RBAC API** (`tests/test_wasilahfiqh.py`).
- **Jadwal Milestone:**
  - **Minggu ke-9 (Milestone 1):** Proposal, pemetaan dalil syariah, dan kurasi korpus Fatwa MUI/DSN-MUI.
  - **Minggu ke-12 (Milestone 2):** Pembangunan backend RAG (FAISS+BM25), Guardrail Syariah, RBAC Ustadz HITL, REST API Swagger, dan UI Streamlit.
  - **Minggu ke-15 (Milestone 3):** Benchmark 45 skenario uji, grafik publikasi, finalisasi repositori GitHub, Laporan Ilmiah IEEE (8–12 halaman), Deklarasi Transparansi AI, dan Video Demo 1080p (7–10 menit).
