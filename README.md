<p align="center">
  <img src="assets/logo_wasilahfiqh.png" alt="Logo WasilahFiqh" width="84" />
</p>

# WasilahFiqh — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida

**Proyek Tugas Besar Mata Kuliah ICT dan Islam — Program Studi Teknik Informatika**  
**Fakultas Sains dan Teknologi — UIN Sunan Gunung Djati Bandung (Topik A)**  
**🌐 Website Live (Deployed):** https://wasilahfiqh.streamlit.app/  
**📦 Repositori GitHub:** https://github.com/Munbumn/wasilahfiqh

### 👥 Tim Pengembang
| No | Nama Mahasiswa | NIM | Peran |
| :---: | :--- | :---: | :--- |
| 1 | **Mochamad Fahmi Rizieq** | `1237050074` | Project Leader, Lead Software/AI Engineer & Sharia Compliance Analyst |
| 2 | **Fauzan Ramdhani** | `1237050045` | Data Engineer (Kurasi 100 Fatwa MUI & FAISS) & Quality Assurance |
| 3 | **Fatma Robbaniyah** | `1237050030` | UI/UX Designer, Sharia Ethics Reviewer & Technical Writer |

**WasilahFiqh** adalah purwarupa asisten penelusuran fatwa berbasis *Retrieval-Augmented Generation* (RAG) yang memosisikan kecerdasan buatan secara proporsional sebagai **instrumen bantu penelusuran (*wasilah*)**, bukan mufti independen. Sistem ini memitigasi halusinasi teks keagamaan melalui indeks vektor hibrida **FAISS (`IndexFlatIP`) + BM25** atas **100 Fatwa Resmi MUI & DSN-MUI** (plus 2 salinan PDF resmi verbatim DSN-MUI), **Guardrail Maqashid Syariah** eksplisit dalam kode (*Hifz al-Din* & *Hifz al-Aql*), **Source Citation Tracking** (*Digital Tabayyun*), serta **Human-in-the-Loop (HITL)** terproteksi *Role-Based Access Control* khusus Ustadz.

---

## ✨ Fitur Utama & Pemetaan Etika Islam dalam Kode

| Fitur Teknis | Modul Kode | Korelasi Etika Islam & Maqashid Syariah |
| :--- | :--- | :--- |
| **Hybrid Vector Retrieval (FAISS `IndexFlatIP` + BM25)** | `backend/vector_store.py`, `backend/text_utils.py` | Pencarian akurat atas **100 Fatwa MUI/DSN-MUI** (198 *chunks*, 17.860 dimensi) + dukungan ekstraksi PDF (`pymupdf`). |
| **Guardrail Anti-Halusinasi (*Threshold Abstention*)** | `backend/sharia_guardrails.py` | **Hifz al-Aql** & **QS. Al-Isra: 36** — Menolak mengarang jawaban bila skor relevansi `< 0.25` (`ABSTAINED_NO_REFERENCE`). |
| **Deteksi Topik Sensitif / Ijtihad Personal** | `backend/sharia_guardrails.py` | **Hifz al-Din** & **QS. An-Nahl: 43** — Menahan jawaban otonom pada isu talak, waris, takfir, nikah khusus, & aborsi lalu mengeskalasi ke antrean Ustadz (`ESCALATED_SENSITIVE`). |
| **Source Citation Tracking & Verifikasi Sanad** | `backend/citation_tracker.py` | **Digital Tabayyun** (**QS. Al-Hujurat: 6**) — Mewajibkan sitasi `[FATWA_ID, hlm. X]`, mendeteksi sitasi fiktif, dan menampilkan teks asli (*verbatim*). |
| **Role-Based Human-in-the-Loop (HITL) & Verified Cache** | `backend/auth.py`, `backend/hitl_db.py` | **Model Fatwa Hibrida** — Login khusus Ustadz (*Bearer Token*, nama verifikator terkunci sesuai akun) untuk menyetujui/mengoreksi tiket ke *Verified Knowledge Cache*. |
| **Transparansi Korpus & Audit Etika via Percakapan** | `backend/rag_service.py` | **Prinsip Amanah** — Pengguna dapat langsung menanyakan daftar 100 korpus fatwa dan statistik audit etika sistem melalui chat. |
| **Antarmuka Bergaya Gemini (Palet UIN SGD)** | `frontend/app.py`, `assets/logo_wasilahfiqh.svg` | Mode Terang & Mode Gelap, palet Biru (`#127ec6`), Hijau Daun (`#85c441`), & Perunggu (`#928371`), manajemen sesi percakapan tunggal di *Terbaru*. |

---

## 🏗️ Arsitektur Sistem & Arsitektur Dependensi

![Arsitektur Sistem WasilahFiqh](docs/figures/fig1_architecture.png)

