# SKRIP & STORYBOARD VIDEO PRESENTASI DAN DEMONSTRASI PRODUK
## WasilahFiqh — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida

**Durasi Target:** 8–9 Menit *(ketentuan panduan: 7–10 menit)*  
**Resolusi:** 1920×1080 (Full HD 1080p, 30fps)  
**Peralatan:** OBS Studio / Loom + Mikrofon Jelas

---

## Persiapan Sebelum Rekam
1. Jalankan REST API (Terminal 1):
   ```powershell
   uvicorn backend.api:app --host 127.0.0.1 --port 8000
   ```
2. Jalankan UI Streamlit (Terminal 2):
   ```powershell
   streamlit run frontend/app.py
   ```
3. Siapkan 3 tab browser:
   - Tab 1: Aplikasi WasilahFiqh (`http://localhost:8501`)
   - Tab 2: Dokumentasi REST API Swagger (`http://127.0.0.1:8000/docs`)
   - Tab 3: Repositori GitHub & hasil benchmark (`eval/results/benchmark_summary.md`)

---

## Alur Adegan (Scene-by-Scene)

### Scene 1 — Pembukaan & Latar Belakang (00:00 – 01:20 | 80 detik)
- **Visual:** Slide 1–2 (`docs/SLIDE_PRESENTASI.md`) + logo `assets/logo_wasilahfiqh.png`.
- **Narasi:**
  > "Assalamu'alaikum warahmatullahi wabarakatuh. Kami dari kelompok Tugas Besar ICT dan Islam Program Studi Teknik Informatika UIN Sunan Gunung Djati Bandung — terdiri dari **Mochamad Fahmi Rizieq** (1237050074), **Fauzan Ramdhani** (1237050045), dan **Fatma Robbaniyah** (1237050030). Pada video ini kami mempresentasikan proyek Topik A berjudul **WasilahFiqh — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida**.  
  > Proyek ini menjawab risiko halusinasi teks keagamaan pada LLM umum dengan memosisikan AI secara proporsional sebagai **wasilah** penelusuran atas **100 Fatwa Resmi MUI dan DSN-MUI**, dilengkapi *guardrail* Maqashid Syariah (*Hifz al-Din* & *Hifz al-Aql*), pelacakan sitasi (*Digital Tabayyun*), dan verifikasi ulama (*Human-in-the-Loop*)."

### Scene 2 — Arsitektur & Kode Etika Syariah (01:20 – 02:50 | 90 detik)
- **Visual:** Tampilkan `docs/figures/fig1_architecture.png`, lalu tunjukkan singkat `backend/sharia_guardrails.py`, `backend/citation_tracker.py`, dan `backend/auth.py`.
- **Narasi:**
  > "Arsitektur WasilahFiqh memadukan indeks vektor **FAISS (`IndexFlatIP`)** dan **BM25** atas 100 Fatwa MUI/DSN-MUI dan 2 PDF resmi verbatim (total 198 *chunks*, 17.860 dimensi). Prinsip syariah dikodekan eksplisit: deteksi kasus sensitif berbasis QS. An-Nahl: 43, penolakan menjawab (*abstention*) berbasis QS. Al-Isra: 36, verifikasi sitasi berbasis QS. Al-Hujurat: 6, serta autentikasi *Bearer Token* role khusus Ustadz berbasis prinsip Amanah."

### Scene 3 — Live Demo: Pertanyaan In-Domain, Tabayyun & Transparansi (02:50 – 04:30 | 100 detik)
- **Visual:** Buka `http://localhost:8501`. Tunjukkan tampilan bersih bergaya Gemini dengan palet warna UIN Sunan Gunung Djati Bandung & coba *toggle* **Mode Gelap** melalui tombol **`☰`** di sebelah kanan logo.
- **Aksi Demo:**
  1. Klik kartu **Software Bajakan & HKI** (atau ketik pertanyaan pinjol/dropship).
  2. Tunjukkan badge `✓ Terverifikasi Korpus`, sitasi `[MUI-01-MUNAS7-2005, hlm. 3]`, dan buka panel **🔎 Tabayyun — Lihat Sumber Sitasi & Kutipan Asli Fatwa**.
  3. Klik kartu **📚 Daftar Korpus Fatwa (100 Fatwa)** untuk menunjukkan bahwa daftar 100 fatwa di backend dapat ditanyakan langsung lewat percakapan.
  4. Klik kartu **📊 Tampilkan Audit Etika** untuk menampilkan statistik *real-time* kepatuhan *guardrail* langsung dari SQLite backend.

### Scene 4 — Live Demo: Guardrail Anti-Halusinasi (*Out-of-Domain*) (04:30 – 05:20 | 50 detik)
- **Visual:** Klik **＋ Percakapan Baru**, lalu klik kartu **🧪 Uji Anti-Halusinasi** (*resep rendang*).
- **Yang Ditunjukkan:**
  - Status berubah menjadi `⛔ Abstention · Di Luar Korpus` karena skor relevansi jauh di bawah threshold `0.25`.
  - Sistem menolak mengarang jawaban dan otomatis mencatat tiket ke antrean Ustadz.

### Scene 5 — Live Demo: Eskalasi Sensitif & Login Role Khusus Ustadz (05:20 – 07:10 | 110 detik)
- **Visual:**
  1. Klik **＋ Percakapan Baru**, lalu klik kartu **🛡️ Uji Guardrail Sensitif (HITL)** (*kasus talak tiga lewat WhatsApp*). Tunjukkan status `🛡️ Eskalasi Wajib Ustadz`.
  2. Klik tombol **`☰`** di sebelah kanan nama **WasilahFiqh**, lalu login sebagai Ustadz (`username: ustad`, `password: password`).
  3. Tunjukkan menu **🛡️ Panel Ustadz (HITL)** kini muncul di sidebar.
  4. Klik pertanyaan yang masuk (tampilan ringkas hanya daftar pertanyaan → klik membuka kuesioner kosong), pilih `APPROVED` / `CORRECTED`, isi jawaban terverifikasi, centang **Simpan ke Verified Cache**, lalu simpan.
  5. Logout atau kembali ke percakapan baru dan ajukan pertanyaan yang sama → tunjukkan badge **`✦ Terverifikasi Ustadz · Oleh Admin`**!

### Scene 6 — Dokumentasi Swagger API, Hasil Benchmark 45 Skenario & Penutup (07:10 – 08:40 | 90 detik)
- **Visual:**
  1. Tunjukkan Tab **Swagger UI (`/docs`)** berisi seluruh endpoint REST API termasuk autentikasi Ustadz.
  2. Tunjukkan `docs/figures/fig2_score_distribution.png`, `docs/figures/fig3_benchmark_metrics.png`, serta hasil `9/9` unit test & **100,0% PASS** pada 45 skenario uji.
- **Narasi Penutup:**
  > "Pada pengujian otomatis terhadap 45 skenario uji dan 9 pengujian unit/RBAC, WasilahFiqh mencapai akurasi 100% pada *retrieval* Top-1, integritas sitasi, *abstention* anti-halusinasi, dan eskalasi sensitif HITL dengan latensi rata-rata 2,63 milidetik. Demikian demonstrasi sistem WasilahFiqh. Wassalamu'alaikum warahmatullahi wabarakatuh."
