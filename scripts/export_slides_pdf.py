"""
Generator Slide Presentasi 16:9 Widescreen (Siap Fullscreen 1080p untuk Rekaman Video Demo 5.3).
Menghasilkan: docs/Slide_Presentasi_WasilahFiqh_16x9.pdf (10 Slide).
"""

from pathlib import Path
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
FIG_DIR = DOCS_DIR / "figures"
LOGO_PNG = PROJECT_ROOT / "assets" / "logo_wasilahfiqh.png"

# Ukuran slide widescreen 16:9 (960 x 540 pt -> persis rasio 1920x1080)
SLIDE_W, SLIDE_H = 960, 540
UIN_BLUE = (18 / 255, 126 / 255, 198 / 255)
UIN_BLUE_DARK = (11 / 255, 93 / 255, 148 / 255)
UIN_GREEN = (133 / 255, 196 / 255, 65 / 255)
UIN_GREEN_DARK = (78 / 255, 128 / 255, 25 / 255)
UIN_BRONZE = (146 / 255, 131 / 255, 113 / 255)
INK = (29 / 255, 25 / 255, 22 / 255)
MUTED = (95 / 255, 91 / 255, 86 / 255)
LIGHT_BLUE_BG = (238 / 255, 247 / 255, 253 / 255)
LIGHT_GREEN_BG = (241 / 255, 249 / 255, 230 / 255)
WHITE = (1, 1, 1)


def _ascii_safe(text: str) -> str:
    return (
        text.replace("—", "-")
        .replace("–", "-")
        .replace("→", "->")
        .replace("•", "-")
        .replace("·", "|")
    )


def _chrome(page: pymupdf.Page, slide_no: int, total: int, title: str, subtitle: str = "") -> None:
    title = _ascii_safe(title)
    subtitle = _ascii_safe(subtitle)
    # Top accent bar (UIN Blue + UIN Green)
    page.draw_rect(pymupdf.Rect(0, 0, SLIDE_W * 0.65, 8), color=UIN_BLUE, fill=UIN_BLUE)
    page.draw_rect(pymupdf.Rect(SLIDE_W * 0.65, 0, SLIDE_W, 8), color=UIN_GREEN, fill=UIN_GREEN)
    # Header title
    page.insert_text((44, 52), title, fontsize=22, fontname="hebo", color=UIN_BLUE_DARK)
    if subtitle:
        page.insert_text((44, 72), subtitle, fontsize=11.5, fontname="helv", color=UIN_BRONZE)
    page.draw_line((44, 84), (SLIDE_W - 44, 84), color=(0.84, 0.91, 0.96), width=1.2)
    # Small logo top right
    if LOGO_PNG.exists():
        page.insert_image(pymupdf.Rect(SLIDE_W - 88, 22, SLIDE_W - 44, 66), filename=str(LOGO_PNG))
    # Footer
    page.draw_line((44, SLIDE_H - 36), (SLIDE_W - 44, SLIDE_H - 36), color=(0.88, 0.92, 0.95), width=0.8)
    page.insert_text(
        (44, SLIDE_H - 18),
        "WasilahFiqh · Tugas Besar ICT dan Islam · Teknik Informatika UIN Sunan Gunung Djati Bandung",
        fontsize=9,
        fontname="helv",
        color=MUTED,
    )
    page.insert_text(
        (SLIDE_W - 108, SLIDE_H - 18),
        f"Slide {slide_no} / {total}",
        fontsize=9,
        fontname="hebo",
        color=UIN_BLUE_DARK,
    )