### Arsitektur Dependensi Perangkat Lunak
```mermaid
graph TD
    UI["Frontend Layer<br/>streamlit · altair · pandas · requests"] --> API["API & Auth Layer<br/>starlette · uvicorn · pydantic · pydantic-settings"]
    UI -. "Mode Terintegrasi" .-> SVC["Core RAG & Sharia Service<br/>sharia_guardrails · citation_tracker · rag_service"]
    API --> SVC
    SVC --> VS["Hybrid Retrieval Layer<br/>faiss-cpu · numpy · scipy"]
    SVC --> PDF["Document Ingestion Layer<br/>pymupdf (fitz)"]
    SVC --> DB["Persistence, HITL & Multi-User Chat<br/>sqlite3 (built-in)"]
    SVC --> LLM["Grounded LLM Adapter<br/>local_extractive · google-genai · groq"]
```

| Lapisan | Dependensi Utama | Peran Teknis |
| :--- | :--- | :--- |
| **Presentation (UI)** | `streamlit`, `requests`, `pandas`, `altair` | Antarmuka web bergaya Gemini (Mode Terang & Gelap), histori chat persisten, diskusi multi-pengguna & Panel Ustadz. |
| **API & Validation** | `starlette`, `uvicorn`, `pydantic`, `pydantic-settings`, `python-multipart` | Server REST API ASGI, validasi kontrak skema JSON, unggah PDF, & dokumentasi OpenAPI 3.0 (`/docs`). |
| **Vector & Lexical Search** | `faiss-cpu`, `numpy`, `scipy` | Indeks vektor kosinus `faiss.IndexFlatIP` (17.860 dimensi) + pembobotan leksikal BM25. |
| **PDF Ingestion** | `pymupdf` | Ekstraksi teks PDF Fatwa resmi MUI/DSN-MUI dengan pelestarian nomor halaman. |
| **Persistence & Security** | `sqlite3`, `hashlib`, `hmac`, `secrets` | Persistensi antrean HITL, *Verified Cache*, histori chat lintas pengguna, audit trail, & token RBAC Ustadz. |
| **LLM Generation** | `google-genai`, `groq` *(opsional)* | Adaptor LLM cloud dengan *Strict Grounding* + *fallback* deterministik `local_extractive` (0% halusinasi). |

> Dokumentasi endpoint lengkap dengan contoh payload Request/Response tersedia di [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md) dan interaktif di `/docs` (Swagger UI).

---

## 📁 Struktur Repositori

