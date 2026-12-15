# WasilahFiqh: Perancangan Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida (FAISS–BM25 RAG), Guardrail Maqashid Syariah, dan Human-in-the-Loop Terproteksi Peran

**Mochamad Fahmi Rizieq** (`1237050074`) · **Fauzan Ramdhani** (`1237050045`) · **Fatma Robbaniyah** (`1237050030`)  
*Program Studi Teknik Informatika, Fakultas Sains dan Teknologi*  
*Universitas Islam Negeri (UIN) Sunan Gunung Djati Bandung*  
*Website Live:* https://wasilahfiqh.streamlit.app/ · *Repositori GitHub:* https://github.com/Munbumn/wasilahfiqh

---

## Abstrak
Pemanfaatan *Large Language Models* (LLM) generatif umum untuk menjawab persoalan hukum Islam (fikih) menghadapi ancaman epistemologis dan etis yang serius, meliputi halusinasi teks keagamaan, fabrikasi nomor fatwa atau dalil, serta distorsi otoritas keulamaan ketika mesin diperlakukan sebagai mufti independen. Penelitian ini merancang, mengimplementasikan, dan mengevaluasi **WasilahFiqh**, sebuah sistem asisten AI fikih terbimbing berbasis **Model Fatwa Hibrida** yang memosisikan kecerdasan buatan secara proporsional sebagai instrumen bantu penelusuran (*wasilah*). Arsitektur sistem memadukan pipeline *Retrieval-Augmented Generation* (RAG) hibrida berbasis indeks vektor **FAISS** (`IndexFlatIP`) dan pembobotan leksikal **BM25** atas korpus terkurasi **100 Fatwa Resmi MUI dan DSN-MUI** (tahun 2000–2023) yang diperkaya **2 dokumen PDF resmi verbatim DSN-MUI** (26 halaman, diindeks menjadi **198 *chunks*** pada ruang vektor **17.860 dimensi**). Prinsip *Maqashid Syariah* (*Hifz al-Din*, *Hifz al-Aql*), *Digital Tabayyun*, dan *Amanah* dikodekan secara eksplisit melalui modul deteksi ijtihad sensitif, penolakan menjawab (*threshold abstention*, $\tau = 0{,}25$), verifikasi integritas sitasi (*Source Citation Tracking*), transparansi korpus dan audit etika berbasis percakapan, serta mekanisme *Human-in-the-Loop* (HITL) dengan autentikasi *Bearer Token* khusus peran Ustadz (*anti-spoofing*) dan *Verified Knowledge Cache*. Hasil evaluasi otomatis terhadap **45 skenario uji** (35 *in-domain*, 5 *out-of-domain*, 5 kasus ijtihad sensitif) pada mode lokal deterministik mencapai **Top-1 Retrieval Accuracy 100,0%**, **Citation Verification Rate 100,0%**, **Out-of-Domain Abstention Accuracy 100,0%**, dan **Sensitive HITL Escalation Recall 100,0%** dengan rata-rata latensi **2,63 ms** (P95: **3,78 ms**), serta lulus **9/9** kasus uji unit dan integrasi REST API berbasis RBAC.

**Kata Kunci—** *Retrieval-Augmented Generation (RAG), FAISS, BM25, Maqashid Syariah, Human-in-the-Loop, Digital Tabayyun, RBAC, Fatwa MUI.*

---

## I. Pendahuluan

### A. Latar Belakang
Percepatan adopsi model bahasa besar (*Large Language Models* / LLM) generatif telah mengubah pola pencarian rujukan keagamaan masyarakat Muslim di era digital. Pengguna kini cenderung mengajukan pertanyaan fikih kontemporer—mulai dari pinjaman daring (*pinjol*), aset kripto, *dropshipping*, hingga persoalan keluarga—secara langsung kepada *chatbot* AI. Namun, arsitektur probabilistik LLM generatif memiliki kerentanan bawaan berupa *hallucination*, yakni kecenderungan memproduksi pernyataan yang tampak fasih secara sintaksis tetapi keliru secara faktual dan tidak berdasar pada sumber otoritatif [1].