def _draw_card(page: pymupdf.Page, rect: pymupdf.Rect, fill, border, heading: str, bullets: list[str], h_color=UIN_BLUE_DARK) -> None:
    page.draw_rect(rect, color=border, fill=fill, width=1.2, radius=0.05)
    page.insert_text((rect.x0 + 16, rect.y0 + 26), _ascii_safe(heading), fontsize=13.5, fontname="hebo", color=h_color)
    y = rect.y0 + 48
    for b in bullets:
        b_clean = _ascii_safe(b)
        box = pymupdf.Rect(rect.x0 + 16, y, rect.x1 - 14, rect.y1 - 8)
        used = page.insert_textbox(box, f"- {b_clean}", fontsize=11, fontname="helv", color=INK, lineheight=1.35)
        lines = max(1, (len(b_clean) // 48) + 1)
        y += max(22, lines * 16 + 6)
        if used < 0 or y > rect.y1 - 14:
            break


def build_slides() -> None:
    doc = pymupdf.open()
    total = 10

    # --- SLIDE 1: COVER ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    p.draw_rect(pymupdf.Rect(0, 0, SLIDE_W, 14), color=UIN_BLUE, fill=UIN_BLUE)
    p.draw_rect(pymupdf.Rect(0, SLIDE_H - 14, SLIDE_W, SLIDE_H), color=UIN_GREEN, fill=UIN_GREEN)
    if LOGO_PNG.exists():
        p.insert_image(pymupdf.Rect(64, 72, 152, 160), filename=str(LOGO_PNG))
    p.insert_text((176, 102), "TUGAS BESAR ICT DAN ISLAM · TOPIK A", fontsize=12, fontname="hebo", color=UIN_BRONZE)
    p.insert_text((176, 142), "WasilahFiqh", fontsize=40, fontname="hebo", color=UIN_BLUE_DARK)
    p.insert_textbox(
        pymupdf.Rect(64, 178, SLIDE_W - 64, 248),
        "Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida (FAISS-BM25 RAG), Guardrail Maqashid Syariah, dan Human-in-the-Loop Terproteksi Peran",
        fontsize=17,
        fontname="hebo",
        color=INK,
        lineheight=1.32,
    )
    # Team box
    p.draw_rect(pymupdf.Rect(64, 268, SLIDE_W - 64, 396), color=UIN_BLUE, fill=LIGHT_BLUE_BG, width=1.2, radius=0.04)
    p.insert_text((84, 294), "TIM PENGEMBANG - TEKNIK INFORMATIKA, UIN SUNAN GUNUNG DJATI BANDUNG", fontsize=10.5, fontname="hebo", color=UIN_BLUE_DARK)
    p.insert_text((84, 322), "1.  Mochamad Fahmi Rizieq   (1237050074)  -  Project Leader, Lead AI/Software Engineer & Sharia Analyst", fontsize=11.5, fontname="helv", color=INK)
    p.insert_text((84, 346), "2.  Fauzan Ramdhani             (1237050045)  -  Data Engineer (100 Fatwa MUI & FAISS) & QA", fontsize=11.5, fontname="helv", color=INK)
    p.insert_text((84, 370), "3.  Fatma Robbaniyah            (1237050030)  -  UI/UX Designer, Sharia Ethics Reviewer & Technical Writer", fontsize=11.5, fontname="helv", color=INK)
    p.insert_text((64, 434), "Web Live:  https://wasilahfiqh.streamlit.app/", fontsize=11.5, fontname="hebo", color=UIN_GREEN_DARK)
    p.insert_text((64, 456), "GitHub:    https://github.com/Munbumn/wasilahfiqh", fontsize=11.5, fontname="hebo", color=UIN_BLUE_DARK)

    # --- SLIDE 2: LATAR BELAKANG ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 2, total, "1. Latar Belakang & Urgensi Masalah", "Mengapa LLM Generatif Umum Berbahaya Jika Dijadikan Mufti Independen?")
    _draw_card(
        p, pymupdf.Rect(44, 108, 466, 476), LIGHT_BLUE_BG, UIN_BLUE,
        "Ancaman pada LLM Umum",
        [
            "Halusinasi Teks Keagamaan: LLM rentan mengarang nomor fatwa, ayat, atau hadis tanpa sanad otoritatif.",
            "Distorsi Otoritas Ulama: Masyarakat awam memperlakukan jawaban AI seperti fatwa final, padahal AI tidak memiliki ahliyah berijtihad.",
            "Ketiadaan Digital Tabayyun: Chatbot generik tidak menyertakan kutipan halaman asli, tidak menolak mengarang (abstention), dan tidak mengeskalasi isu sensitif ke ulama.",
        ],
    )
    _draw_card(
        p, pymupdf.Rect(494, 108, SLIDE_W - 44, 476), LIGHT_GREEN_BG, UIN_GREEN,
        "Solusi: Model Fatwa Hibrida WasilahFiqh",
        [
            "AI diposisikan sebatas wasilah (instrumen bantu penelusuran), BUKAN mufti independen.",
            "Berbasis korpus terkurasi 100 Fatwa Resmi MUI & DSN-MUI + 2 salinan PDF resmi verbatim DSN-MUI.",
            "Guardrail Maqashid Syariah dikodekan eksplisit: Hifz al-Din, Hifz al-Aql, Digital Tabayyun, & Amanah.",
            "Human-in-the-Loop (HITL) ber-RBAC khusus Ustadz dengan histori percakapan & diskusi lintas pengguna.",
        ],
        h_color=UIN_GREEN_DARK,
    )

    # --- SLIDE 3: LANDASAN SYARIAH DI KODE ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 3, total, "2. Integrasi Maqashid Syariah Eksplisit di Kode", "Etika Islam sebagai Arsitektur Deterministik (Ethics by Design)")
    _draw_card(
        p, pymupdf.Rect(44, 106, 466, 282), LIGHT_GREEN_BG, UIN_GREEN,
        "Hifz al-Din · QS. An-Nahl: 43",
        [
            "sharia_guardrails.py mendeteksi otomatis kasus sensitif (talak, waris, takfir, nikah siri, aborsi).",
            "Menahan jawaban otonom AI & mengeskalasi wajib ke antrean Ustadz (ESCALATED_SENSITIVE) + Penafian Wasilah.",
        ],
        h_color=UIN_GREEN_DARK,
    )
    _draw_card(
        p, pymupdf.Rect(494, 106, SLIDE_W - 44, 282), LIGHT_BLUE_BG, UIN_BLUE,
        "Hifz al-Aql · QS. Al-Isra: 36 & HR. Muslim 5",
        [
            "Mekanisme Threshold Abstention (tau = 0,25) memaksa sistem menolak mengarang jawaban saat kueri di luar korpus.",
            "Menerapkan etos ilmiah ulama 'La Adri' (berani berkata tidak tahu) secara deterministik.",
        ],
    )
    _draw_card(
        p, pymupdf.Rect(44, 300, 466, 478), LIGHT_BLUE_BG, UIN_BLUE,
        "Digital Tabayyun · QS. Al-Hujurat: 6",
        [
            "citation_tracker.py mewajibkan tag [FATWA_ID, hlm. X] dan memindai tag sitasi fiktif dengan regex.",
            "Panel Tabayyun menampilkan kutipan asli verbatim, dalil utama, serta skor FAISS & BM25.",
        ],
    )
    _draw_card(
        p, pymupdf.Rect(494, 300, SLIDE_W - 44, 478), LIGHT_GREEN_BG, UIN_GREEN,
        "Digital Amanah · QS. An-Nisa: 58",
        [
            "auth.py & api.py memproteksi review HITL dengan Bearer Token role Ustadz (403 Forbidden tanpa token).",
            "Nama verifikator dikunci dari sesi akun (anti-spoofing) + Audit Trail SQLite dapat ditanyakan langsung di chat.",
        ],
        h_color=UIN_GREEN_DARK,
    )

    # --- SLIDE 4: ARSITEKTUR SISTEM ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 4, total, "3. Arsitektur Sistem Model Fatwa Hibrida", "Pipeline End-to-End: Streamlit UI · Starlette REST API · FAISS+BM25 · Sharia Guardrails · SQLite HITL")
    p.insert_image(pymupdf.Rect(54, 96, SLIDE_W - 54, 488), filename=str(FIG_DIR / "fig1_architecture.png"))

    # --- SLIDE 5: METODOLOGI HYBRID RAG & KORPUS 100 FATWA ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 5, total, "4. Korpus 100 Fatwa MUI & Formulasi Hybrid RAG", "Penggabungan Indeks Vektor FAISS (IndexFlatIP) dan Pembobotan Leksikal BM25")
    _draw_card(
        p, pymupdf.Rect(44, 108, 466, 476), LIGHT_BLUE_BG, UIN_BLUE,
        "Korpus Terkurasi (100 Fatwa · 198 Chunks)",
        [
            "Akad Dasar & Perbankan: Giro, Tabungan, Deposito, Murabahah, Salam, Istishna', Mudharabah, Musyarakah, MMQ, Ijarah, Rahn, Qardh.",
            "Ekonomi Digital & HKI: E-Money (PDF 12 hal.), Fintech P2P (PDF 14 hal.), Pinjol, Kripto, Online Shop, Dropship, Pembajakan Software/HKI.",
            "Pasar Modal & Asuransi: Saham Syariah, Reksa Dana, ETF Syariah, SBSN, CWLS, Green Sukuk, Asuransi Tabarru'.",
            "Sosial & Medsos: Fatwa Medsos 24/2017, Pornografi, Risywah/Korupsi, Standar Halal, Imunisasi, Wabah, Zakat Fitrah & Bencana, Wakaf Uang.",
        ],
    )
    _draw_card(
        p, pymupdf.Rect(494, 108, SLIDE_W - 44, 476), LIGHT_GREEN_BG, UIN_GREEN,
        "Formulasi Matematis Hybrid Retrieval",
        [
            "Ekstraksi Fitur: Word Unigram + Word Bigram + Char 4-Gram (toleran imbuhan Indonesia) -> 17.860 dimensi vektor.",
            "Vektor FAISS: Sublinear TF-IDF ternormalisasi L2 pada faiss.IndexFlatIP (Cosine Similarity S_vec).",
            "Leksikal BM25 (k1 = 1.5, b = 0.75) ternormalisasi [0, 1] dengan normalisasi transliterasi fikih Arab.",
            "Fusi Hibrida: S_hybrid = min(1, 0.55*S_vec + 0.45*S_lex + beta), ambang batas Abstention tau = 0.25.",
        ],
        h_color=UIN_GREEN_DARK,
    )

    # --- SLIDE 6: ARSITEKTUR DEPENDENSI & FITUR INTERAKSI ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 6, total, "5. Antarmuka Gemini × UIN SGD & Interaksi Multi-Pengguna", "Histori Chat Persisten, Diskusi Pengguna–Ustadz, Mode Terang/Gelap, & REST API Swagger")
    _draw_card(
        p, pymupdf.Rect(44, 108, 466, 476), LIGHT_GREEN_BG, UIN_GREEN,
        "Pengalaman Pengguna & Interaksi Nyata",
        [
            "Desain bersih bergaya Google Gemini dengan palet warna resmi UIN Sunan Gunung Djati Bandung (#127ec6, #85c441, #928371) & Mode Gelap.",
            "Histori Chat Persisten SQLite: seluruh percakapan tersimpan dan muncul di sidebar Riwayat & Diskusi.",
            "Interaksi Antar Pengguna & Ustadz: pengguna lain dan Ustadz dapat berdiskusi langsung di bawah tiap percakapan.",
            "Sinkronisasi Panel Ustadz: jawaban terverifikasi Ustadz otomatis muncul di dalam thread chat pengguna & masuk Verified Cache.",
        ],
        h_color=UIN_GREEN_DARK,
    )
    _draw_card(
        p, pymupdf.Rect(494, 108, SLIDE_W - 44, 476), LIGHT_BLUE_BG, UIN_BLUE,
        "Arsitektur Dependensi & REST API",
        [
            "UI Layer: streamlit, requests, pandas, altair.",
            "API & Auth Layer: starlette, uvicorn, pydantic v2, OpenAPI 3.0 Swagger (/docs), Bearer Token RBAC.",
            "Retrieval & Ingestion: faiss-cpu, numpy, scipy, pymupdf (PDF verbatim parser).",
            "Persistence & LLM: sqlite3 (6 tabel) + local_extractive (offline 0% halusinasi) / Gemini / Groq.",
        ],
    )

    # --- SLIDE 7: HASIL BENCHMARK 45 SKENARIO ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 7, total, "6. Hasil Evaluasi Kuantitatif (45 Skenario Uji & 10 Unit Tests)", "Seluruh Metrik Akurasi, Integritas Sitasi, Abstention, & Eskalasi HITL Mencapai 100,0%")
    p.insert_image(pymupdf.Rect(58, 98, SLIDE_W - 58, 470), filename=str(FIG_DIR / "fig3_benchmark_metrics.png"))
    p.insert_text((62, 492), "Unit, PDF, Multi-User Interaction & RBAC API Tests (tests/test_wasilahfiqh.py): 10/10 OK (100% PASS)", fontsize=11, fontname="hebo", color=UIN_GREEN_DARK)

    # --- SLIDE 8: DISTRIBUSI SKOR & MARGIN ANTI-HALUSINASI ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 8, total, "7. Bukti Matematis Margin Anti-Halusinasi (Abstention)", "Separasi Bersih 0,372 antara Kueri In-Domain (0,477–0,763) vs Out-of-Domain (<= 0,105)")
    p.insert_image(pymupdf.Rect(48, 96, SLIDE_W - 48, 488), filename=str(FIG_DIR / "fig2_score_distribution.png"))

    # --- SLIDE 9: ALUR LIVE DEMO ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 9, total, "8. Skenario Demonstrasi Produk Langsung (Live Demo)", "Aplikasi Live: https://wasilahfiqh.streamlit.app/  ·  Swagger API: /docs")
    _draw_card(
        p, pymupdf.Rect(44, 108, SLIDE_W - 44, 476), LIGHT_BLUE_BG, UIN_BLUE,
        "Urutan 6 Skenario Demo di Aplikasi Live",
        [
            "Skenario 1 (In-Domain & Tabayyun): Uji pertanyaan 'Software Bajakan & HKI' -> tunjukkan sitasi [MUI-01-MUNAS7-2005, hlm. 3] & kutipan asli verbatim.",
            "Skenario 2 (Transparansi Backend): Klik 'Daftar Korpus Fatwa (100 Fatwa)' & 'Tampilkan Audit Etika' langsung di percakapan.",
            "Skenario 3 (Anti-Halusinasi / Hifz al-Aql): Uji Out-of-Domain ('resep rendang') -> sistem menolak mengarang (ABSTAINED_NO_REFERENCE).",
            "Skenario 4 (Sensitif HITL / Hifz al-Din): Uji kasus talak lewat WhatsApp -> otomatis tereskalasi ke antrean Ustadz (ESCALATED_SENSITIVE).",
            "Skenario 5 (Login Role Ustadz & Interaksi): Login via menu ☰ (ustad/password) -> buka Panel Ustadz -> verifikasi -> cek balasan otomatis muncul di chat & komentar diskusi antar pengguna!",
            "Skenario 6 (Mode Gelap & Swagger API): Tunjukkan toggle Mode Gelap di menu ☰ dan dokumentasi REST API interaktif.",
        ],
    )

    # --- SLIDE 10: KESIMPULAN & PENUTUP ---
    p = doc.new_page(width=SLIDE_W, height=SLIDE_H)
    _chrome(p, 10, total, "9. Refleksi Etika Islam & Penutup", "Teknologi AI yang Amanah, Terverifikasi, dan Selaras dengan Maqashid Syariah")
    _draw_card(
        p, pymupdf.Rect(44, 108, 466, 412), LIGHT_GREEN_BG, UIN_GREEN,
        "Kesimpulan Utama",
        [
            "WasilahFiqh membuktikan prinsip Hifz al-Din, Hifz al-Aql, Digital Tabayyun, dan Amanah dapat diimplementasikan eksplisit dan teruji dalam kode.",
            "100% akurasi Top-1, 100% integritas sitasi, 100% abstention anti-halusinasi, dan 100% eskalasi HITL pada 45 skenario uji (2,63 ms).",
            "AI berperan mulia sebagai wasilah literasi 100 Fatwa MUI tanpa menggantikan otoritas ulama.",
        ],
        h_color=UIN_GREEN_DARK,
    )
    _draw_card(
        p, pymupdf.Rect(494, 108, SLIDE_W - 44, 412), LIGHT_BLUE_BG, UIN_BLUE,
        "Tautan Luaran Tugas Besar",
        [
            "Website Live: https://wasilahfiqh.streamlit.app/",
            "GitHub Repo: https://github.com/Munbumn/wasilahfiqh",
            "Laporan IEEE (8 Hal.): docs/Laporan_IEEE_WasilahFiqh.pdf",
            "Deklarasi AI (Pasal 7.2): docs/AI_TRANSPARENCY_DECLARATION.md",
            "Terima kasih — Wassalamu'alaikum Warahmatullahi Wabarakatuh.",
        ],
    )
    p.insert_text(
        (44, 456),
        "Mochamad Fahmi Rizieq (1237050074)  ·  Fauzan Ramdhani (1237050045)  ·  Fatma Robbaniyah (1237050030)",
        fontsize=12,
        fontname="hebo",
        color=UIN_BRONZE,
    )

    out_pdf = DOCS_DIR / "Slide_Presentasi_WasilahFiqh_16x9.pdf"
    doc.save(str(out_pdf))
    doc.close()
    print(f"[OK] Slide Presentasi 16:9 PDF dibuat: {out_pdf} ({total} slide)")


if __name__ == "__main__":
    build_slides()
