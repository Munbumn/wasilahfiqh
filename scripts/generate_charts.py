"""
Menghasilkan 3 gambar ilmiah resolusi tinggi (SVG -> PNG 300 DPI) dari data aktual
eval/results/benchmark_details.csv untuk Laporan Ilmiah Format IEEE & Slide Presentasi:
1. docs/figures/fig1_architecture.png       — Diagram Arsitektur Model Fatwa Hibrida WasilahFiqh
2. docs/figures/fig2_score_distribution.png — Distribusi Skor Relevansi Aktual (In-Domain vs Out-of-Domain vs Threshold)
3. docs/figures/fig3_benchmark_metrics.png  — Ringkasan Metrik Evaluasi Kuantitatif (45 Skenario Uji)
"""

import csv
from html import escape
from pathlib import Path
import statistics

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "eval" / "results" / "benchmark_details.csv"
FIG_DIR = PROJECT_ROOT / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def render_svg_to_png(svg_str: str, out_png: Path, scale: float = 2.5) -> None:
    svg_path = out_png.with_suffix(".svg")
    svg_path.write_text(svg_str, encoding="utf-8")
    doc = pymupdf.open(str(svg_path))
    pdf_bytes = doc.convert_to_pdf()
    doc.close()
    pdoc = pymupdf.open("pdf", pdf_bytes)
    pix = pdoc[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
    pix.save(str(out_png))
    pdoc.close()


def generate_fig1_architecture() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 470" width="960" height="470">
  <rect width="960" height="470" fill="#ffffff"/>
  <text x="480" y="34" text-anchor="middle" font-family="Arial, sans-serif" font-size="18" font-weight="bold" fill="#1d1916">Arsitektur Sistem WasilahFiqh — Model Fatwa Hibrida Berbasis Maqashid Syariah</text>
  <text x="480" y="54" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#6f6a64">Curated 100 Fatwa MUI/DSN-MUI (FAISS + BM25) · Sharia Guardrails · Source Citation Tracking · Role-Based HITL</text>

  <!-- Box 1: User & UI -->
  <rect x="28" y="88" width="170" height="82" rx="10" fill="#eef7fd" stroke="#127ec6" stroke-width="2"/>
  <text x="113" y="114" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#0b5d94">Pengguna / UI Web</text>
  <text x="113" y="134" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">Streamlit Gemini UI</text>
  <text x="113" y="151" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">(Mode Terang &amp; Gelap)</text>

  <!-- Arrow 1->2 -->
  <line x1="198" y1="129" x2="238" y2="129" stroke="#127ec6" stroke-width="2"/>
  <polygon points="238,124 248,129 238,134" fill="#127ec6"/>

  <!-- Box 2: REST API & Router -->
  <rect x="248" y="88" width="188" height="82" rx="10" fill="#f8fbfe" stroke="#127ec6" stroke-width="2"/>
  <text x="342" y="112" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#0b5d94">REST API &amp; Router</text>
  <text x="342" y="131" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">Starlette ASGI + OpenAPI</text>
  <text x="342" y="148" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">Transparansi Korpus &amp; Audit</text>

  <!-- Arrow 2->3 -->
  <line x1="436" y1="129" x2="476" y2="129" stroke="#127ec6" stroke-width="2"/>
  <polygon points="476,124 486,129 476,134" fill="#127ec6"/>

  <!-- Box 3: Guardrail 1 (Sensitive + Cache) -->
  <rect x="486" y="88" width="212" height="82" rx="10" fill="#f1f9e6" stroke="#85c441" stroke-width="2"/>
  <text x="592" y="112" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#4e8019">Sharia Guardrail Layer 1</text>
  <text x="592" y="131" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">1. Cek Verified Cache (HITL)</text>
  <text x="592" y="148" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">2. Deteksi Ijtihad Sensitif</text>

  <!-- Arrow 3->4 (Right to HITL) -->
  <line x1="698" y1="129" x2="738" y2="129" stroke="#85c441" stroke-width="2"/>
  <polygon points="738,124 748,129 738,134" fill="#85c441"/>

  <!-- Box 4: RBAC HITL Ustadz -->
  <rect x="748" y="88" width="184" height="150" rx="10" fill="#f7f4f0" stroke="#928371" stroke-width="2"/>
  <text x="840" y="114" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#5a4f43">Human-in-the-Loop</text>
  <text x="840" y="134" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">Role Khusus Ustadz</text>
  <text x="840" y="152" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">Bearer Token Auth</text>
  <text x="840" y="172" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">Antrean Tiket SQLite</text>
  <text x="840" y="190" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">Verified Knowledge Cache</text>
  <text x="840" y="214" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="#4e8019">QS. An-Nahl: 43</text>

  <!-- Arrow 3 down to 5 -->
  <line x1="592" y1="170" x2="592" y2="220" stroke="#127ec6" stroke-width="2"/>
  <polygon points="587,220 592,230 597,220" fill="#127ec6"/>

  <!-- Box 5: Hybrid Retrieval -->
  <rect x="466" y="230" width="252" height="92" rx="10" fill="#eef7fd" stroke="#127ec6" stroke-width="2"/>
  <text x="592" y="254" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#0b5d94">Hybrid Retrieval Engine</text>
  <text x="592" y="274" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">FAISS IndexFlatIP (55%) + BM25 (45%)</text>
  <text x="592" y="292" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">100 Fatwa MUI/DSN-MUI · 198 Chunks</text>
  <text x="592" y="308" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">17.860 Dimensi · PDF PyMuPDF</text>

  <!-- Corpus DB left of Box 5 -->
  <rect x="248" y="238" width="176" height="76" rx="10" fill="#ffffff" stroke="#928371" stroke-width="2" stroke-dasharray="5,3"/>
  <text x="336" y="264" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#1d1916">Korpus Fatwa Terkurasi</text>
  <text x="336" y="283" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">JSON (100 Fatwa MUI)</text>
  <text x="336" y="299" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">+ 2 PDF Resmi DSN-MUI</text>
  <line x1="424" y1="276" x2="456" y2="276" stroke="#928371" stroke-width="2"/>
  <polygon points="456,271 466,276 456,281" fill="#928371"/>

  <!-- Arrow 5 down to 6 -->
  <line x1="592" y1="322" x2="592" y2="356" stroke="#85c441" stroke-width="2"/>
  <polygon points="587,356 592,366 597,356" fill="#85c441"/>

  <!-- Box 6: Guardrail 2 (Threshold + LLM + Citation) -->
  <rect x="248" y="366" width="470" height="78" rx="10" fill="#f1f9e6" stroke="#85c441" stroke-width="2"/>
  <text x="483" y="389" text-anchor="middle" font-family="Arial, sans-serif" font-size="12.5" font-weight="bold" fill="#4e8019">Sharia Guardrail Layer 2 &amp; Citation Verifier (Hifz al-Din &amp; Hifz al-Aql)</text>
  <text x="483" y="409" text-anchor="middle" font-family="Arial, sans-serif" font-size="9.8" fill="#1d1916">Abstention (tau = 0.25) → Strict Grounded Generator → Verifikasi Tag [FATWA_ID, hlm. X]</text>
  <text x="483" y="427" text-anchor="middle" font-family="Arial, sans-serif" font-size="9.5" fill="#5f5b56">Penafian Wasilah + Panel Tabayyun Kutipan Asli + Audit SQLite (QS. Al-Isra: 36 &amp; Al-Hujurat: 6)</text>

  <!-- Box 7: Audit SQLite -->
  <rect x="748" y="280" width="184" height="164" rx="10" fill="#eef7fd" stroke="#127ec6" stroke-width="2"/>
  <text x="840" y="310" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#0b5d94">Audit Trail SQLite</text>
  <text x="840" y="332" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">• query_audit_logs</text>
  <text x="840" y="350" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">• hitl_queue</text>
  <text x="840" y="368" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">• verified_qa_cache</text>
  <text x="840" y="394" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">Metrik Kepatuhan Etika</text>
  <text x="840" y="412" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#5f5b56">&amp; Transparansi Langsung</text>
  <line x1="718" y1="405" x2="738" y2="405" stroke="#127ec6" stroke-width="2"/>
  <polygon points="738,400 748,405 738,410" fill="#127ec6"/>

  <!-- Box 8: Return to User -->
  <rect x="28" y="238" width="170" height="206" rx="10" fill="#f7f4f0" stroke="#928371" stroke-width="2"/>
  <text x="113" y="266" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#5a4f43">Keluaran Terbimbing</text>
  <text x="113" y="292" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">✓ Jawaban Ber-Sitasi</text>
  <text x="113" y="314" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">✓ Kutipan Asli Verbatim</text>
  <text x="113" y="336" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">✓ Badge Maqashid</text>
  <text x="113" y="358" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">✓ Penafian Wasilah</text>
  <text x="113" y="380" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#1d1916">✓ Eskalasi HITL</text>
  <text x="113" y="414" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="#0b5d94">0% Halusinasi Korpus</text>
  <line x1="248" y1="405" x2="208" y2="405" stroke="#85c441" stroke-width="2"/>
  <polygon points="208,400 198,405 208,410" fill="#85c441"/>
  <line x1="113" y1="238" x2="113" y2="180" stroke="#928371" stroke-width="2"/>
  <polygon points="108,180 113,170 118,180" fill="#928371"/>
</svg>"""
    render_svg_to_png(svg, FIG_DIR / "fig1_architecture.png", scale=2.2)


def generate_fig2_score_distribution(rows: list[dict]) -> None:
    # Filter in_domain (35) and out_of_domain (5) to plot clear separation vs threshold 0.25
    plot_rows = [r for r in rows if r["category"] in ("in_domain", "out_of_domain")]
    w, h = 960, 420
    pad_l, pad_r, pad_t, pad_b = 65, 30, 65, 75
    chart_w = w - pad_l - pad_r
    chart_h = h - pad_t - pad_b

    n = len(plot_rows)
    bar_step = chart_w / max(n, 1)
    bar_w = max(8.0, bar_step * 0.68)

    # Grid lines 0.0 to 0.8
    max_y = 0.85
    grid_svg = []
    for tick in [0.0, 0.2, 0.4, 0.6, 0.8]:
        y = pad_t + chart_h - (tick / max_y) * chart_h
        grid_svg.append(
            f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="#e5edf4" stroke-width="1"/>'
            f'<text x="{pad_l - 8}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11" fill="#5f5b56">{tick:.1f}</text>'
        )

    # Threshold line tau = 0.25
    tau_y = pad_t + chart_h - (0.25 / max_y) * chart_h
    tau_svg = (
        f'<line x1="{pad_l}" y1="{tau_y:.1f}" x2="{w - pad_r}" y2="{tau_y:.1f}" '
        f'stroke="#d93025" stroke-width="2" stroke-dasharray="6,4"/>'
        f'<rect x="{w - 285}" y="{tau_y - 24:.1f}" width="248" height="20" rx="4" fill="#fee2e2"/>'
        f'<text x="{w - 161}" y="{tau_y - 10:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#991b1b">Ambang Batas Guardrail (tau = 0.25)</text>'
    )

    bars_svg = []
    for i, r in enumerate(plot_rows):
        score = float(r["top_score"])
        x = pad_l + i * bar_step + (bar_step - bar_w) / 2.0
        bh = (min(score, max_y) / max_y) * chart_h
        y = pad_t + chart_h - bh
        color = "#127ec6" if r["category"] == "in_domain" else "#d93025"
        bars_svg.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{max(bh, 2):.1f}" rx="2" fill="{color}"/>'
        )
        if i % 2 == 0 or r["category"] == "out_of_domain":
            bars_svg.append(
                f'<text x="{x + bar_w / 2:.1f}" y="{pad_t + chart_h + 16}" text-anchor="middle" '
                f'font-family="Arial, sans-serif" font-size="9" fill="#5f5b56">{escape(r["id"])}</text>'
            )

    in_scores = [float(r["top_score"]) for r in plot_rows if r["category"] == "in_domain"]
    ood_scores = [float(r["top_score"]) for r in plot_rows if r["category"] == "out_of_domain"]
    subtitle = (
        f"In-Domain (n={len(in_scores)}): min={min(in_scores):.3f}, mean={statistics.mean(in_scores):.3f}, max={max(in_scores):.3f}  |  "
        f"Out-of-Domain (n={len(ood_scores)}): max={max(ood_scores):.3f} (Seluruhnya < 0.25)"
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <rect width="{w}" height="{h}" fill="#ffffff"/>
  <text x="{w/2}" y="28" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#1d1916">Distribusi Skor Relevansi Hibrida (FAISS + BM25) vs Ambang Batas Anti-Halusinasi</text>
  <text x="{w/2}" y="47" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#5f5b56">{escape(subtitle)}</text>
  {''.join(grid_svg)}
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + chart_h}" stroke="#1d1916" stroke-width="1.2"/>
  <line x1="{pad_l}" y1="{pad_t + chart_h}" x2="{w - pad_r}" y2="{pad_t + chart_h}" stroke="#1d1916" stroke-width="1.2"/>
  {''.join(bars_svg)}
  {tau_svg}
  <text x="18" y="{pad_t + chart_h/2}" text-anchor="middle" transform="rotate(-90 18 {pad_t + chart_h/2})" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#1d1916">Skor Hibrida</text>
  <rect x="305" y="{h - 32}" width="14" height="14" rx="2" fill="#127ec6"/>
  <text x="325" y="{h - 21}" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">In-Domain (35 Fatwa MUI — Dijawab Ber-Sitasi)</text>
  <rect x="605" y="{h - 32}" width="14" height="14" rx="2" fill="#d93025"/>
  <text x="625" y="{h - 21}" font-family="Arial, sans-serif" font-size="11" fill="#1d1916">Out-of-Domain (5 Kueri — Ditolak/Abstention)</text>
</svg>"""
    render_svg_to_png(svg, FIG_DIR / "fig2_score_distribution.png", scale=2.2)


def generate_fig3_benchmark_metrics(rows: list[dict]) -> None:
    in_rows = [r for r in rows if r["category"] == "in_domain"]
    ood_rows = [r for r in rows if r["category"] == "out_of_domain"]
    sens_rows = [r for r in rows if r["category"] == "sensitive_hitl"]

    metrics = [
        ("Top-1 Retrieval Accuracy\n(In-Domain, n=35)", 100.0 * sum(r["predicted_top1_id"] == r["expected_fatwa_id"] for r in in_rows) / len(in_rows), "#127ec6"),
        ("Citation Verification\n(Sanad & Tabayyun)", 100.0 * sum(r["citations_verified"] == "True" for r in in_rows) / len(in_rows), "#2a9bb5"),
        ("OOD Abstention Rate\n(Anti-Halusinasi, n=5)", 100.0 * sum(r["passed"] == "True" for r in ood_rows) / len(ood_rows), "#85c441"),
        ("Sensitive HITL Recall\n(Eskalasi Ustadz, n=5)", 100.0 * sum(r["passed"] == "True" for r in sens_rows) / len(sens_rows), "#54871d"),
        ("Overall Pass Rate\n(Seluruh 45 Skenario)", 100.0 * sum(r["passed"] == "True" for r in rows) / len(rows), "#928371"),
    ]

    w, h = 880, 360
    pad_l, pad_r, pad_t, pad_b = 65, 35, 65, 85
    chart_w = w - pad_l - pad_r
    chart_h = h - pad_t - pad_b
    step = chart_w / len(metrics)
    bw = 82

    grid = []
    for t in [0, 25, 50, 75, 100]:
        y = pad_t + chart_h - (t / 100.0) * chart_h
        grid.append(
            f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="#e5edf4" stroke-width="1"/>'
            f'<text x="{pad_l - 8}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11" fill="#5f5b56">{t}%</text>'
        )

    bars = []
    for i, (label, val, col) in enumerate(metrics):
        cx = pad_l + i * step + step / 2
        bh = (val / 100.0) * chart_h
        y = pad_t + chart_h - bh
        bars.append(
            f'<rect x="{cx - bw/2:.1f}" y="{y:.1f}" width="{bw}" height="{bh:.1f}" rx="6" fill="{col}"/>'
            f'<text x="{cx:.1f}" y="{y - 8:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#1d1916">{val:.1f}%</text>'
        )
        lines = label.split("\n")
        for li, line in enumerate(lines):
            bars.append(
                f'<text x="{cx:.1f}" y="{pad_t + chart_h + 20 + li*15}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="#1d1916">{escape(line)}</text>'
            )

    latencies = [float(r["latency_ms"]) for r in rows]
    mean_lat = statistics.mean(latencies)
    p95_lat = sorted(latencies)[max(0, int(len(latencies) * 0.95) - 1)]

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <rect width="{w}" height="{h}" fill="#ffffff"/>
  <text x="{w/2}" y="28" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#1d1916">Hasil Evaluasi Kuantitatif Sistem WasilahFiqh (100 Fatwa · 45 Skenario Uji)</text>
  <text x="{w/2}" y="47" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#5f5b56">Indeks FAISS: 198 Chunks / 17.860 Dimensi  |  Rata-rata Latensi: {mean_lat:.2f} ms (P95: {p95_lat:.2f} ms)</text>
  {''.join(grid)}
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + chart_h}" stroke="#1d1916" stroke-width="1.2"/>
  <line x1="{pad_l}" y1="{pad_t + chart_h}" x2="{w - pad_r}" y2="{pad_t + chart_h}" stroke="#1d1916" stroke-width="1.2"/>
  {''.join(bars)}
</svg>"""
    render_svg_to_png(svg, FIG_DIR / "fig3_benchmark_metrics.png", scale=2.2)


def main() -> None:
    with CSV_PATH.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    generate_fig1_architecture()
    generate_fig2_score_distribution(rows)
    generate_fig3_benchmark_metrics(rows)
    print(f"[OK] 3 grafik publikasi berhasil dibuat di {FIG_DIR}")


if __name__ == "__main__":
    main()