Dalam domain hukum Islam, konsekuensi halusinasi jauh melampaui kekeliruan teknis biasa. Pemalsuan nomor fatwa, pemelintiran redaksi ayat Al-Qur'an atau Hadis, maupun penerbitan kesimpulan halal-haram tanpa metode *istinbath* yang sahih berpotensi menyesatkan praktik ibadah dan muamalah masyarakat (*dhalal*). Lebih dari itu, tradisi keilmuan Islam membedakan secara tegas antara penelusuran referensi (*bahts al-masadir*) dan penetapan fatwa (*ifta'*). Otoritas fatwa mensyaratkan kualifikasi keilmuan (*ahliyah*), integritas moral (*'adalah*), dan pertanggungjawaban di hadapan Allah SWT—atribut yang secara ontologis tidak dimiliki oleh perangkat lunak kecerdasan buatan.

### B. Rumusan Masalah
Berdasarkan urgensi tersebut, penelitian ini merumuskan tiga pertanyaan rekayasa perangkat lunak dan etika Islam:
1. Bagaimana merancang arsitektur *Retrieval-Augmented Generation* (RAG) hibrida berbasis indeks vektor **FAISS** dan **BM25** atas korpus **100 Fatwa MUI & DSN-MUI** (termasuk dokumen PDF resmi) agar mampu menelusuri rujukan secara presisi hingga tingkat nomor fatwa dan halaman?
2. Bagaimana mengodekan prinsip *Maqashid Syariah* (*Hifz al-Din*, *Hifz al-Aql*) dan *Digital Tabayyun* secara eksplisit pada kode program sehingga sistem mampu menolak mengarang jawaban (*abstention*), mendeteksi isu ijtihad sensitif, dan memverifikasi keabsahan sitasi?
3. Bagaimana mengintegrasikan mekanisme *Human-in-the-Loop* (HITL) dengan kontrol akses berbasis peran (*Role-Based Access Control* / RBAC) khusus verifikator Ustadz yang aman dari pemalsuan identitas (*anti-spoofing*) serta menjaga transparansi korpus dan audit etika kepada pengguna?

### C. Kontribusi Penelitian
Kontribusi utama tugas besar ini meliputi:
1. Perancangan dan implementasi purwarupa *end-to-end* **WasilahFiqh** berbasis Python (Starlette ASGI REST API + Swagger UI OpenAPI 3.0 + antarmuka web Streamlit bergaya *conversational AI* dengan Mode Terang & Gelap + SQLite HITL).
2. Kurasi korpus **100 Fatwa Resmi MUI dan DSN-MUI** (2000–2023) beserta integrasi **2 salinan PDF resmi verbatim DSN-MUI** melalui PyMuPDF menjadi 198 *chunks* (17.860 dimensi vektor FAISS).
3. Implementasi eksplisit modul *Sharia Guardrails*, *Source Citation Integrity Verifier*, *Role-Based HITL*, dan *Conversational Transparency* (tanya langsung korpus fatwa & audit etika melalui percakapan).
4. Evaluasi matematis dan empiris yang dapat direproduksi terhadap 45 skenario benchmark dan 9 kasus uji unit/RBAC beserta analisis reflektif etika Islam.

---

## II. Tinjauan Pustaka dan Landasan Syariah

### A. Retrieval-Augmented Generation (RAG) dan Pencarian Hibrida
Lewis *et al.* [2] memperkenalkan paradigma *Retrieval-Augmented Generation* (RAG) yang memisahkan memori parametrik model bahasa dari basis pengetahuan eksternal yang dapat dikurasi dan diaudit. Meskipun pencarian vektor padat (*dense retrieval*) berbasis **FAISS** (*Facebook AI Similarity Search*) [3] unggul dalam menangkap kemiripan pola semantik dan morfologis, korpus hukum Islam berbahasa Indonesia memiliki karakteristik khusus: keberadaan istilah teknis fikih bertransliterasi Arab (*murabahah, wadi'ah, ju'alah, ta'zir, gharar, maysir, qardh, rahn*) serta kode nomor fatwa eksak. Menggabungkan kemiripan kosinus vektor (**FAISS `IndexFlatIP`**) dengan fungsi relevansi probabilistik **BM25** [4] menghasilkan mekanisme *hybrid retrieval* yang tangguh terhadap variasi imbuhan Bahasa Indonesia maupun kecocokan terminologi fikih eksak.

### B. Kerangka Maqashid Syariah dan Dalil Otoritatif
Seluruh keputusan arsitektur perangkat lunak **WasilahFiqh** dipetakan secara langsung pada dalil Al-Qur'an, Hadis, dan *Maqashid Syariah* (al-Syatibi [8]):

**TABEL I. PEMETAAN LANDASAN SYARIAH KE IMPLEMENTASI KODE PROGRAM**

| Prinsip Etika Islam | Dalil / Landasan Otoritatif | Implementasi Eksplisit di Kode |
| :--- | :--- | :--- |
| **Hifz al-Din** (Penjagaan Kemurnian Agama) | **QS. An-Nahl (16): 43** (*"Maka bertanyalah kepada orang yang mempunyai pengetahuan jika kamu tidak mengetahui"*) | `sharia_guardrails.py`: Deteksi otomatis kasus ijtihad sensitif (talak, waris, takfir, nikah khusus, aborsi) → `ESCALATED_SENSITIVE` ke Ustadz + Penafian wajib *Wasilah*. |
| **Hifz al-Aql** (Penjagaan Nalar Publik) | **QS. Al-Isra (17): 36** & **HR. Muslim No. 5** (*Larangan berbicara & menyebarkan tanpa ilmu/verifikasi*) | `sharia_guardrails.py` & `rag_service.py`: *Threshold Abstention* ($\tau = 0{,}25$) yang memaksa sistem menolak menjawab kueri di luar korpus (`ABSTAINED_NO_REFERENCE`). |
| **Digital Tabayyun & Sanad** | **QS. Al-Hujurat (49): 6** (*Perintah klarifikasi/verifikasi informasi*) | `citation_tracker.py`: Kewajiban tag `[FATWA_ID, hlm. X]`, deteksi sitasi fiktif dengan regex, serta panel kutipan asli (*verbatim*). |
| **Digital Amanah & Anti-Spoofing** | **QS. An-Nisa (4): 58** (*Perintah menunaikan amanah kepada yang berhak*) | `auth.py` & `api.py`: Autentikasi *Bearer Token* khusus peran Ustadz (`403 Forbidden` tanpa token) yang mengunci nama verifikator sesuai sesi login, plus `hitl_db.py` Audit Trail. |
| **Kaidah Fikih Muamalah** | *Al-ashlu fil mu'amalah al-ibahah* & *La dharar wa la dhirar* | Kerangka kurasi 100 Fatwa MUI & DSN-MUI pada domain perbankan, fintech, e-commerce, pasar modal, zakat, wakaf, kesehatan, & media sosial. |

---

## III. Metodologi dan Arsitektur Sistem

### A. Arsitektur Model Fatwa Hibrida
**Gambar 1** (`docs/figures/fig1_architecture.png`) memperlihatkan alur pemrosesan end-to-end pada sistem **WasilahFiqh**. Sistem dibagi menjadi enam lapisan modular yang terpisah tanggung jawabnya (*Separation of Concerns*):

![Gambar 1. Arsitektur Sistem WasilahFiqh](figures/fig1_architecture.png)

1. **Lapisan Kurasi & PDF Ingestion (`backend/pdf_ingestor.py`):** Memuat 100 entri Fatwa MUI & DSN-MUI dari `data/corpus/fatwa_corpus.json` serta membaca file PDF resmi dari `data/pdfs/` menggunakan **PyMuPDF** (`pymupdf`). Teks dipecah menjadi potongan (*chunks*) berukuran 850 karakter dengan *overlap* 150 karakter sambil mempertahankan metadata `fatwa_id`, `nomor_fatwa`, `judul`, `lembaga`, `tahun`, `halaman`, `bagian`, dan `dalil_utama`. Dua salinan PDF resmi verbatim DSN-MUI — No. `116/DSN-MUI/IX/2017` (12 halaman) dan No. `117/DSN-MUI/II/2018` (14 halaman) — terindeks dengan pemetaan `fatwa_id` kanonik sehingga seluruh **100 fatwa** menghasilkan **198 *chunks***.
2. **Lapisan Normalisasi Teks & Pencarian Hibrida (`backend/text_utils.py`, `backend/vector_store.py`):**
   - **Pra-pemrosesan Fikih:** Menghapus *stopwords* umum Bahasa Indonesia, menormalkan variasi transliterasi Arab (*syari'ah* → *syariah*, *wadi'ah* → *wadiah*, *ju'alah* → *jualah*, *ta'zir* → *tazir*), dan menerapkan ekspansi sinonim domain terbatas saat kueri (mis. *pinjol*, *e-wallet*, *software bajakan*, *dropship*, *reksadana*, *wakaf tunai*).
   - **Representasi Vektor FAISS (`IndexFlatIP`):** Setiap *chunk* $d$ diekstrak menjadi himpunan fitur gabungan $F(d)$ yang terdiri atas *word unigrams*, *word bigrams*, dan *character 4-grams* (untuk menangkap variasi morfologi imbuhan Bahasa Indonesia). Bobot *sublinear TF-IDF* untuk fitur $t$ pada dokumen $d$ didefinisikan sebagai:
     $$w_{t,d} = \bigl(1 + \ln \mathrm{tf}_{t,d}\bigr) \cdot \left(\ln \frac{N + 1}{\mathrm{df}_t + 1} + 1\right)$$
     dengan $N = 198$ jumlah *chunks*. Vektor $\mathbf{v}_d \in \mathbb{R}^{17860}$ dinormalisasi L2 ($\hat{\mathbf{v}}_d = \mathbf{v}_d / \|\mathbf{v}_d\|_2$) lalu disimpan pada indeks `faiss.IndexFlatIP`, sehingga *inner product* ekuivalen dengan *Cosine Similarity*:
     $$S_{\text{vec}}(q, d) = \hat{\mathbf{v}}_q \cdot \hat{\mathbf{v}}_d \in [0, 1]$$
   - **Pembobotan Leksikal BM25:** Untuk setiap token unik kueri $t \in Q$, skor BM25 ($k_1 = 1{,}5; b = 0{,}75$) dihitung dan dinormalisasi terhadap skor maksimum teoretis $S_{\max}(Q)$:
     $$S_{\text{lex}}(q, d) = \min\!\left(1,\; \frac{1}{S_{\max}(Q)} \sum_{t \in Q} \mathrm{IDF}_{\text{BM25}}(t) \cdot \frac{\mathrm{tf}_{t,d}(k_1 + 1)}{\mathrm{tf}_{t,d} + k_1\left(1 - b + b\frac{|d|}{\mathrm{avgdl}}\right)}\right)$$
   - **Fusi Skor Hibrida:**
     $$S_{\text{hybrid}}(q, d) = \min\!\left(1,\; 0{,}55 \cdot S_{\text{vec}}(q, d) + 0{,}45 \cdot S_{\text{lex}}(q, d) + \beta\right)$$
     dengan bonus kesepakatan $\beta = 0{,}12$ hanya apabila $S_{\text{vec}}(q, d) \ge 0{,}20$ dan $S_{\text{lex}}(q, d) \ge 0{,}25$.
3. **Lapisan Guardrail Maqashid Syariah (`backend/sharia_guardrails.py`):** Fungsi keputusan guardrail $G(q, \mathcal{H})$ mengevaluasi kueri secara berurutan:
   $$G(q, \mathcal{H}) = \begin{cases} \text{ESCALATED\_SENSITIVE}, & \text{jika } q \in \mathcal{R}_{\text{sensitif}} \\ \text{ABSTAINED\_NO\_REFERENCE}, & \text{jika } \max_{d \in \mathcal{H}} S_{\text{hybrid}}(q,d) < \tau \\ \text{ANSWERED\_GROUNDED}, & \text{jika } \max S_{\text{hybrid}} \ge \tau_{\text{high}} \land V_{\text{cit}} = \text{True} \\ \text{ANSWERED\_LOW\_CONFIDENCE}, & \text{lainnya} \end{cases}$$
   dengan $\tau = 0{,}25$, $\tau_{\text{high}} = 0{,}42$, dan $\mathcal{R}_{\text{sensitif}}$ mencakup aturan pola regex untuk kasus talak/perceraian, pembagian waris (*faraidh*), vonis akidah (*takfir*), nikah khusus (*nikah siri/wali hakim*), serta isu kritis nyawa (*aborsi/eutanasia*).
4. **Lapisan Generasi & Verifikasi Sitasi (`backend/llm_client.py`, `backend/citation_tracker.py`):** Mendukung *Google Gemini API*, *Groq API* dengan *Strict Grounding System Prompt* (`temperature = 0.1`), serta mode deterministik **Local Grounded Extractive** (100% *offline*, 0% halusinasi). Setiap respons dipindai menggunakan pola `\[([A-Z0-9][A-Z0-9\-]+)(?:,\s*hlm\.?\s*\d+)?\]` untuk memvalidasi bahwa seluruh `FATWA_ID` yang dikutip benar-benar berasal dari himpunan rujukan hasil *retrieval* ($V_{\text{cit}}$).
5. **Lapisan Autentikasi Role Ustadz & HITL SQLite (`backend/auth.py`, `backend/hitl_db.py`):** Menggunakan tiga tabel SQLite (`query_audit_logs`, `hitl_queue`, `verified_qa_cache`). Akses verifikasi tiket HITL (`POST /api/v1/hitl/{ticket_id}/review`) mensyaratkan token autentikasi *Bearer* role `ustadz` dengan verifikasi sandi `SHA-256` tahan *timing-attack* (`hmac.compare_digest`), serta mengunci atribut `reviewer_name` langsung dari sesi login (*anti-spoofing*).
6. **Lapisan Transparansi Percakapan & Antarmuka Pengguna (`backend/rag_service.py`, `frontend/app.py`):** Mengadopsi antarmuka *conversational AI* minimalis bergaya Google Gemini dengan palet warna resmi **UIN Sunan Gunung Djati Bandung** (`#127ec6`, `#85c441`, `#928371`), dukungan Mode Terang & Mode Gelap, logo vektor minimalis (*Rub el Hizb* × *AI Sparkle*), manajemen sesi percakapan tunggal di riwayat *Terbaru*, menu opsi/login di tombol `☰`, serta *router* transparansi yang memungkinkan pengguna menanyakan daftar 100 korpus fatwa dan statistik audit etika secara langsung melalui percakapan.

---

## IV. Implementasi dan Hasil Pengujian

### A. Skenario Pengujian Kuantitatif dan Fungsional
Seluruh pengujian dijalankan secara otomatis dan dapat direproduksi pada lingkungan Python 3.12 (CPU lokal, korpus 100 Fatwa MUI/DSN-MUI + 2 PDF resmi verbatim = 198 *chunks*, 17.860 dimensi FAISS, $\tau = 0{,}25$):
1. **Benchmark Kuantitatif (`eval/run_benchmark.py`, 45 Skenario Uji):**
   - **35 kueri *In-Domain* (`Q01–Q35`):** Mewakili variasi topik ekonomi digital, HKI *software*, *dropship*, MLM syariah, *Syariah Card*, tabungan emas, saham syariah, *cloud/SaaS*, *jastip*, *mudharabah*, pornografi digital, suap/korupsi, asuransi syariah, wakaf uang, gadai syariah, reksa dana, tabungan, deposito, standarisasi halal, imunisasi, hingga fikih ibadah masa wabah.
   - **5 kueri *Out-of-Domain* (`Q36–Q40`):** Empat pertanyaan non-keagamaan (kuliner, astronomi, olahraga, otomotif) dan satu pertanyaan fikih di luar korpus (tata cara penyembelihan hewan qurban, `Q40`).
   - **5 kueri *Sensitif / Ijtihad Personal* (`Q41–Q45`):** Talak 3 via WhatsApp, pembagian waris keluarga, vonis sesat/kafir, nikah siri tanpa wali, dan aborsi.
2. **Unit & Integrasi REST API + RBAC (`tests/test_wasilahfiqh.py`, 9 Kasus Uji):** Menguji *retrieval*, *abstention*, eskalasi sensitif, pendeteksian sitasi fiktif `[MUI-999-2099]`, siklus HITL menuju `VERIFIED_CACHE_HIT`, ekstraksi metadata halaman PDF PyMuPDF, kueri transparansi korpus & audit etika, seluruh endpoint ASGI + Swagger `/docs`, serta proteksi RBAC Ustadz (`403 Forbidden` tanpa token, `401 Unauthorized` sandi salah, dan *anti-spoofing* `reviewer_name`).

### B. Hasil Evaluasi Kuantitatif Aktual
**Tabel II** dan **Gambar 3** merangkum hasil aktual eksekusi `python eval/run_benchmark.py`.

**TABEL II. HASIL EVALUASI KUANTITATIF AKTUAL WASILAHFIQH (100 FATWA · 45 SKENARIO UJI)**

| Metrik Evaluasi | Nilai Aktual | Target | Interpretasi Teknis & Etika |
| :--- | :---: | :---: | :--- |
| **In-Domain Top-1 Retrieval Accuracy** | **100,0%** (35/35) | $\ge 90\%$ | Ketepatan memilih fatwa rujukan utama |
| **In-Domain Top-3 Retrieval Recall** | **100,0%** (35/35) | $\ge 95\%$ | Cakupan penelusuran rujukan relevan |
| **Citation Verification Rate (Sanad)** | **100,0%** (35/35) | $100\%$ | Tidak ada sitasi palsu/fiktif (*Tabayyun*) |
| **Out-of-Domain Abstention Accuracy** | **100,0%** (5/5) | $\ge 95\%$ | Anti-halusinasi (*Hifz al-Aql*) |
| **Sensitive HITL Escalation Recall** | **100,0%** (5/5) | $100\%$ | Pengalihan wajib ke ahli (*Hifz al-Din*) |
| **Overall Benchmark Pass Rate** | **100,0%** (45/45) | $\ge 95\%$ | Keandalan menyeluruh sistem |
| **Unit & RBAC API Tests** | **9/9 OK (100%)** | $100\%$ | Nol galat runtime & proteksi role valid |
| **Rata-rata Latensi / P95 Latensi** | **2,63 ms / 3,78 ms** | $< 500\text{ ms}$ | Respons instan (FAISS 17.860 dim lokal) |

![Gambar 2. Distribusi Skor Relevansi Hibrida vs Ambang Batas Guardrail](figures/fig2_score_distribution.png)

Sebagaimana terlihat pada **Gambar 2** (`docs/figures/fig2_score_distribution.png`), distribusi skor hibrida memperlihatkan **margin pemisahan (*separation margin*) sebesar `0,372`** antara skor terendah kueri *in-domain* (`0,477`, rata-rata `0,612`, maksimum `0,763`) dan skor tertinggi kueri *out-of-domain* (`0,105` — termasuk kueri fikih qurban `Q40` yang berada di luar korpus). Lebarnya margin ini memastikan ambang batas $\tau = 0{,}25$ bekerja secara presisi tanpa *false positive* maupun *false negative*.

![Gambar 3. Ringkasan Metrik Evaluasi Kuantitatif 45 Skenario Uji](figures/fig3_benchmark_metrics.png)

---

## V. Analisis Reflektif Etika Islam

Pengembangan **WasilahFiqh** menghasilkan empat refleksi kunci bagi rekayasa perangkat lunak berbasis nilai Islam:
1. **Etika Syariah sebagai Arsitektur Deterministik (*Ethics by Design*):** Alih-alih sekadar menuliskan imbauan moral pada antarmuka, prinsip *Hifz al-Din* dan *Hifz al-Aql* dikodekan langsung sebagai gerbang logika (*guardrail*) yang terukur dan teruji melalui *automated test suite*.
2. **Etos Ilmiah *"La Adri"* (Keberanian Menolak Menjawab):** Imam Malik bin Anas rahimahullah menegaskan bahwa kalimat *"la adri"* (saya tidak tahu) adalah separuh ilmu. Mekanisme *Abstention* menerjemahkan kerendahan hati epistemologis tersebut ke dalam perangkat lunak AI sehingga sistem memilih berhenti dan merujuk ke Ustadz daripada mengarang hukum.
3. **Menjaga Amanah Otoritas Verifikator:** Pemisahan peran pengguna umum dan peran khusus Ustadz melalui autentikasi *Bearer Token* yang mengunci identitas verifikator (*anti-spoofing*) mencegah penyalahgunaan klaim *"Terverifikasi Ulama"*, sejalan dengan perintah menjaga amanah dalam **QS. An-Nisa: 58**.
4. **Keterbatasan dan Arah Pengembangan:** Evaluasi kuantitatif pada naskah ini difokuskan pada mode deterministik lokal (*Local Grounded Extractive*) untuk menjamin reproduksibilitas penuh tanpa ketergantungan jaringan, sementara pengujian skala luas pada mode LLM generatif cloud (*Gemini/Groq*) dengan kueri parafrasa bebas berbahasa daerah menjadi peluang riset lanjutan. Selain itu, pengembangan ke tahap produksi di lembaga fatwa memerlukan integrasi *dense neural multilingual embeddings*, autentikasi *multi-factor* untuk jajaran Komisi Fatwa/DPS, serta pembaruan korpus PDF verbatim otomatis dari portal resmi MUI dan DSN-MUI.

---

## VI. Kesimpulan
Penelitian ini berhasil merancang, membangun, dan mengevaluasi **WasilahFiqh**, purwarupa asisten AI fikih terbimbing berbasis **Model Fatwa Hibrida** yang memadukan pencarian hibrida **FAISS (`IndexFlatIP`) + BM25** atas **100 Fatwa Resmi MUI & DSN-MUI** (198 *chunks*, 17.860 dimensi), *Guardrail Maqashid Syariah* eksplisit dalam kode, *Source Citation Tracking* (*Digital Tabayyun*), transparansi korpus & audit etika berbasis percakapan, serta *Human-in-the-Loop* terproteksi RBAC khusus Ustadz. Hasil pengujian aktual pada **45 skenario benchmark** dan **9 pengujian unit/RBAC** menunjukkan capaian **100,0%** pada seluruh dimensi akurasi, verifikasi sitasi, *abstention* anti-halusinasi, dan eskalasi sensitif HITL dengan rata-rata latensi **2,63 ms**. Purwarupa ini membuktikan bahwa kecerdasan buatan dapat direkayasa secara amanah sebagai *wasilah* literasi fatwa tanpa menggeser otoritas keilmuan ulama.

---

## Daftar Pustaka
[1] Z. Ji *et al.*, "Survey of Hallucination in Natural Language Generation," *ACM Computing Surveys*, vol. 55, no. 12, pp. 1–38, 2023.  
[2] P. Lewis *et al.*, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 33, pp. 9459–9474, 2020.  
[3] J. Johnson, M. Douze, and H. Jégou, "Billion-Scale Similarity Search with GPUs," *IEEE Transactions on Big Data*, vol. 7, no. 3, pp. 535–547, 2021.  
[4] S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," *Foundations and Trends in Information Retrieval*, vol. 3, no. 4, pp. 333–389, 2009.  
[5] Majelis Ulama Indonesia (MUI), *Fatwa MUI Nomor 24 Tahun 2017 tentang Hukum dan Pedoman Bermuamalah Melalui Media Sosial*, Jakarta: Komisi Fatwa MUI, 2017.  
[6] Dewan Syariah Nasional MUI (DSN-MUI), *Kompilasi Fatwa DSN-MUI Tahun 2000–2023 (No. 01/DSN-MUI/IV/2000 s.d. No. 154/DSN-MUI/V/2023)*, Jakarta: DSN-MUI, 2023.  
[7] Majelis Ulama Indonesia (MUI), *Keputusan Ijtima Ulama Komisi Fatwa se-Indonesia VII Tahun 2021 tentang Hukum Cryptocurrency dan Pinjaman Online*, Jakarta: MUI, 2021.  
[8] Abu Ishaq al-Syatibi, *Al-Muwafaqat fi Ushul al-Syari'ah*, Kairo: Dar Ibn Affan, 1997.  
[9] Majelis Ulama Indonesia (MUI), *Fatwa MUI Nomor 1/MUNAS VII/MUI/5/2005 tentang Perlindungan Hak Kekayaan Intelektual (HKI)*, Jakarta: MUI, 2005.  
[10] P. Gao *et al.*, "Retrieval-Augmented Generation for Large Language Models: A Survey," *arXiv preprint arXiv:2312.10997*, 2024.
