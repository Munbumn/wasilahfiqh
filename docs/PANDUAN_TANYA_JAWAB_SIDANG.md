# PANDUAN PERSIAPAN TANYA-JAWAB SIDANG (15% RUBRIK PENILAIAN)
## WasilahFiqh — Topik A (ICT dan Islam)

Dokumen ini berisi daftar pertanyaan kritis yang paling sering diajukan dosen penguji pada sidang Tugas Besar ICT dan Islam, lengkap dengan jawaban ringkas, tajam, dan berbasis kode nyata proyekmu.

---

### 1. "Kenapa AI tidak boleh disebut mufti, dan di mana bukti di kode bahwa AI kamu cuma *wasilah*?"
**Jawaban:**
Dalam ushul fikih, mufti wajib memiliki *ahliyah* (kapasitas keilmuan, keadilan moral, dan pertanggungjawaban syar'i), sedangkan AI hanyalah mesin statistik. Di kode kami, posisi *wasilah* ditegakkan di 3 tempat:
1. **`backend/sharia_guardrails.py`:** `WASILAH_DISCLAIMER` otomatis ditempelkan pada setiap respons, `SENSITIVE_IJTIHAD_RULES` langsung memblokir AI menjawab kasus sensitif (talak, waris, takfir, nikah khusus, aborsi) dan mengeskalasinya ke Ustadz (`QS. An-Nahl: 43`).
2. **`backend/citation_tracker.py`:** Setiap pernyataan wajib merujuk tag `[FATWA_ID, hlm. X]` yang diverifikasi keberadaannya di korpus (`verify_citations_in_answer`).
3. **`backend/hitl_db.py`:** Hanya manusia ber-role Ustadz yang dapat mengubah status jawaban menjadi `VERIFIED_CACHE_HIT` (*Terverifikasi Ustadz*).

---

### 2. "Kenapa pakai gabungan FAISS + BM25, bukan hanya Vector Search atau hanya keyword?"
**Jawaban:**
Korpus fatwa Indonesia punya dua karakter unik:
- Bahasa pertanyaan pengguna sering berimbuhan/parafrasa (mis. *menyebarkan* vs *sebar*, *pinjol* vs *pinjaman online*) → ini ditangkap dengan baik oleh vektor **FAISS `IndexFlatIP`** berbasis unigram + bigram + *character 4-gram* TF-IDF L2-normalized.
- Istilah fikih dan nomor fatwa sering harus cocok secara presisi (*murabahah, wadi'ah, ta'zir, ju'alah, 116/DSN-MUI*) → ini diperkuat oleh **BM25**.
Hasil fusi `0.55 * FAISS + 0.45 * BM25` pada 100 fatwa menghasilkan **Top-1 Accuracy 100%** dengan margin skor bersih antara *in-domain* (`0,477–0,763`) dan *out-of-domain* (`<= 0,105`).

---

### 3. "Bagaimana kalau ada pertanyaan di luar 100 fatwa kamu? Apakah sistem tetap mengarang?"
**Jawaban:**
Tidak. Sistem menerapkan mekanisme ***Threshold Abstention*** ($\tau = 0{,}25$) berdasarkan **QS. Al-Isra: 36** dan etos ilmiah ulama *"la adri"* (berani berkata tidak tahu). Pada benchmark `Q36–Q40` — termasuk `Q40` tentang tata cara menyembelih hewan qurban yang memang di luar korpus — skor tertinggi hanya `0,105 < 0,25`, sehingga sistem mengembalikan status `ABSTAINED_NO_REFERENCE`, menolak mengarang jawaban, dan otomatis mencatat tiket ke antrean verifikasi Ustadz.

---

### 4. "Bagaimana cara mencegah LLM memalsukan nomor fatwa (sitasi halusinasi)?"
**Jawaban:**
Di `backend/citation_tracker.py`, fungsi `verify_citations_in_answer()` mengekstrak seluruh tag sitasi `[FATWA_ID, hlm. X]` dari teks keluaran LLM menggunakan regex lalu mencocokkannya dengan daftar `fatwa_id` aktual yang dikembalikan FAISS+BM25. Jika ditemukan tag palsu (sudah diuji di `test_citation_verifier_flags_fabricated_citation` dengan `[MUI-999-2099]`), sistem menandai `citations_verified = False`, menurunkan status ke `ANSWERED_LOW_CONFIDENCE`, dan melampirkan peringatan *Tabayyun* serta eskalasi HITL.

---

### 5. "Kenapa Korpus Fatwa dan Audit Etika tidak dibuat menu terpisah di UI, tapi bisa ditanya lewat chat?"
**Jawaban:**
Agar pengalaman pengguna awam tetap fokus dan bersih seperti *conversational AI* modern (tidak membingungkan dengan halaman admin), namun prinsip transparansi (*Tabayyun* & *Amanah*) tetap terpenuhi 100%:
- Seluruh endpoint korpus (`/api/v1/corpus/*`) dan audit (`/api/v1/audit/*`) tetap aktif di backend REST API + Swagger `/docs`.
- Di `backend/rag_service.py`, kami menambahkan *conversational transparency router* sehingga pengguna cukup mengetik *"Daftar korpus fatwa MUI apa saja?"* atau *"Tampilkan audit etika"* untuk melihat data langsung dari indeks FAISS dan SQLite.

---

### 6. "Bagaimana keamanan Panel Ustadz (HITL)? Bagaimana kalau orang iseng mengaku sebagai Ustadz?"
**Jawaban:**
Di `backend/auth.py` dan `backend/api.py`:
- Menu **Panel Ustadz (HITL)** tersembunyi bagi pengguna umum dan hanya muncul setelah login melalui menu `☰`.
- Endpoint `POST /api/v1/hitl/{ticket_id}/review` dilindungi autentikasi **Bearer Token role `ustadz`** (tanpa token mengembalikan `403 Forbidden`; password salah `401 Unauthorized`).
- Nama verifikator (`reviewer_name`) **dikunci langsung dari sesi token login di server**, bukan dari input bebas, sehingga mencegah pemalsuan identitas (*anti-spoofing*, sudah teruji otomatis di `test_ustadz_role_login_and_hitl_protection`).

---

### 7. "Apakah angka 100% di benchmark tidak terlalu tinggi / apakah jujur?"
**Jawaban:**
Angka tersebut 100% jujur dan dapat dijalankan langsung di depan dosen dengan `python eval/run_benchmark.py`. Mengapa bisa mencapai 100%? Karena:
1. Pengujian utama dijalankan pada mode **Local Grounded Extractive** (deterministik, tidak terpengaruh randomness LLM cloud).
2. Korpus 100 fatwa sudah dikurasi dengan struktur metadata bersih + normalisasi istilah fikih.
Kami juga secara jujur mencantumkan keterbatasan ini pada **Bab V (Analisis Reflektif)** laporan IEEE bahwa pengujian lebih lanjut dengan ratusan kueri parafrasa bebas berbahasa sehari-hari dan model LLM cloud tetap diperlukan pada skala produksi.
