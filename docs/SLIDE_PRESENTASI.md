# DECK SLIDE PRESENTASI SIDANG & GELAR KARYA (10 SLIDE)
## WasilahFiqh — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida

*(Dapat langsung disalin ke PowerPoint / Google Slides / Canva menggunakan palet resmi UIN Sunan Gunung Djati Bandung: Biru `#127ec6`, Hijau Daun `#85c441`, Perunggu `#928371`, Putih `#ffffff` + logo `assets/logo_wasilahfiqh.png`.)*

---

### Slide 1 — Judul
- **Logo:** `assets/logo_wasilahfiqh.png`
- **Judul:** **WasilahFiqh** — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida
- **Subjudul:** Mitigasi Halusinasi Teks Keagamaan Berbasis FAISS–BM25 RAG, Maqashid Syariah, dan Human-in-the-Loop
- **Tim Penyusun:**
  - **Mochamad Fahmi Rizieq** (`1237050074`)
  - **Fauzan Ramdhani** (`1237050045`)
  - **Fatma Robbaniyah** (`1237050030`)
- **Program Studi:** Teknik Informatika — Fakultas Sains dan Teknologi, UIN Sunan Gunung Djati Bandung | MK ICT dan Islam (Topik A)
- **Web Live:** https://wasilahfiqh.streamlit.app/ | **GitHub:** https://github.com/Munbumn/wasilahfiqh

---

### Slide 2 — Latar Belakang & Urgensi Masalah
- **Masalah 1 — Halusinasi LLM:** Model bahasa umum rentan mengarang nomor fatwa, ayat, atau hukum syariat.
- **Masalah 2 — Distorsi Otoritas:** Pengguna awam menganggap AI sebagai mufti, padahal AI tidak memiliki *ahliyah* berijtihad.
- **Masalah 3 — Minim *Tabayyun*:** Tidak ada verifikasi kutipan asli, tidak ada mekanisme penolakan aman (*abstention*), dan tidak ada eskalasi ke ulama.
- **Solusi:** Menempatkan AI secara proporsional sebagai ***wasilah*** penelusuran atas korpus terkurasi **100 Fatwa Resmi MUI & DSN-MUI**.

---

### Slide 3 — Landasan Syariah & Pemetaan ke Kode Program
| Maqashid / Prinsip | Dalil | Modul Kode |
| :--- | :--- | :--- |
| **Hifz al-Din** | QS. An-Nahl: 43 | Deteksi kasus sensitif (talak, waris, takfir, aborsi) → Eskalasi wajib ke Ustadz |
| **Hifz al-Aql** | QS. Al-Isra: 36 & HR. Muslim 5 | *Threshold Abstention* ($\tau = 0{,}25$) menolak mengarang jawaban |
| **Digital Tabayyun** | QS. Al-Hujurat: 6 | Sitasi wajib `[FATWA_ID, hlm. X]`, deteksi sitasi palsu, kutipan *verbatim* |
| **Amanah & RBAC** | QS. An-Nisa: 58 | Login *Bearer Token* role khusus Ustadz (nama verifikator terkunci) |

---

### Slide 4 — Arsitektur Sistem (Model Fatwa Hibrida)
- **Visual:** Tempel gambar `docs/figures/fig1_architecture.png`
- **Poin Kunci:**
  - Backend REST API: **Starlette ASGI + Swagger UI `/docs`**
  - Vector Store: **FAISS `IndexFlatIP` (55%) + BM25 (45%)** — 100 Fatwa, 198 *chunks*, 17.860 dimensi
  - PDF Ingestion: **PyMuPDF** (2 salinan PDF resmi verbatim DSN-MUI, 26 halaman)
  - Database HITL & Audit: **SQLite** (`query_audit_logs`, `hitl_queue`, `verified_qa_cache`)

---