```text
c:\ictproject\
├── assets/
│   ├── logo_wasilahfiqh.svg       # Logo vektor minimalis WasilahFiqh
│   └── logo_wasilahfiqh.png       # Logo PNG transparan 512×512
├── backend/
│   ├── api.py                     # REST API Starlette ASGI + Swagger UI (/docs)
│   ├── auth.py                    # Autentikasi & kontrol akses role khusus Ustadz (HITL)
│   ├── citation_tracker.py        # Pelacakan & verifikasi integritas sitasi (Sanad/Tabayyun)
│   ├── config.py                  # Konfigurasi .env (Pydantic Settings)
│   ├── hitl_db.py                 # SQLite: Antrean HITL, Verified Cache, Audit Log
│   ├── llm_client.py              # Adapter Gemini, Groq, & Local Grounded Extractive
│   ├── openapi_spec.py            # Generator OpenAPI 3.0 & Swagger UI
│   ├── pdf_ingestor.py            # Ekstraksi PDF Fatwa (PyMuPDF) & korpus JSON
│   ├── rag_service.py             # Orkestrator RAG + Transparansi Korpus & Audit Etika
│   ├── schemas.py                 # Skema kontrak Pydantic v2
│   ├── sharia_guardrails.py       # Guardrail Hifz al-Din, Hifz al-Aql, & Penafian Wasilah
│   ├── text_utils.py              # Normalisasi teks Indonesia & transliterasi fikih
│   └── vector_store.py            # Hybrid FAISS (IndexFlatIP) + BM25
├── frontend/
│   └── app.py                     # UI Streamlit bergaya Gemini (Mode Terang & Gelap)
├── data/
│   ├── corpus/fatwa_corpus.json   # 100 Fatwa MUI & DSN-MUI terverifikasi
│   └── pdfs/                      # 2 Salinan PDF resmi DSN-MUI (26 halaman verbatim)
├── eval/
│   ├── test_questions.json        # 45 skenario benchmark (35 In-Domain, 5 OOD, 5 Sensitif)
│   ├── run_benchmark.py           # Skrip evaluasi kuantitatif otomatis
│   └── results/                   # benchmark_details.csv & benchmark_summary.md
├── scripts/
│   ├── build_index.py             # CLI pembangunan ulang indeks FAISS
│   ├── download_official_pdfs.py  # Pengunduh salinan resmi PDF DSN-MUI
│   ├── expand_corpus_to_100.py    # Skrip kurasi 100 fatwa resmi
│   ├── generate_charts.py         # Generator grafik publikasi 300 DPI (fig1–fig3)
│   └── export_ieee_pdf.py         # Generator Laporan IEEE & Proposal PDF siap cetak
├── tests/
│   └── test_wasilahfiqh.py        # 9 pengujian unit, RBAC, & integrasi REST API
├── docs/
│   ├── PROPOSAL_MILESTONE_1.md
│   ├── LAPORAN_IEEE_TEMPLATE.md
│   ├── Laporan_IEEE_WasilahFiqh.pdf
│   ├── SLIDE_PRESENTASI.md
│   ├── SKRIP_VIDEO_DEMO.md
│   ├── PANDUAN_TANYA_JAWAB_SIDANG.md
│   ├── AI_TRANSPARENCY_DECLARATION.md
│   └── figures/                   # fig1_architecture, fig2_score_distribution, fig3_benchmark_metrics
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🚀 Panduan Instalasi dan Menjalankan Aplikasi

### 1. Instalasi Dependensi
Pastikan Python **3.10+** terpasang, lalu jalankan:
```powershell
pip install -r requirements.txt
```

### 2. Konfigurasi Lingkungan (`.env`)
Salin `.env.example` menjadi `.env`:
```powershell
copy .env.example .env
```
- **Mode Offline Default (`local_extractive`):** Langsung berjalan tanpa API key (0% halusinasi, latensi ~2.6 ms).
- **Mode Cloud LLM (Opsional):** Isi `GEMINI_API_KEY` atau `GROQ_API_KEY` di `.env`.
- **Akun Login Role Ustadz (di menu `☰` sebelah kanan logo):**
  - Username: `ustad` | Password: `password` | Nama Verifikator: `Admin`

### 3. Bangun Indeks Vektor FAISS
```powershell
python scripts/build_index.py
```

### 4. Jalankan Aplikasi
- **Terminal 1 (REST API + Dokumentasi Swagger `/docs`):**
  ```powershell
  uvicorn backend.api:app --host 127.0.0.1 --port 8000
  ```
- **Terminal 2 (Antarmuka Web Streamlit):**
  ```powershell
  streamlit run frontend/app.py
  ```
*(Atau cukup jalankan `streamlit run frontend/app.py` untuk mode terintegrasi 1 perintah.)*

---

## 📡 Dokumentasi Ringkas REST API (`/docs` Swagger UI)

| Method | Endpoint | Auth | Deskripsi |
| :---: | :--- | :---: | :--- |
| `GET` | `/health` | Publik | Cek status server & jumlah fatwa/chunk FAISS |
| `GET` | `/docs` & `/openapi.json` | Publik | Dokumentasi interaktif Swagger UI & skema OpenAPI 3.0 |
| `POST` | `/api/v1/ask` | Publik | Tanya fikih (RAG + Guardrail + Sitasi + Transparansi Korpus/Audit) |
| `POST` | `/api/v1/auth/ustadz/login` | Publik | Login role khusus Ustadz (mengembalikan Bearer Token) |
| `POST` | `/api/v1/auth/ustadz/logout` | Bearer | Logout sesi role Ustadz |
| `POST` | `/api/v1/hitl/escalate` | Publik | Eskalasi manual pertanyaan pengguna ke antrean Ustadz |
| `GET` | `/api/v1/hitl/queue` | Publik | Daftar tiket antrean HITL (`PENDING`/`APPROVED`/`CORRECTED`/`REJECTED`) |
| `POST` | `/api/v1/hitl/{ticket_id}/review` | **Bearer (Ustadz)** | Keputusan verifikasi Ustadz (nama verifikator dikunci sesuai akun) |
| `GET` | `/api/v1/corpus/documents` | Publik | Daftar 100 dokumen fatwa terindeks di FAISS |
| `POST` | `/api/v1/corpus/upload-pdf` | Publik | Unggah PDF Fatwa MUI resmi & re-index FAISS |
| `GET` | `/api/v1/audit/stats` & `/logs` | Publik | Statistik kepatuhan etika syariah & log audit |

---

## 🧪 Pengujian & Hasil Evaluasi Aktual (45 Skenario Uji)

```powershell
python -m unittest tests/test_wasilahfiqh.py -v
python eval/run_benchmark.py
```

| Metrik Evaluasi | Nilai Aktual | Keterangan |
| :--- | :---: | :--- |
| Unit, RBAC & Multi-User Interaction Tests | **10/10 OK (100%)** | RAG, Abstention, Sensitive HITL, Sitasi Palsu, RBAC `403`/`401`/`200`, Histori & Diskusi |
| In-Domain Top-1 Retrieval Accuracy | **100,0% (35/35)** | Skor hibrida rentang `0,477–0,763` |
| Citation Verification Rate (Sanad) | **100,0% (35/35)** | 0 sitasi fiktif |
| Out-of-Domain Abstention Accuracy | **100,0% (5/5)** | Skor `<= 0,105` (< threshold `0,25`) |
| Sensitive HITL Escalation Recall | **100,0% (5/5)** | Talak, waris, takfir, nikah siri, aborsi |
| Rata-rata / P95 Latensi (198 chunks) | **2,63 ms / 3,78 ms** | Mode lokal FAISS + BM25 |

---

## 📜 Integritas Akademik & Transparansi AI
Lembar Pernyataan Kejujuran Ilmiah (*Al-Shidq*) dan Deklarasi Transparansi Penggunaan AI (Pasal 7.1–7.2 Panduan Tugas Besar) tersedia di [`docs/AI_TRANSPARENCY_DECLARATION.md`](docs/AI_TRANSPARENCY_DECLARATION.md).
