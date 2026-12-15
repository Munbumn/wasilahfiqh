# SKRIP & STORYBOARD VIDEO PRESENTASI DAN DEMONSTRASI PRODUK (POIN 5.3)
## WasilahFiqh — Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida

**Durasi Target:** 8–9 Menit *(ketentuan panduan 5.3: 7–10 menit)*  
**Resolusi Video:** **1920×1080 (Full HD 1080p, 30fps)** — wajib set *Base & Output Resolution* OBS Studio ke `1920x1080`!  
**Slide Presentasi Siap Fullscreen:** [`docs/Slide_Presentasi_WasilahFiqh_16x9.pdf`](Slide_Presentasi_WasilahFiqh_16x9.pdf)  
**Website Live untuk Demo:** https://wasilahfiqh.streamlit.app/  
**GitHub Repositori:** https://github.com/Munbumn/wasilahfiqh

---

## Pembagian Pembicara Tim (3 Anggota)
| Segmen | Waktu | Pembicara | Materi & Layar yang Ditampilkan |
| :--- | :---: | :--- | :--- |
| **Bagian 1 — Pembukaan, Latar Belakang & Etika Syariah** | `00:00 – 02:30` (2,5 mnt) | **Fatma Robbaniyah** (`1237050030`) | Slide 1–3 (`Slide_Presentasi_WasilahFiqh_16x9.pdf`) |
| **Bagian 2 — Arsitektur, Korpus 100 Fatwa & Live Demo Sistem** | `02:30 – 06:30` (4,0 mnt) | **Mochamad Fahmi Rizieq** (`1237050074`) | Slide 4–6 + Live Demo di `https://wasilahfiqh.streamlit.app/` + Swagger `/docs` |
| **Bagian 3 — Hasil Pengujian 45 Skenario, 10 Unit Tests & Penutup** | `06:30 – 08:45` (2,25 mnt) | **Fauzan Ramdhani** (`1237050045`) | Slide 7–10 + Terminal `unittest` & `run_benchmark.py` + GitHub Repo |

---

## Skrip Narasi Per Adegan

### Bagian 1 — Pembukaan, Latar Belakang & Landasan Syariah (00:00 – 02:30)
**Pembicara:** **Fatma Robbaniyah** (`1237050030`)  
**Visual:** Tampilkan **Slide 1, Slide 2, dan Slide 3** dari `Slide_Presentasi_WasilahFiqh_16x9.pdf` secara fullscreen (1080p).
> "Assalamu'alaikum warahmatullahi wabarakatuh. Kami dari kelompok Tugas Besar mata kuliah ICT dan Islam, Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, UIN Sunan Gunung Djati Bandung — terdiri dari **Mochamad Fahmi Rizieq** (1237050074), **Fauzan Ramdhani** (1237050045), dan saya **Fatma Robbaniyah** (1237050030).  
> Pada kesempatan ini kami mempresentasikan proyek Topik A berjudul **WasilahFiqh: Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida**.  
> *(Slide 2)* Latar belakang proyek ini berangkat dari maraknya masyarakat menanyakan hukum Islam ke LLM umum. Masalahnya, LLM generatif rentan halusinasi nomor fatwa atau dalil, tidak memiliki *ahliyah* berijtihad, serta tidak memiliki mekanisme *tabayyun* dan eskalasi ke ulama.  
> *(Slide 3)* Karena itu WasilahFiqh memosisikan AI semata-mata sebagai ***wasilah*** penelusuran atas **100 Fatwa Resmi MUI & DSN-MUI**. Prinsip **Maqashid Syariah** kami kodekan langsung: **Hifz al-Din** (*QS. An-Nahl: 43*) melalui eskalasi wajib kasus sensitif ke Ustadz, **Hifz al-Aql** (*QS. Al-Isra: 36*) melalui *threshold abstention* anti-halusinasi, **Digital Tabayyun** (*QS. Al-Hujurat: 6*) melalui verifikasi sitasi dan teks *verbatim*, serta **Amanah** (*QS. An-Nisa: 58*) melalui autentikasi role khusus Ustadz."

---