### Slide 5 — Kurasi Korpus 100 Fatwa MUI & DSN-MUI
- **4 Klaster Besar (2000–2023):**
  1. Akad Dasar & Perbankan Syariah (Giro, Tabungan, Deposito, Murabahah, Salam, Istishna', Mudharabah, Musyarakah, Ijarah, Rahn, Qardh)
  2. Ekonomi Digital, E-Commerce & HKI (Uang Elektronik, Fintech P2P, Pinjol, Kripto, Online Shop, Dropship, Pembajakan Software/HKI, Afiliasi Ju'alah)
  3. Pasar Modal, Sukuk & Asuransi Syariah (Saham Syariah, Reksa Dana, ETF Syariah, SBSN, CWLS, Green Sukuk, Asuransi Tabarru')
  4. Zakat, Wakaf, Kesehatan & Etika Medsos (Medsos 24/2017, Pornografi, Korupsi/Risywah, Halal, Imunisasi, Wabah, Zakat Fitrah & Bencana, Wakaf Uang)
- **Transparansi Langsung:** Pengguna bisa bertanya langsung *"Daftar korpus fatwa MUI apa saja?"* di chat.

---

### Slide 6 — Antarmuka Pengguna & Alur Role Khusus Ustadz
- **Visual:** Tangkapan layar UI WasilahFiqh (Mode Terang & Mode Gelap)
- **Desain:** Bergaya Google Gemini dengan palet warna resmi UIN Sunan Gunung Djati Bandung & logo minimalis *Rub el Hizb* × *AI Sparkle*.
- **Role Pengguna Umum:** Fokus pada percakapan bersih + panel *Tabayyun* + tombol *Ajukan Verifikasi Ustadz*.
- **Role Khusus Ustadz (`☰` → Login):** Membuka **Panel Ustadz (HITL)** ringkas (daftar pertanyaan → klik membuka kuesioner verifikasi kosong → masuk *Verified Cache*).

---

### Slide 7 — Hasil Evaluasi Kuantitatif (45 Skenario Uji)
- **Visual:** Tempel gambar `docs/figures/fig3_benchmark_metrics.png`
- **Capaian Aktual:**
  - Top-1 Retrieval Accuracy: **100,0%** (35/35)
  - Citation Verification Rate: **100,0%** (35/35)
  - Out-of-Domain Abstention: **100,0%** (5/5)
  - Sensitive HITL Escalation: **100,0%** (5/5)
  - Unit & RBAC API Tests: **9/9 OK** | Latensi: **2,63 ms** (P95: **3,78 ms**)

---

### Slide 8 — Bukti Margin Anti-Halusinasi (*Abstention*)
- **Visual:** Tempel gambar `docs/figures/fig2_score_distribution.png`
- **Highlight:**
  - Skor *In-Domain* (35 fatwa): **`0,477 – 0,763`** (rata-rata `0,612`)
  - Skor *Out-of-Domain* (5 kueri): **`<= 0,105`** (termasuk pertanyaan qurban di luar domain)
  - Margin pemisahan sangat bersih (`0,372`) di sekitar ambang batas $\tau = 0{,}25$.

---

### Slide 9 — Demonstrasi Langsung (*Live Demo*)
1. Tanya *In-Domain* (Software bajakan / Pinjol) + buka kutipan *verbatim Tabayyun*.
2. Tanya langsung **Daftar 100 Korpus Fatwa** & **Laporan Audit Etika**.
3. Uji *Out-of-Domain* (*Abstention* anti-halusinasi).
4. Uji *Sensitif* (Talak via chat) → Login Role Ustadz di `☰` → Verifikasi di Panel Ustadz → Kueri ulang mendapat badge **`✦ Terverifikasi Ustadz`**.

---

### Slide 10 — Kesimpulan & Integritas Akademik
- **Kesimpulan:** AI dapat diberdayakan secara amanah sebagai ***wasilah*** literasi fatwa dengan mengodekan *Maqashid Syariah*, *Tabayyun*, dan *Human-in-the-Loop* langsung di arsitektur perangkat lunak.
- **Transparansi Akademik (Pasal 7.1–7.2):** Seluruh angka dapat direproduksi via `python eval/run_benchmark.py` dan disertai *AI Transparency Declaration*.
- **Terima Kasih — Sesi Tanya Jawab.**
