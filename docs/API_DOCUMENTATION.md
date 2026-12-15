# Dokumentasi Lengkap REST API WasilahFiqh (Poin 5.1)

**Base URL Lokal:** `http://127.0.0.1:8000`  
**Swagger UI Interaktif:** `http://127.0.0.1:8000/docs`  
**Skema OpenAPI 3.0:** `http://127.0.0.1:8000/openapi.json`

---

## 1. System Health
### `GET /health`
Memeriksa kesehatan layanan, jumlah fatwa terindeks, jumlah *chunks* FAISS, dan konfigurasi *threshold*.
```json
{
  "status": "healthy",
  "app": "WasilahFiqh — Asisten AI Fikih Terbimbing (Model Fatwa Hibrida)",
  "indexed_documents": 100,
  "indexed_chunks": 198,
  "llm_provider_config": "auto",
  "similarity_threshold": 0.25
}
```

---

## 2. Penelusuran Fatwa & Guardrail Syariah
### `POST /api/v1/ask`
Menjalankan pipeline RAG hibrida (FAISS + BM25), *Guardrail* Maqashid Syariah (*Sensitive Ijtihad* & *Threshold Abstention*), pelacakan sitasi (*Digital Tabayyun*), serta *router* transparansi korpus & audit etika.

**Request Body:**
```json
{
  "question": "Apa hukum menggunakan software bajakan menurut Fatwa MUI?",
  "user_name": "Mahasiswa TI",
  "top_k": 4,
  "use_verified_cache": true
}
```

**Response `200 OK` (Ringkas):**
```json
{
  "query_id": 1,
  "question": "Apa hukum menggunakan software bajakan menurut Fatwa MUI?",
  "answer": "Berdasarkan penelusuran korpus fatwa terkurasi ... [MUI-01-MUNAS7-2005, hlm. 3]",
  "disclaimer": "⚠️ Penafian (Prinsip Wasilah — Hifz al-Din): ...",
  "llm_mode_used": "local_extractive",
  "latency_ms": 2.41,
  "guardrail": {
    "status": "ANSWERED_GROUNDED",
    "confidence_level": "HIGH",
    "top_similarity_score": 0.612,
    "threshold_applied": 0.25,
    "is_sensitive_topic": false,
    "citations_verified": true,
    "requires_hitl": false,
    "maqashid_tags": ["Hifz al-Din", "Hifz al-Aql", "Digital Tabayyun"]
  },
  "citations": [
    {
      "fatwa_id": "MUI-01-MUNAS7-2005",
      "nomor_fatwa": "Fatwa MUI No. 1/MUNAS VII/MUI/5/2005",
      "halaman": 3,
      "hybrid_score": 0.612
    }
  ]
}
```

---

## 3. Autentikasi Role Khusus Ustadz (RBAC)
### `POST /api/v1/auth/ustadz/login`
Mengeluarkan *Bearer Token* sesi untuk role `ustadz` (`username: ustad`, `password: password`).
```json
{
  "username": "ustad",
  "password": "password"
}
```
**Response `200 OK`:**
```json
{
  "token": "<bearer_token>",
  "username": "ustad",
  "display_name": "Admin",
  "bidang": "Verifikator Fatwa",
  "role": "ustadz"
}
```

### `POST /api/v1/auth/ustadz/logout`
Header: `Authorization: Bearer <token>` — mencabut token sesi aktif.

---

## 4. Human-in-the-Loop (HITL)
- **`POST /api/v1/hitl/escalate`** — Eskalasi manual pertanyaan pengguna ke antrean Ustadz (`201 Created`).
- **`GET /api/v1/hitl/queue?status=PENDING`** — Mengambil daftar tiket antrean HITL (`PENDING`, `APPROVED`, `CORRECTED`, `REJECTED`, `ALL`).
- **`POST /api/v1/hitl/{ticket_id}/review`** *(Wajib Header `Authorization: Bearer <token>` role Ustadz)*:
  - Tanpa token valid mengembalikan **`403 Forbidden`**.
  - Nama verifikator otomatis dikunci dari token sesi (*anti-spoofing*) dan balasan resmi Ustadz otomatis disinkronkan ke thread percakapan terkait serta *Verified Knowledge Cache*.
```json
{
  "action": "CORRECTED",
  "verified_answer": "Kasus talak via pesan tertulis wajib diklarifikasi ke KUA/Pengadilan Agama.",
  "reviewer_notes": "Merujuk KHI dan fatwa ulama.",
  "add_to_verified_cache": true
}
```

---

## 5. Histori Chat Persisten & Interaksi Multi-Pengguna
- **`GET /api/v1/sessions?limit=30`** — Daftar sesi percakapan tersimpan di SQLite beserta jumlah pesan & komentar.
- **`GET /api/v1/sessions/{session_id}`** — Detail percakapan lengkap (pesan, sitasi, status balasan resmi Ustadz, dan komentar diskusi).
- **`POST /api/v1/sessions/{session_id}/comments`** — Menambah komentar pengguna atau balasan Ustadz (otomatis ber-role `ustadz` jika menyertakan header `Authorization: Bearer <token>`).
```json
{
  "author_name": "Siti",
  "content": "Terima kasih penjelasannya, sangat membantu untuk memahami akad dropship."
}
```

---

## 6. Korpus Fatwa & Audit Transparansi
- **`GET /api/v1/corpus/documents`** — Daftar 100 Fatwa MUI & DSN-MUI terindeks di FAISS.
- **`POST /api/v1/corpus/upload-pdf`** — Unggah berkas PDF Fatwa MUI resmi (`multipart/form-data`, field `file`) dan bangun ulang indeks FAISS.
- **`POST /api/v1/corpus/reindex`** — Membangun ulang indeks FAISS dari seluruh korpus JSON & PDF.
- **`GET /api/v1/audit/stats`** & **`GET /api/v1/audit/logs?limit=50`** — Statistik kepatuhan *guardrail* syariah dan log audit kueri.