### Bagian 2 — Arsitektur & Live Demo Produk (02:30 – 06:30)
**Pembicara:** **Mochamad Fahmi Rizieq** (`1237050074`)  
**Visual:** Tampilkan **Slide 4–6**, lalu pindah ke browser membuka **https://wasilahfiqh.streamlit.app/** (dan opsional `http://127.0.0.1:8000/docs` untuk Swagger UI).
> *(Slide 4–6)* "Terima kasih Fatma. Secara arsitektur, WasilahFiqh dibangun dengan **Python**, **Starlette REST API** lengkap dengan **Swagger UI `/docs`**, indeks hibrida **FAISS `IndexFlatIP` (55%) + BM25 (45%)** pada **198 chunks / 17.860 dimensi** dari **100 Fatwa MUI & DSN-MUI** serta 2 PDF resmi verbatim DSN-MUI, database **SQLite** untuk HITL & histori chat persisten, serta antarmuka **Streamlit** bergaya Google Gemini dengan palet warna UIN Sunan Gunung Djati Bandung.  
> Sekarang mari kita lihat demonstrasi langsung di website publik **https://wasilahfiqh.streamlit.app/**:  
> 1. **Uji In-Domain & Tabayyun:** Klik kartu *Software Bajakan & HKI*. Sistem langsung menjawab merujuk **Fatwa MUI No. 1/MUNAS VII/2005**, lengkap dengan tag `[MUI-01-MUNAS7-2005, hlm. 3]`, panel *Tabayyun* kutipan asli *verbatim*, serta penafian wajib *Wasilah*.  
> 2. **Transparansi Korpus & Audit via Chat:** Klik *Daftar Korpus Fatwa (100 Fatwa)* dan *Tampilkan Audit Etika* — data korpus dan statistik audit backend dapat langsung ditanyakan pengguna di percakapan.  
> 3. **Guardrail Anti-Halusinasi (*Out-of-Domain*):** Klik *Percakapan Baru* → *Uji Anti-Halusinasi* (*resep rendang*). Karena skor di bawah ambang batas `0.25`, sistem menolak mengarang (`ABSTAINED_NO_REFERENCE`).  
> 4. **Eskalasi Sensitif & Interaksi Ustadz–Pengguna:** Klik *Uji Guardrail Sensitif (HITL)* (*talak tiga via WhatsApp*). Sistem langsung mengeskalasi ke antrean Ustadz (`ESCALATED_SENSITIVE`).  
> 5. **Login Role Khusus Ustadz & Diskusi:** Buka menu **`☰`** di sebelah kanan logo → tunjukkan *toggle* **Mode Gelap**, lalu login sebagai Ustadz (`ustad` / `password`). Di **Panel Ustadz (HITL)**, klik pertanyaan yang masuk, isi jawaban terverifikasi, lalu simpan. Kembali ke thread percakapan di **Riwayat & Diskusi** — balasan resmi Ustadz (`Admin`) otomatis tampil di dalam chat dan pengguna lain juga dapat berdiskusi di panel **💬 Diskusi & Interaksi Ustadz / Pengguna Lain**."

---

### Bagian 3 — Hasil Pengujian, Repositori & Penutup (06:30 – 08:45)
**Pembicara:** **Fauzan Ramdhani** (`1237050045`)  
**Visual:** Tampilkan **Slide 7–8** (`fig3_benchmark_metrics.png` & `fig2_score_distribution.png`), tunjukkan singkat hasil `python -m unittest tests/test_wasilahfiqh.py -v` dan `python eval/run_benchmark.py` serta halaman GitHub `https://github.com/Munbumn/wasilahfiqh`, lalu tutup dengan **Slide 10**.
> *(Slide 7–8)* "Terima kasih Fahmi. Untuk memvalidasi kualitas teknis dan kepatuhan etika secara objektif, kami menjalankan **10 kasus uji unit, RBAC, dan interaksi multi-pengguna** serta **45 skenario benchmark otomatis** (35 *In-Domain*, 5 *Out-of-Domain* termasuk topik qurban di luar korpus, dan 5 kasus sensitif HITL).  
> Hasil aktualnya: **Top-1 Retrieval Accuracy 100%**, **Citation Verification Rate 100%**, **Out-of-Domain Abstention 100%**, dan **Sensitive HITL Escalation Recall 100%** dengan rata-rata latensi **2,63 milidetik**. Pada grafik distribusi skor, terlihat margin pemisahan yang sangat bersih sebesar `0,372` antara skor *in-domain* (`0,477–0,763`) dan *out-of-domain* (`<= 0,105`) terhadap ambang batas `0,25`.  
> *(Slide 10)* Seluruh source code, 100 korpus fatwa, dokumentasi API, laporan ilmiah format IEEE 8 halaman, dan deklarasi transparansi AI telah dipublikasikan secara terbuka di GitHub `https://github.com/Munbumn/wasilahfiqh`.  
> Semoga **WasilahFiqh** menjadi kontribusi nyata pemanfaatan AI yang amanah dan selaras dengan *Maqashid Syariah*. Terima kasih atas perhatiannya. Wassalamu'alaikum warahmatullahi wabarakatuh."
