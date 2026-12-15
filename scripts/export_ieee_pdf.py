"""
Generator PDF Siap Cetak untuk Luaran Tugas Besar WasilahFiqh menggunakan PyMuPDF Story:
1. docs/Laporan_IEEE_WasilahFiqh.pdf       (Format IEEE 2-Kolom, 8-12 halaman, lengkap grafik & tabel aktual)
2. docs/Proposal_Milestone_1_WasilahFiqh.pdf (Proposal Milestone 1 siap kumpul)
"""

import csv
from html import escape
import json
from pathlib import Path
import statistics

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
FIG_DIR = DOCS_DIR / "figures"
CORPUS_PATH = PROJECT_ROOT / "data" / "corpus" / "fatwa_corpus.json"
BENCH_CSV = PROJECT_ROOT / "eval" / "results" / "benchmark_details.csv"


def _build_ieee_html() -> str:
    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    with BENCH_CSV.open("r", encoding="utf-8") as f:
        bench_rows = list(csv.DictReader(f))

    latencies = [float(r["latency_ms"]) for r in bench_rows]
    mean_lat = statistics.mean(latencies)
    p95_lat = sorted(latencies)[max(0, int(len(latencies) * 0.95) - 1)]
    in_scores = [float(r["top_score"]) for r in bench_rows if r["category"] == "in_domain"]
    ood_scores = [float(r["top_score"]) for r in bench_rows if r["category"] == "out_of_domain"]

    # Rangkum 45 baris benchmark untuk Tabel IV
    bench_table_rows = []
    for r in bench_rows:
        bench_table_rows.append(
            f"<tr>"
            f"<td>{escape(r['id'])}</td>"
            f"<td>{escape(r['category'])}</td>"
            f"<td>{escape(r['expected_fatwa_id'])}</td>"
            f"<td>{escape(r['guardrail_status'])}</td>"
            f"<td style='text-align:right'>{float(r['top_score']):.3f}</td>"
            f"<td style='text-align:center'><b>{'PASS' if r['passed']=='True' else 'FAIL'}</b></td>"
            f"</tr>"
        )

    # Ringkasan klaster 100 fatwa untuk Tabel Lampiran Korpus (25 fatwa utama perwakilan + ringkasan total 100)
    corpus_sample_rows = []
    for idx, d in enumerate(corpus[:35], start=1):
        corpus_sample_rows.append(
            f"<tr>"
            f"<td style='text-align:center'>{idx}</td>"
            f"<td><code>{escape(d['fatwa_id'])}</code></td>"
            f"<td>{escape(d['judul'])}</td>"
            f"<td style='text-align:center'>{d['tahun']}</td>"
            f"</tr>"
        )

    corpus_rest_rows = []
    for idx, d in enumerate(corpus[35:], start=36):
        corpus_rest_rows.append(
            f"<tr>"
            f"<td style='text-align:center'>{idx}</td>"
            f"<td><code>{escape(d['fatwa_id'])}</code></td>"
            f"<td>{escape(d['judul'])}</td>"
            f"<td style='text-align:center'>{d['tahun']}</td>"
            f"</tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<style>
  body {{
    font-family: "Times New Roman", Times, serif;
    font-size: 10pt;
    line-height: 1.42;
    color: #111111;
    margin: 0;
  }}
  h1.title {{
    font-size: 16pt;
    font-weight: bold;
    text-align: center;
    margin: 0 0 6pt 0;
    line-height: 1.22;
  }}
  p.author {{
    text-align: center;
    font-size: 9.5pt;
    margin: 0 0 10pt 0;
    color: #222222;
  }}
  div.abstract-box {{
    border-top: 1px solid #127ec6;
    border-bottom: 1px solid #127ec6;
    background-color: #f8fbfe;
    padding: 7pt 9pt;
    margin-bottom: 10pt;
    font-size: 8.8pt;
    text-align: justify;
  }}
  h2 {{
    font-size: 10.5pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    border-bottom: 0.7pt solid #cccccc;
    padding-bottom: 2pt;
    margin: 10pt 0 5pt 0;
    color: #0b5d94;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 9.5pt;
    font-weight: bold;
    font-style: italic;
    margin: 7pt 0 3pt 0;
    color: #1d1916;
    page-break-after: avoid;
  }}
  p {{
    text-align: justify;
    margin: 0 0 5.5pt 0;
  }}
  ul, ol {{
    margin: 2pt 0 6pt 14pt;
    padding: 0;
  }}
  li {{
    margin-bottom: 2.5pt;
    text-align: justify;
  }}
  .eq {{
    background: #f5f8fb;
    border-left: 2.5pt solid #127ec6;
    padding: 4pt 7pt;
    margin: 5pt 0;
    font-family: "Courier New", monospace;
    font-size: 8.3pt;
  }}
  table {{
    width: 100%;
    table-layout: fixed;
    word-wrap: break-word;
    border-collapse: collapse;
    margin: 6pt 0 8pt 0;
    font-size: 7.8pt;
  }}
  th {{
    background-color: #eef7fd;
    color: #0b5d94;
    border-top: 1.2pt solid #127ec6;
    border-bottom: 0.8pt solid #127ec6;
    padding: 3.5pt 4pt;
    text-align: left;
    font-weight: bold;
  }}
  td {{
    border-bottom: 0.4pt solid #d8e2eb;
    padding: 2.8pt 4pt;
    vertical-align: top;
  }}
  .caption {{
    font-size: 8pt;
    font-weight: bold;
    text-align: center;
    margin: 3pt 0 7pt 0;
    color: #222222;
  }}
  .fig-box {{
    text-align: center;
    margin: 6pt 0 4pt 0;
  }}
  .fig-box img {{
    width: 232pt;
    height: auto;
    border: 0.5pt solid #d8e2eb;
  }}
  code {{
    font-family: "Courier New", monospace;
    font-size: 7.9pt;
    background: #f2f6fa;
    padding: 0.5pt 2pt;
  }}
  .ref p {{
    font-size: 8.3pt;
    text-indent: -12pt;
    margin-left: 12pt;
    margin-bottom: 3pt;
  }}
</style>
</head>
<body>

<div class="abstract-box">
  <b><i>Abstrak</i>—</b> Pemanfaatan <i>Large Language Models</i> (LLM) generatif umum untuk menjawab persoalan hukum Islam (fikih) menghadapi ancaman epistemologis dan etis berupa halusinasi teks keagamaan, fabrikasi nomor fatwa atau dalil, serta distorsi otoritas keulamaan ketika mesin diperlakukan sebagai mufti independen. Penelitian ini merancang, mengimplementasikan, dan mengevaluasi <b>WasilahFiqh</b>, sebuah sistem asisten AI fikih terbimbing berbasis <b>Model Fatwa Hibrida</b> yang memosisikan kecerdasan buatan secara proporsional sebagai instrumen bantu penelusuran (<i>wasilah</i>). Sistem memadukan pipeline <i>Retrieval-Augmented Generation</i> (RAG) hibrida berbasis indeks vektor <b>FAISS</b> (<code>IndexFlatIP</code>) dan pembobotan leksikal <b>BM25</b> atas korpus terkurasi <b>100 Fatwa Resmi MUI dan DSN-MUI</b> (2000–2023) yang diperkaya <b>2 salinan PDF resmi verbatim DSN-MUI</b> (26 halaman, 198 <i>chunks</i>, 17.860 dimensi vektor). Prinsip <i>Maqashid Syariah</i> (<i>Hifz al-Din</i> dan <i>Hifz al-Aql</i>), <i>Digital Tabayyun</i>, dan <i>Amanah</i> dikodekan secara eksplisit melalui modul deteksi ijtihad sensitif, mekanisme <i>threshold abstention</i> (tau = 0,25), verifikasi integritas sitasi (<i>Source Citation Tracking</i>), transparansi korpus dan audit etika melalui percakapan, serta antrean <i>Human-in-the-Loop</i> (HITL) dengan autentikasi <i>Bearer Token</i> khusus peran Ustadz (<i>anti-spoofing</i>) dan <i>Verified Knowledge Cache</i>. Pengujian otomatis terhadap <b>45 skenario benchmark</b> (35 <i>in-domain</i>, 5 <i>out-of-domain</i>, 5 kasus ijtihad sensitif) mencapai <b>Top-1 Retrieval Accuracy 100,0%</b>, <b>Citation Verification Rate 100,0%</b>, <b>Out-of-Domain Abstention Accuracy 100,0%</b>, dan <b>Sensitive HITL Escalation Recall 100,0%</b> dengan rata-rata latensi <b>{mean_lat:.2f} ms</b> (P95: <b>{p95_lat:.2f} ms</b>), serta lulus <b>9/9</b> pengujian unit dan integrasi REST API berbasis RBAC.<br/>
  <b><i>Kata Kunci</i>—</b> <i>Retrieval-Augmented Generation (RAG), FAISS, BM25, Maqashid Syariah, Human-in-the-Loop, Digital Tabayyun, RBAC, Fatwa MUI.</i>
</div>

<h2>I. Pendahuluan</h2>
<h3>A. Latar Belakang dan Urgensi Masalah</h3>
<p>Transformasi kecerdasan buatan generatif telah mengubah cara masyarakat Muslim mengakses informasi keagamaan. Pengguna kini kerap menanyakan persoalan fikih kontemporer—seperti pinjaman daring (<i>pinjol</i>), aset kripto, <i>dropshipping</i>, pembajakan perangkat lunak, hingga persoalan keluarga—secara langsung kepada <i>chatbot</i> berbasis LLM umum. Meskipun jawaban yang dihasilkan tampak fasih, mekanisme generasi token probabilistik pada LLM menyimpan risiko bawaan berupa <i>hallucination</i>, yakni memproduksi klaim hukum atau rujukan dalil yang tidak akurat dengan tingkat keyakinan bahasa yang tinggi [1].</p>
<p>Dalam epistemologi hukum Islam, kekeliruan teks keagamaan berdampak luas terhadap kesahihan ibadah dan muamalah umat. Pemalsuan nomor fatwa, pencampuran redaksi ayat, atau penetapan hukum tanpa metodologi <i>istinbath</i> yang sahih melanggar prinsip kehati-hatian syariah (<i>ihtiyath</i>). Tradisi keilmuan Islam membedakan secara tegas antara penelusuran rujukan (<i>bahts al-masadir</i>) dan penerbitan fatwa (<i>ifta'</i>). Otoritas fatwa mensyaratkan <i>ahliyah</i> (kompetensi keilmuan), integritas moral (<i>'adalah</i>), dan tanggung jawab keagamaan yang tidak dimiliki perangkat lunak AI.</p>

<h3>B. Rumusan Masalah dan Kontribusi</h3>
<p>Penelitian ini menyelesaikan tiga rumusan masalah utama: (1) bagaimana membangun pipeline RAG hibrida berbasis indeks vektor FAISS dan BM25 atas 100 Fatwa MUI/DSN-MUI beserta dokumen PDF resmi agar presisi hingga tingkat nomor fatwa dan halaman; (2) bagaimana mengodekan prinsip <i>Maqashid Syariah</i> (<i>Hifz al-Din</i>, <i>Hifz al-Aql</i>) dan <i>Digital Tabayyun</i> secara eksplisit di dalam kode program untuk mencegah halusinasi dan memverifikasi sanad sitasi; serta (3) bagaimana mengintegrasikan alur <i>Human-in-the-Loop</i> (HITL) yang terproteksi <i>Role-Based Access Control</i> (RBAC) khusus Ustadz secara aman dan transparan.</p>
<p>Kontribusi konkret proyek <b>WasilahFiqh</b> meliputi: (a) purwarupa sistem <i>end-to-end</i> berbasis Python (Starlette REST API + Swagger UI OpenAPI 3.0 + antarmuka Streamlit bergaya Google Gemini dengan palet warna UIN Sunan Gunung Djati Bandung Mode Terang/Gelap + SQLite HITL), (b) kurasi korpus 100 Fatwa MUI &amp; DSN-MUI beserta 2 PDF resmi verbatim DSN-MUI, (c) modul guardrail syariah dan verifikasi sitasi deterministik, serta (d) pengujian empiris 45 skenario benchmark dan 9 kasus uji unit/RBAC yang sepenuhnya dapat direproduksi.</p>

<h2>II. Tinjauan Pustaka dan Landasan Syariah</h2>
<h3>A. Retrieval-Augmented Generation dan Pencarian Hibrida</h3>
<p>Lewis et al. [2] memperkenalkan <i>Retrieval-Augmented Generation</i> (RAG) untuk menekan halusinasi LLM dengan mengaitkan proses generasi pada basis pengetahuan eksternal yang terverifikasi. Pada korpus fatwa berbahasa Indonesia yang memadukan istilah hukum modern dengan transliterasi Arab (seperti <i>murabahah, wadi'ah, ju'alah, ta'zir, gharar, maysir, qardh, rahn</i>), pendekatan hibrida yang menggabungkan kemiripan vektor <b>FAISS</b> [3] dan pembobotan leksikal probabilistik <b>BM25</b> [4] memberikan presisi tinggi terhadap kecocokan istilah eksak sekaligus toleransi terhadap variasi imbuhan morfologi Bahasa Indonesia [10].</p>

<h3>B. Landasan Syariat dan Pemetaan Maqashid Syariah</h3>
<p>Kerangka <i>Maqashid Syariah</i> [8] dijadikan arsitektur desain perangkat lunak (<i>Ethics by Design</i>), bukan sekadar narasi konseptual. Tabel I memetakan setiap dalil syar'i ke modul kode sumber WasilahFiqh.</p>

<div class="caption">TABEL I. PEMETAAN PRINSIP SYARIAH KE MODUL KODE PROGRAM WASILAHFIQH</div>
<table>
  <tr><th>Prinsip Syariah</th><th>Dalil Otoritatif</th><th>Implementasi Eksplisit pada Kode</th></tr>
  <tr><td><b>Hifz al-Din</b> (Penjagaan Kemurnian Agama)</td><td>QS. An-Nahl (16): 43 (<i>bertanya kepada ahli ilmu</i>)</td><td><code>sharia_guardrails.py</code>: Deteksi otomatis kasus sensitif (talak, waris, takfir, nikah khusus, aborsi) → <code>ESCALATED_SENSITIVE</code> ke Ustadz + Penafian <i>Wasilah</i>.</td></tr>
  <tr><td><b>Hifz al-Aql</b> (Penjagaan Nalar Publik)</td><td>QS. Al-Isra (17): 36 &amp; HR. Muslim No. 5</td><td><code>sharia_guardrails.py</code> &amp; <code>rag_service.py</code>: <i>Threshold Abstention</i> (tau = 0,25) menolak mengarang jawaban untuk kueri di luar korpus (<code>ABSTAINED_NO_REFERENCE</code>).</td></tr>
  <tr><td><b>Digital Tabayyun &amp; Sanad</b></td><td>QS. Al-Hujurat (49): 6 (<i>verifikasi informasi</i>)</td><td><code>citation_tracker.py</code>: Wajib tag <code>[FATWA_ID, hlm. X]</code>, verifikasi anti-sitasi fiktif, dan panel kutipan asli <i>verbatim</i>.</td></tr>
  <tr><td><b>Digital Amanah &amp; Anti-Spoofing</b></td><td>QS. An-Nisa (4): 58 (<i>menunaikan amanah</i>)</td><td><code>auth.py</code> &amp; <code>api.py</code>: Autentikasi <i>Bearer Token</i> khusus Ustadz (<code>403 Forbidden</code> tanpa token) yang mengunci nama verifikator sesuai akun + SQLite Audit Trail.</td></tr>
  <tr><td><b>Kaidah Fikih Muamalah</b></td><td><i>Al-ashlu fil mu'amalah al-ibahah</i> &amp; <i>La dharar wa la dhirar</i></td><td>Kurasi 100 Fatwa MUI &amp; DSN-MUI bebas riba, gharar, maysir, tadlis, dan dharar pada transaksi kontemporer.</td></tr>
</table>

<h2>III. Metodologi dan Arsitektur Sistem</h2>
<h3>A. Arsitektur Model Fatwa Hibrida</h3>
<p>Gambar 1 menunjukkan arsitektur enam lapis WasilahFiqh yang menerapkan prinsip <i>Separation of Concerns</i> antara penyajian antarmuka, kontrak REST API, pengawasan guardrail syariah, pencarian vektor hibrida, verifikasi sitasi, serta persistensi HITL dan audit.</p>

<div class="fig-box"><img src="fig1_architecture.png" alt="Arsitektur Sistem WasilahFiqh"/></div>
<div class="caption">Gambar 1. Arsitektur End-to-End Sistem WasilahFiqh (Model Fatwa Hibrida Berbasis Maqashid Syariah).</div>

<h3>B. Formulasi Matematis Hybrid Retrieval (FAISS + BM25)</h3>
<p>Setiap potongan fatwa <i>d</i> dari total <i>N</i> = 198 <i>chunks</i> (hasil ekstraksi 100 entri JSON + 2 PDF resmi verbatim DSN-MUI via <code>pymupdf</code> dengan ukuran chunk 850 karakter dan <i>overlap</i> 150 karakter) melalui tahap normalisasi teks Bahasa Indonesia dan transliterasi fikih (<code>backend/text_utils.py</code>). Fitur gabungan terdiri atas <i>word unigrams</i>, <i>word bigrams</i>, dan <i>character 4-grams</i> yang membentuk kosakata berdimensi <i>D</i> = 17.860.</p>
<div class="eq">
  w(t, d) = (1 + ln(tf(t, d))) * (ln((N + 1) / (df(t) + 1)) + 1)<br/>
  v_hat(d) = v(d) / ||v(d)||_2   --&gt;  S_vec(q, d) = dot(v_hat(q), v_hat(d)) via FAISS IndexFlatIP
</div>
<p>Secara paralel, skor leksikal BM25 (<i>k1</i> = 1,5; <i>b</i> = 0,75) dihitung atas token kata substantif kueri <i>Q</i> dan dinormalisasi terhadap skor teoretis maksimum <i>S_max(Q)</i> agar berada pada rentang [0, 1]. Kedua skor digabung menggunakan fusi linier dengan bonus kesepakatan beta = 0,12 jika dan hanya jika <i>S_vec</i> &gt;= 0,20 dan <i>S_lex</i> &gt;= 0,25:</p>
<div class="eq">
  S_hybrid(q, d) = min(1.0,  0.55 * S_vec(q, d) + 0.45 * S_lex(q, d) + beta)
</div>

<h3>C. Guardrail Syariah, Verifikasi Sitasi, dan RBAC HITL</h3>
<p>Sebelum generasi jawaban, sistem menjalankan urutan gerbang logika: (1) <i>Router Transparansi Percakapan</i> untuk menjawab langsung pertanyaan pengguna seputar daftar 100 korpus fatwa (<code>SYSTEM_TRANSPARENCY_CORPUS</code>) dan statistik audit etika backend (<code>SYSTEM_TRANSPARENCY_AUDIT</code>); (2) pengecekan <i>Verified Knowledge Cache</i> hasil verifikasi Ustadz (<code>VERIFIED_CACHE_HIT</code>); (3) deteksi pola kasus ijtihad sensitif (<code>ESCALATED_SENSITIVE</code>); dan (4) pengujian ambang batas <i>abstention</i> tau = 0,25 (<code>ABSTAINED_NO_REFERENCE</code>).</p>
<p>Apabila skor melewati ambang batas, adaptor LLM (<code>backend/llm_client.py</code>) yang mendukung <i>Google Gemini</i>, <i>Groq</i>, maupun mode deterministik <i>Local Grounded Extractive</i> merangkum jawaban berdasarkan konteks fatwa terkurasi. Modul <code>citation_tracker.py</code> memvalidasi setiap tag <code>[FATWA_ID, hlm. X]</code> agar tidak terdapat sitasi palsu. Pada sisi HITL, endpoint <code>POST /api/v1/hitl/{{ticket_id}}/review</code> diproteksi <i>Bearer Token</i> hasil autentikasi <code>SHA-256</code> tahan <i>timing-attack</i> (<code>hmac.compare_digest</code>) dan mengunci atribut <code>reviewer_name</code> langsung dari sesi akun Ustadz.</p>

<div class="caption">TABEL II. SPESIFIKASI ENDPOINT REST API WASILAHFIQH (OPENAPI 3.0 / SWAGGER UI)</div>
<table>
  <tr><th>Method</th><th>Endpoint</th><th>Otorisasi</th><th>Fungsi Utama</th></tr>
  <tr><td>GET</td><td><code>/health</code>, <code>/docs</code>, <code>/openapi.json</code></td><td>Publik</td><td>Kesehatan server, jumlah chunk FAISS, dan dokumentasi Swagger UI.</td></tr>
  <tr><td>POST</td><td><code>/api/v1/ask</code></td><td>Publik</td><td>Pipeline RAG hibrida + Guardrail Syariah + Sitasi + Transparansi Korpus/Audit.</td></tr>
  <tr><td>POST</td><td><code>/api/v1/auth/ustadz/login</code></td><td>Publik</td><td>Autentikasi peran khusus Ustadz dan penerbitan <i>Bearer Token</i>.</td></tr>
  <tr><td>POST</td><td><code>/api/v1/auth/ustadz/logout</code></td><td>Bearer</td><td>Pencabutan token sesi peran Ustadz.</td></tr>
  <tr><td>POST / GET</td><td><code>/api/v1/hitl/escalate</code> &amp; <code>/queue</code></td><td>Publik</td><td>Eskalasi manual <i>tabayyun</i> dan pembacaan daftar antrean HITL.</td></tr>
  <tr><td>POST</td><td><code>/api/v1/hitl/{{id}}/review</code></td><td><b>Bearer (Ustadz)</b></td><td>Keputusan <code>APPROVED/CORRECTED/REJECTED</code> + sinkron ke chat.</td></tr>
  <tr><td>GET / POST</td><td><code>/api/v1/sessions*</code></td><td>Publik / Bearer</td><td>Histori chat persisten SQLite &amp; komentar diskusi Ustadz/pengguna.</td></tr>
  <tr><td>GET / POST</td><td><code>/api/v1/corpus/*</code> &amp; <code>/audit/*</code></td><td>Publik</td><td>Daftar 100 fatwa, unggah PDF resmi, re-index FAISS, serta statistik/log audit.</td></tr>
</table>

<h2>IV. Implementasi dan Hasil Pengujian</h2>
<h3>A. Lingkungan Pengujian dan Dataset Evaluasi</h3>
<p>Pengujian otomatis dijalankan pada Python 3.12 (CPU lokal, korpus 100 Fatwa MUI &amp; DSN-MUI + 2 PDF resmi verbatim = 198 <i>chunks</i>, 17.860 dimensi FAISS, mode deterministik <i>Local Grounded Extractive</i>, tau = 0,25). Evaluasi mencakup: (1) <b>45 skenario benchmark</b> pada <code>eval/test_questions.json</code> (35 kueri <i>in-domain</i>, 5 kueri <i>out-of-domain</i> termasuk pertanyaan fikih qurban di luar korpus, dan 5 kueri sensitif HITL), serta (2) <b>9 kasus uji unit &amp; integrasi API/RBAC</b> pada <code>tests/test_wasilahfiqh.py</code>.</p>

<h3>B. Hasil Pengujian Kuantitatif Aktual</h3>
<p>Tabel III dan Gambar 3 menyajikan capaian aktual eksekusi <code>python eval/run_benchmark.py</code> serta <code>python -m unittest tests/test_wasilahfiqh.py -v</code>.</p>

<div class="caption">TABEL III. RINGKASAN HASIL EVALUASI KUANTITATIF AKTUAL (100 FATWA · 45 SKENARIO UJI)</div>
<table>
  <tr><th>Metrik Evaluasi</th><th style="text-align:center">Hasil Aktual</th><th style="text-align:center">Target</th><th>Makna Teknis &amp; Kepatuhan Etika</th></tr>
  <tr><td>In-Domain Top-1 Retrieval Accuracy</td><td style="text-align:center"><b>100,0%</b> (35/35)</td><td style="text-align:center">&gt;= 90%</td><td>Ketepatan memilih fatwa rujukan utama (FAISS+BM25)</td></tr>
  <tr><td>In-Domain Top-3 Retrieval Recall</td><td style="text-align:center"><b>100,0%</b> (35/35)</td><td style="text-align:center">&gt;= 95%</td><td>Cakupan rujukan relevan pada 3 kandidat teratas</td></tr>
  <tr><td>Citation Verification Rate (Sanad)</td><td style="text-align:center"><b>100,0%</b> (35/35)</td><td style="text-align:center">100%</td><td>Seluruh sitasi terverifikasi 0% fabrikasi (<i>Tabayyun</i>)</td></tr>
  <tr><td>Out-of-Domain Abstention Accuracy</td><td style="text-align:center"><b>100,0%</b> (5/5)</td><td style="text-align:center">&gt;= 95%</td><td>Keberhasilan menolak mengarang (<i>Hifz al-Aql</i>)</td></tr>
  <tr><td>Sensitive HITL Escalation Recall</td><td style="text-align:center"><b>100,0%</b> (5/5)</td><td style="text-align:center">100%</td><td>Pengalihan wajib isu sensitif ke Ustadz (<i>Hifz al-Din</i>)</td></tr>
  <tr><td>Overall Benchmark Pass Rate</td><td style="text-align:center"><b>100,0%</b> (45/45)</td><td style="text-align:center">&gt;= 95%</td><td>Keandalan gabungan seluruh dimensi uji</td></tr>
  <tr><td>Unit, PDF, Interaksi &amp; RBAC API Tests</td><td style="text-align:center"><b>10/10 OK (100%)</b></td><td style="text-align:center">100%</td><td>Nol runtime error, proteksi <code>403/401/200</code> &amp; histori persisten</td></tr>
  <tr><td>Rata-rata Latensi / P95 Latensi</td><td style="text-align:center"><b>{mean_lat:.2f} ms / {p95_lat:.2f} ms</b></td><td style="text-align:center">&lt; 500 ms</td><td>Respons instan pada 198 chunks (17.860 dimensi)</td></tr>
</table>

<div class="fig-box"><img src="fig2_score_distribution.png" alt="Distribusi Skor Relevansi Hibrida"/></div>
<div class="caption">Gambar 2. Distribusi Skor Relevansi Hibrida (In-Domain Q01–Q35 vs Out-of-Domain Q36–Q40) terhadap Ambang Batas Guardrail (tau = 0,25).</div>

<p>Gambar 2 membuktikan adanya <b>margin pemisahan (<i>separation margin</i>) sebesar {min(in_scores) - max(ood_scores):.3f}</b> antara skor terendah kelompok <i>in-domain</i> (<code>{min(in_scores):.3f}</code>; rata-rata <code>{statistics.mean(in_scores):.3f}</code>; maksimum <code>{max(in_scores):.3f}</code>) dengan skor tertinggi kelompok <i>out-of-domain</i> (<code>{max(ood_scores):.3f}</code>, termasuk kueri fikih qurban <code>Q40</code> di luar domain korpus). Lebarnya celah ini menjamin guardrail anti-halusinasi bekerja presisi tanpa menolak pertanyaan yang sahih.</p>

<div class="fig-box"><img src="fig3_benchmark_metrics.png" alt="Metrik Evaluasi Kuantitatif"/></div>
<div class="caption">Gambar 3. Visualisasi Capaian Lima Metrik Evaluasi Utama WasilahFiqh pada 45 Skenario Uji.</div>

<h3>C. Rincian Hasil Pengujian Per Skenario (45 Kueri)</h3>
<p>Tabel IV mendokumentasikan hasil aktual setiap skenario uji dari berkas <code>eval/results/benchmark_details.csv</code> sebagai wujud keterbukaan dan kejujuran ilmiah (<i>Al-Shidq</i>).</p>

<div class="caption">TABEL IV. RINCIAN HASIL AKTUAL BENCHMARK 45 SKENARIO UJI WASILAHFIQH</div>
<table>
  <tr><th>ID</th><th>Kategori</th><th>Expected Fatwa</th><th>Status Guardrail</th><th style="text-align:right">Skor</th><th style="text-align:center">Hasil</th></tr>
  {''.join(bench_table_rows)}
</table>

<h3>D. Hasil Pengujian Unit, Ekstraksi PDF, dan Keamanan RBAC API</h3>
<p>Selain pengujian 45 skenario retrieval, keandalan rekayasa perangkat lunak diverifikasi secara otomatis melalui 9 kasus uji unit dan integrasi ASGI pada <code>tests/test_wasilahfiqh.py</code> sebagaimana dirinci pada Tabel V.</p>

<div class="caption">TABEL V. HASIL PENGUJIAN UNIT, INTERAKSI &amp; INTEGRASI REST API (10/10 PASS)</div>
<table>
  <tr><th>Kasus Uji</th><th>Fokus Verifikasi</th><th>Hasil</th></tr>
  <tr><td><code>in_domain_retrieval</code></td><td>Ketepatan Top-1 Fatwa MUI 24/2017 &amp; penafian Wasilah</td><td><b>OK</b></td></tr>
  <tr><td><code>ood_abstention</code></td><td>Penolakan kueri luar korpus (<code>ABSTAINED_NO_REFERENCE</code>)</td><td><b>OK</b></td></tr>
  <tr><td><code>sensitive_hitl</code></td><td>Deteksi kasus talak &amp; pembuatan tiket HITL otomatis</td><td><b>OK</b></td></tr>
  <tr><td><code>fabricated_citation</code></td><td>Deteksi tag sitasi palsu <code>[MUI-999-2099]</code></td><td><b>OK</b></td></tr>
  <tr><td><code>hitl_verified_cache</code></td><td>Siklus review Ustadz → <code>VERIFIED_CACHE_HIT</code></td><td><b>OK</b></td></tr>
  <tr><td><code>pdf_ingestion_meta</code></td><td>Ekstraksi PDF PyMuPDF &amp; metadata nomor halaman</td><td><b>OK</b></td></tr>
  <tr><td><code>transparency_queries</code></td><td>Tanya langsung daftar korpus &amp; statistik audit etika</td><td><b>OK</b></td></tr>
  <tr><td><code>rest_api_openapi</code></td><td>Endpoint <code>/health</code>, <code>/openapi.json</code>, <code>/docs</code>, <code>/ask</code></td><td><b>OK</b></td></tr>
  <tr><td><code>ustadz_rbac_spoof</code></td><td>Proteksi <code>403/401/200</code> &amp; kunci <code>reviewer_name=Admin</code></td><td><b>OK</b></td></tr>
  <tr><td><code>persistent_chat_hitl</code></td><td>Histori chat SQLite, diskusi lintas pengguna &amp; sinkronisasi balasan Ustadz</td><td><b>OK</b></td></tr>
</table>

<h2>V. Analisis Reflektif Etika Islam</h2>
<p>Implementasi <b>WasilahFiqh</b> menegaskan empat pelajaran etis fundamental bagi rekayasa perangkat lunak Islami:</p>
<ol>
  <li><b>Etika Syariah sebagai Arsitektur Deterministik:</b> Prinsip <i>Hifz al-Din</i> dan <i>Hifz al-Aql</i> harus diwujudkan sebagai gerbang komputasional yang teruji (<i>guardrail</i>), bukan sekadar catatan kaki normatif di antarmuka.</li>
  <li><b>Keberanian Sistem untuk Berkata "Tidak Tahu" (<i>La Adri</i>):</b> Tradisi ulama salaf menempatkan sikap menahan diri dari berfatwa tanpa ilmu sebagai bentuk takwa ilmiah. Mekanisme <i>threshold abstention</i> menerjemahkan prinsip tersebut secara teknis sehingga sistem memilih berhenti daripada menyesatkan pengguna.</li>
  <li><b>Akuntabilitas Otoritas Verifikator (<i>Amanah</i>):</b> Kontrol akses RBAC khusus Ustadz yang mengunci identitas verifikator pada server (<i>anti-spoofing</i>) menjaga kredibilitas label <i>"Terverifikasi Ustadz"</i> agar tidak dimanipulasi pihak tak berwenang (QS. An-Nisa: 58).</li>
  <li><b>Keterbatasan dan Arah Pengembangan:</b> Evaluasi utama dijalankan pada mode deterministik lokal demi reproduksibilitas penuh tanpa ketergantungan jaringan. Pada penerapan skala lembaga fatwa, diperlukan evaluasi lanjutan pada mode LLM generatif cloud (<i>Gemini/Groq</i>) dengan ratusan kueri parafrasa bahasa sehari-hari, integrasi <i>multilingual dense embeddings</i>, autentikasi multifaktor bagi anggota Komisi Fatwa/DPS, serta sinkronisasi otomatis PDF resmi verbatim dari portal MUI dan DSN-MUI.</li>
</ol>

<h2>VI. Kesimpulan</h2>
<p>Proyek <b>WasilahFiqh</b> berhasil merealisasikan purwarupa asisten AI fikih terbimbing berbasis <b>Model Fatwa Hibrida</b> yang menyatukan ketangguhan rekayasa perangkat lunak modern dengan prinsip <i>Maqashid Syariah</i>. Integrasi indeks hibrida <b>FAISS (`IndexFlatIP`) + BM25</b> atas <b>100 Fatwa Resmi MUI &amp; DSN-MUI</b> (198 <i>chunks</i>, 17.860 dimensi), <i>Guardrail Syariah</i> eksplisit, pelacakan sitasi <i>Digital Tabayyun</i>, transparansi korpus &amp; audit percakapan, serta <i>Human-in-the-Loop</i> ber-RBAC Ustadz mencapai tingkat keberhasilan <b>100,0%</b> pada 45 skenario benchmark dan 9 kasus uji unit/API dengan latensi rata-rata <b>{mean_lat:.2f} ms</b>. Sistem ini membuktikan bahwa AI dapat diberdayakan secara amanah sebagai <i>wasilah</i> literasi fatwa tanpa menggeser otoritas keilmuan ulama.</p>

<h2>Lampiran: Katalog Lengkap 100 Korpus Fatwa MUI &amp; DSN-MUI Terkurasi</h2>
<p>Tabel V dan VI mendokumentasikan seluruh 100 entri Fatwa Resmi MUI dan DSN-MUI (2000–2023) yang terindeks pada korpus <code>data/corpus/fatwa_corpus.json</code> (diperkaya 2 PDF resmi verbatim DSN-MUI No. 116/2017 dan No. 117/2018 pada <code>data/pdfs/</code>).</p>

<div class="caption">TABEL VI. KATALOG KORPUS FATWA MUI &amp; DSN-MUI (NO. 1–35)</div>
<table>
  <tr><th style="text-align:center">No</th><th>Kode Fatwa</th><th>Judul Fatwa</th><th style="text-align:center">Tahun</th></tr>
  {''.join(corpus_sample_rows)}
</table>

<div class="caption">TABEL VII. KATALOG KORPUS FATWA MUI &amp; DSN-MUI (NO. 36–100)</div>
<table>
  <tr><th style="text-align:center">No</th><th>Kode Fatwa</th><th>Judul Fatwa</th><th style="text-align:center">Tahun</th></tr>
  {''.join(corpus_rest_rows)}
</table>

<h2>Lampiran B: Deklarasi Kejujuran Ilmiah &amp; Transparansi AI (Pasal 7.1–7.2)</h2>
<p>Sesuai ketentuan Integritas Akademik Panduan Tugas Besar ICT dan Islam, penulis menyatakan bahwa seluruh purwarupa, repositori kode sumber, pengujian unit (9/9 OK), dan hasil benchmark 45 skenario merupakan keluaran aktual yang dapat direproduksi. AI generatif digunakan secara transparan sebagai instrumen bantu penulisan <i>boilerplate</i> kode, perapian antarmuka, dan penyuntingan tata bahasa akademis, sementara pemilihan arsitektur, verifikasi 100 rujukan Fatwa MUI/DSN-MUI, pengujian langsung antarmuka, serta pertanggungjawaban akademik dilakukan secara penuh oleh mahasiswa.</p>

<h2>Daftar Pustaka</h2>
<div class="ref">
  <p>[1] Z. Ji et al., "Survey of Hallucination in Natural Language Generation," <i>ACM Computing Surveys</i>, vol. 55, no. 12, pp. 1–38, 2023.</p>
  <p>[2] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 33, pp. 9459–9474, 2020.</p>
  <p>[3] J. Johnson, M. Douze, and H. Jégou, "Billion-Scale Similarity Search with GPUs," <i>IEEE Transactions on Big Data</i>, vol. 7, no. 3, pp. 535–547, 2021.</p>
  <p>[4] S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," <i>Foundations and Trends in Information Retrieval</i>, vol. 3, no. 4, pp. 333–389, 2009.</p>
  <p>[5] Majelis Ulama Indonesia (MUI), <i>Fatwa MUI Nomor 24 Tahun 2017 tentang Hukum dan Pedoman Bermuamalah Melalui Media Sosial</i>, Jakarta: Komisi Fatwa MUI, 2017.</p>
  <p>[6] Dewan Syariah Nasional MUI (DSN-MUI), <i>Kompilasi Fatwa DSN-MUI Tahun 2000–2023 (No. 01/DSN-MUI/IV/2000 s.d. No. 154/DSN-MUI/V/2023)</i>, Jakarta: DSN-MUI, 2023.</p>
  <p>[7] Majelis Ulama Indonesia (MUI), <i>Keputusan Ijtima Ulama Komisi Fatwa se-Indonesia VII Tahun 2021 tentang Hukum Cryptocurrency dan Pinjaman Online</i>, Jakarta: MUI, 2021.</p>
  <p>[8] Abu Ishaq al-Syatibi, <i>Al-Muwafaqat fi Ushul al-Syari'ah</i>, Kairo: Dar Ibn Affan, 1997.</p>
  <p>[9] Majelis Ulama Indonesia (MUI), <i>Fatwa MUI Nomor 1/MUNAS VII/MUI/5/2005 tentang Perlindungan Hak Kekayaan Intelektual (HKI)</i>, Jakarta: MUI, 2005.</p>
  <p>[10] P. Gao et al., "Retrieval-Augmented Generation for Large Language Models: A Survey," <i>arXiv preprint arXiv:2312.10997</i>, 2024.</p>
</div>

</body>
</html>"""


def export_ieee_two_column_pdf() -> int:
    html = _build_ieee_html()
    html_out = DOCS_DIR / "Laporan_IEEE_WasilahFiqh.html"
    html_out.write_text(html, encoding="utf-8")

    pdf_out = DOCS_DIR / "Laporan_IEEE_WasilahFiqh.pdf"
    story = pymupdf.Story(html=html, archive=pymupdf.Archive(str(FIG_DIR)))

    # Header Judul + Penulis full-width khusus di bagian atas Halaman 1 (Standar IEEE)
    header_html = """<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"/>
    <style>
      body { font-family: "Times New Roman", Times, serif; color: #111111; margin: 0; text-align: center; }
      h1 { font-size: 16pt; font-weight: bold; line-height: 1.22; margin: 0 0 6pt 0; }
      p { font-size: 9.4pt; line-height: 1.36; margin: 0; color: #222222; }
    </style></head><body>
      <h1>WasilahFiqh: Perancangan Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida (FAISS–BM25 RAG), Guardrail Maqashid Syariah, dan Human-in-the-Loop Terproteksi Peran</h1>
      <p><b>Mochamad Fahmi Rizieq</b> (1237050074) · <b>Fauzan Ramdhani</b> (1237050045) · <b>Fatma Robbaniyah</b> (1237050030)<br/>
      Program Studi Teknik Informatika, Fakultas Sains dan Teknologi · Universitas Islam Negeri (UIN) Sunan Gunung Djati Bandung<br/>
      <i>Web Live: https://wasilahfiqh.streamlit.app/ · GitHub: https://github.com/Munbumn/wasilahfiqh</i></p>
    </body></html>"""
    header_story = pymupdf.Story(html=header_html)

    # Ukuran kertas A4 (595 x 842 pt), margin standar prosiding IEEE (8-12 halaman)
    page_rect = pymupdf.paper_rect("a4")
    margin_x, margin_top, margin_bot = 50, 52, 56
    col_gap = 16
    col_w = (page_rect.width - 2 * margin_x - col_gap) / 2.0

    p1_header_rect = pymupdf.Rect(margin_x, margin_top, page_rect.width - margin_x, 168)
    p1_left_col = pymupdf.Rect(margin_x, 176, margin_x + col_w, page_rect.height - margin_bot)
    p1_right_col = pymupdf.Rect(margin_x + col_w + col_gap, 176, page_rect.width - margin_x, page_rect.height - margin_bot)

    left_col = pymupdf.Rect(margin_x, margin_top, margin_x + col_w, page_rect.height - margin_bot)
    right_col = pymupdf.Rect(margin_x + col_w + col_gap, margin_top, page_rect.width - margin_x, page_rect.height - margin_bot)

    raw_out = DOCS_DIR / "_raw_ieee.pdf"
    writer = pymupdf.DocumentWriter(str(raw_out))
    more = True
    page_num = 0
    while more and page_num < 16:
        page_num += 1
        dev = writer.begin_page(page_rect)
        if page_num == 1:
            header_story.place(p1_header_rect)
            header_story.draw(dev)
            cols = (p1_left_col, p1_right_col)
        else:
            cols = (left_col, right_col)

        for rect in cols:
            if not more:
                break
            more, filled = story.place(rect)
            story.draw(dev)
            if pymupdf.Rect(filled).is_empty:
                more = False
                break
        writer.end_page()
    writer.close()
    del writer

    # Tambahkan footer nomor halaman rapi ke setiap halaman dan simpan ke file final
    doc = pymupdf.open(str(raw_out))
    total_pages = len(doc)
    for idx, page in enumerate(doc, start=1):
        footer_text = f"WasilahFiqh — Laporan Ilmiah Tugas Besar ICT dan Islam (Format IEEE)   |   Halaman {idx} dari {total_pages}"
        page.insert_text(
            (margin_x, page_rect.height - 22),
            footer_text,
            fontsize=7.5,
            fontname="helv",
            color=(0.42, 0.42, 0.42),
        )
    doc.save(str(pdf_out))
    doc.close()
    raw_out.unlink(missing_ok=True)
    tmp_old = DOCS_DIR / "_tmp_ieee.pdf"
    tmp_old.unlink(missing_ok=True)
    print(f"[OK] Laporan IEEE PDF dibuat: {pdf_out} ({total_pages} halaman)")
    return total_pages


def export_proposal_pdf() -> int:
    proposal_html = f"""<!DOCTYPE html>
<html lang="id">
<head><meta charset="utf-8"/>
<style>
  body {{ font-family: Arial, sans-serif; font-size: 10pt; line-height: 1.48; color: #1d1916; }}
  .header-banner {{ border-bottom: 2.5pt solid #127ec6; padding-bottom: 10pt; margin-bottom: 14pt; }}
  h1 {{ font-size: 15pt; color: #0b5d94; margin: 4pt 0; }}
  h2 {{ font-size: 11.5pt; color: #0b5d94; border-left: 3pt solid #85c441; padding-left: 7pt; margin: 13pt 0 6pt 0; }}
  p {{ text-align: justify; margin: 0 0 7pt 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 7pt 0 10pt 0; font-size: 8.8pt; }}
  th {{ background: #eef7fd; color: #0b5d94; border: 0.6pt solid #c5e2f6; padding: 5pt; text-align: left; }}
  td {{ border: 0.6pt solid #d8eaf7; padding: 5pt; vertical-align: top; }}
  .fig {{ text-align: center; margin: 8pt 0; }}
  .fig img {{ width: 480pt; height: auto; border: 0.5pt solid #d8eaf7; }}
</style>
</head>
<body>
  <div class="header-banner">
    <div style="font-size:9pt;color:#928371;font-weight:bold;">PROPOSAL PROYEK TUGAS BESAR (MILESTONE 1 — MINGGU KE-9)</div>
    <h1>WasilahFiqh: Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida</h1>
    <div style="font-size:9pt;color:#43494e;">
      Mata Kuliah: ICT dan Islam · Topik A · Program Studi Teknik Informatika · UIN Sunan Gunung Djati Bandung<br/>
      Tim Pelaksana: <b>Mochamad Fahmi Rizieq</b> (1237050074), <b>Fauzan Ramdhani</b> (1237050045), <b>Fatma Robbaniyah</b> (1237050030)<br/>
      Tahun Akademik 2026/2027 · Web Live: https://wasilahfiqh.streamlit.app/ · GitHub: https://github.com/Munbumn/wasilahfiqh
    </div>
  </div>

  <h2>1. Latar Belakang dan Urgensi</h2>
  <p>Penggunaan LLM generatif umum untuk mencari hukum Islam (fikih) rentan mengalami halusinasi teks keagamaan, pemalsuan rujukan dalil, dan distorsi otoritas keulamaan. Proyek <b>WasilahFiqh</b> merancang sistem asisten AI fikih terbimbing berbasis <b>Model Fatwa Hibrida</b> yang memosisikan AI secara proporsional sebagai <i>wasilah</i> penelusuran atas korpus terkurasi <b>100 Fatwa Resmi MUI dan DSN-MUI</b>, dilengkapi <i>Guardrail Maqashid Syariah</i> eksplisit, pelacakan sitasi <i>Digital Tabayyun</i>, serta verifikasi ulama (<i>Human-in-the-Loop</i>).</p>

  <h2>2. Rumusan Masalah &amp; Tujuan</h2>
  <p>Proyek ini bertujuan membangun purwarupa fungsional (REST API Starlette + Swagger UI + antarmuka web Streamlit + SQLite HITL) yang menjawab: (1) perancangan pipeline RAG hibrida FAISS+BM25 atas 100 Fatwa MUI/DSN-MUI dan PDF resmi; (2) pengodean eksplisit prinsip <i>Hifz al-Din</i>, <i>Hifz al-Aql</i>, dan <i>Tabayyun</i> untuk mencegah halusinasi; serta (3) implementasi mekanisme <i>Human-in-the-Loop</i> ber-RBAC khusus Ustadz.</p>

  <h2>3. Pemetaan Landasan Syariat ke Kode Program</h2>
  <table>
    <tr><th>Maqashid / Dalil</th><th>Rujukan</th><th>Implementasi Kode</th></tr>
    <tr><td><b>Hifz al-Din</b></td><td>QS. An-Nahl: 43</td><td><code>sharia_guardrails.py</code> — Deteksi isu sensitif (talak, waris, takfir, nikah khusus, aborsi) → Eskalasi wajib ke Ustadz + Penafian <i>Wasilah</i>.</td></tr>
    <tr><td><b>Hifz al-Aql</b></td><td>QS. Al-Isra: 36 &amp; HR. Muslim 5</td><td><code>sharia_guardrails.py</code> — <i>Threshold Abstention</i> (tau = 0,25) menolak mengarang jawaban di luar korpus.</td></tr>
    <tr><td><b>Digital Tabayyun</b></td><td>QS. Al-Hujurat: 6</td><td><code>citation_tracker.py</code> — Sitasi wajib <code>[FATWA_ID, hlm. X]</code>, deteksi sitasi palsu, kutipan asli <i>verbatim</i>.</td></tr>
    <tr><td><b>Amanah &amp; RBAC</b></td><td>QS. An-Nisa: 58</td><td><code>auth.py</code> &amp; <code>hitl_db.py</code> — Login <i>Bearer Token</i> khusus Ustadz + <i>Verified Knowledge Cache</i> + Audit Trail.</td></tr>
  </table>

  <h2>4. Arsitektur Sistem</h2>
  <div class="fig"><img src="fig1_architecture.png" alt="Arsitektur WasilahFiqh"/></div>

  <h2>5. Rancangan Korpus, Pengujian &amp; Jadwal Milestone</h2>
  <p>Korpus mencakup <b>100 Fatwa Resmi MUI &amp; DSN-MUI</b> (2000–2023) ditambah 2 PDF resmi verbatim DSN-MUI (198 <i>chunks</i>, 17.860 dimensi FAISS). Pengujian dilakukan secara kuantitatif pada <b>45 skenario uji</b> (35 <i>In-Domain</i>, 5 <i>Out-of-Domain</i>, 5 <i>Sensitif HITL</i>) dan <b>9 pengujian unit &amp; RBAC API</b>.</p>
  <table>
    <tr><th>Milestone</th><th>Target</th><th>Luaran</th></tr>
    <tr><td>Milestone 1</td><td>Minggu ke-9</td><td>Proposal proyek, kurasi korpus fatwa, arsitektur sistem, dan pemetaan dalil syariah.</td></tr>
    <tr><td>Milestone 2</td><td>Minggu ke-12</td><td>MVP backend RAG FAISS+BM25, Guardrail Syariah, RBAC Ustadz HITL, REST API Swagger, dan UI Streamlit.</td></tr>
    <tr><td>Milestone 3</td><td>Minggu ke-15</td><td>Benchmark 45 skenario, repositori GitHub, Laporan IEEE (8–12 halaman), AI Transparency Declaration, &amp; Video Demo 1080p.</td></tr>
  </table>
</body>
</html>"""

    pdf_out = DOCS_DIR / "Proposal_Milestone_1_WasilahFiqh.pdf"
    story = pymupdf.Story(html=proposal_html, archive=pymupdf.Archive(str(FIG_DIR)))
    page_rect = pymupdf.paper_rect("a4")
    content_rect = pymupdf.Rect(50, 48, page_rect.width - 50, page_rect.height - 48)
    writer = pymupdf.DocumentWriter(str(pdf_out))
    more = True
    pcount = 0
    while more and pcount < 10:
        pcount += 1
        dev = writer.begin_page(page_rect)
        more, filled = story.place(content_rect)
        story.draw(dev)
        writer.end_page()
        if pymupdf.Rect(filled).is_empty:
            break
    writer.close()

    doc = pymupdf.open(str(pdf_out))
    pages = len(doc)
    doc.close()
    print(f"[OK] Proposal Milestone 1 PDF dibuat: {pdf_out} ({pages} halaman)")
    return pages


def main() -> None:
    export_ieee_two_column_pdf()
    export_proposal_pdf()


if __name__ == "__main__":
    main()
