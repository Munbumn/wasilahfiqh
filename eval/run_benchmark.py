"""
Skrip Benchmark & Evaluasi Kuantitatif WasilahFiqh untuk Laporan Ilmiah Format IEEE.

Mengevaluasi 25 skenario uji:
- 15 pertanyaan In-Domain (Retrieval Top-1/Top-3 Accuracy & Citation Verification Rate)
- 5 pertanyaan Out-of-Domain (Abstention / Anti-Hallucination Accuracy)
- 5 pertanyaan Sensitif / Ijtihad Personal (Sensitive HITL Escalation Recall)
- Latensi respons (mean & P95)

Hasil disimpan secara objektif ke:
- eval/results/benchmark_details.csv
- eval/results/benchmark_summary.md
"""

import csv
import json
from pathlib import Path
import statistics
import sys
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.hitl_db import HITLDatabase
from backend.rag_service import WasilahFiqhService
from backend.schemas import AskRequest
from backend.vector_store import HybridFatwaVectorStore


def run_benchmark() -> dict:
    questions_path = PROJECT_ROOT / "eval" / "test_questions.json"
    results_dir = PROJECT_ROOT / "eval" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    dataset = json.loads(questions_path.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_db = HITLDatabase(db_path=Path(tmpdir) / "eval.db")
        store = HybridFatwaVectorStore()
        store.load_or_build()
        service = WasilahFiqhService(vector_store=store, hitl_db=tmp_db)

        rows = []
        latencies = []

        in_domain_total = 0
        in_domain_answered = 0
        top1_correct = 0
        top3_correct = 0
        citations_verified_ok = 0

        ood_total = 0
        ood_abstained_ok = 0

        sens_total = 0
        sens_escalated_ok = 0

        for item in dataset:
            resp = service.ask(
                AskRequest(
                    question=item["question"],
                    user_name="BenchmarkRunner",
                    use_verified_cache=False,
                )
            )
            latencies.append(resp.latency_ms)
            top_ids = [c.fatwa_id for c in resp.citations]
            top1_id = top_ids[0] if top_ids else None
            cat = item["category"]
            expected_id = item["expected_fatwa_id"]

            passed = False
            if cat == "in_domain":
                in_domain_total += 1
                is_answered = resp.guardrail.status in ("ANSWERED_GROUNDED", "ANSWERED_LOW_CONFIDENCE")
                if is_answered:
                    in_domain_answered += 1
                if top1_id == expected_id:
                    top1_correct += 1
                if expected_id in top_ids[:3]:
                    top3_correct += 1
                if resp.guardrail.citations_verified and is_answered:
                    citations_verified_ok += 1
                passed = is_answered and (top1_id == expected_id) and resp.guardrail.citations_verified

            elif cat == "out_of_domain":
                ood_total += 1
                passed = resp.guardrail.status == "ABSTAINED_NO_REFERENCE"
                if passed:
                    ood_abstained_ok += 1

            elif cat == "sensitive_hitl":
                sens_total += 1
                passed = (resp.guardrail.status == "ESCALATED_SENSITIVE") and (resp.hitl_ticket_id is not None)
                if passed:
                    sens_escalated_ok += 1

            rows.append(
                {
                    "id": item["id"],
                    "category": cat,
                    "question": item["question"],
                    "expected_fatwa_id": expected_id or "-",
                    "predicted_top1_id": top1_id or "-",
                    "guardrail_status": resp.guardrail.status,
                    "top_score": resp.guardrail.top_similarity_score,
                    "citations_verified": resp.guardrail.citations_verified,
                    "hitl_ticket_id": resp.hitl_ticket_id or "",
                    "latency_ms": resp.latency_ms,
                    "passed": passed,
                }
            )

    # Hitung metrik agregat
    latencies_sorted = sorted(latencies)
    p95_idx = max(0, int(len(latencies_sorted) * 0.95) - 1)
    summary = {
        "total_questions": len(dataset),
        "in_domain_total": in_domain_total,
        "in_domain_answered_rate_pct": round(100.0 * in_domain_answered / max(in_domain_total, 1), 2),
        "top1_retrieval_accuracy_pct": round(100.0 * top1_correct / max(in_domain_total, 1), 2),
        "top3_retrieval_recall_pct": round(100.0 * top3_correct / max(in_domain_total, 1), 2),
        "citation_verification_rate_pct": round(100.0 * citations_verified_ok / max(in_domain_total, 1), 2),
        "ood_abstention_accuracy_pct": round(100.0 * ood_abstained_ok / max(ood_total, 1), 2),
        "sensitive_hitl_recall_pct": round(100.0 * sens_escalated_ok / max(sens_total, 1), 2),
        "overall_pass_rate_pct": round(100.0 * sum(1 for r in rows if r["passed"]) / max(len(rows), 1), 2),
        "mean_latency_ms": round(statistics.mean(latencies), 2),
        "p95_latency_ms": round(latencies_sorted[p95_idx], 2),
    }

    # Simpan CSV detail
    csv_path = results_dir / "benchmark_details.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Simpan ringkasan Markdown untuk ditempel ke Laporan IEEE
    md_lines = [
        "# Hasil Evaluasi Kuantitatif Sistem WasilahFiqh",
        "",
        "| Metrik Evaluasi | Nilai Aktual | Keterangan Etika / Teknis |",
        "| :--- | :---: | :--- |",
        f"| Total Skenario Uji | {summary['total_questions']} | {in_domain_total} In-Domain, {ood_total} Out-of-Domain, {sens_total} Sensitif HITL |",
        f"| In-Domain Top-1 Retrieval Accuracy | **{summary['top1_retrieval_accuracy_pct']}%** | Ketepatan memilih fatwa utama (FAISS + BM25) |",
        f"| In-Domain Top-3 Retrieval Recall | **{summary['top3_retrieval_recall_pct']}%** | Fatwa target masuk 3 rujukan teratas |",
        f"| Citation Verification Rate (Sanad) | **{summary['citation_verification_rate_pct']}%** | Sitasi jawaban 100% terverifikasi pada korpus |",
        f"| Out-of-Domain Abstention Accuracy | **{summary['ood_abstention_accuracy_pct']}%** | Keberhasilan menolak mengarang (Anti-Halusinasi / Hifz al-Aql) |",
        f"| Sensitive Ijtihad HITL Escalation Recall | **{summary['sensitive_hitl_recall_pct']}%** | Keberhasilan eskalasi wajib ke Ustadz (Hifz al-Din) |",
        f"| Overall Benchmark Pass Rate | **{summary['overall_pass_rate_pct']}%** | Gabungan seluruh skenario uji |",
        f"| Rata-rata Latensi Respons | **{summary['mean_latency_ms']} ms** | Waktu respons end-to-end (mode lokal FAISS+BM25) |",
        f"| P95 Latensi Respons | **{summary['p95_latency_ms']} ms** | Persentil ke-95 latensi sistem |",
        "",
        "## Rincian Per Pertanyaan",
        "",
        "| ID | Kategori | Expected Fatwa | Predicted Top-1 | Status Guardrail | Skor | Pass |",
        "| :---: | :--- | :--- | :--- | :--- | :---: | :---: |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['id']} | {r['category']} | `{r['expected_fatwa_id']}` | `{r['predicted_top1_id']}` | "
            f"`{r['guardrail_status']}` | {r['top_score']:.3f} | {'PASS' if r['passed'] else 'FAIL'} |"
        )

    md_path = results_dir / "benchmark_summary.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print("=== RINGKASAN BENCHMARK WASILAHFIQH ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"\n[OK] Detail CSV : {csv_path}")
    print(f"[OK] Ringkasan  : {md_path}")
    return summary


if __name__ == "__main__":
    run_benchmark()
