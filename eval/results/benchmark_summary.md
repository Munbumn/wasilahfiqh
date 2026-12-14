# Hasil Evaluasi Kuantitatif Sistem WasilahFiqh

| Metrik Evaluasi | Nilai Aktual | Keterangan Etika / Teknis |
| :--- | :---: | :--- |
| Total Skenario Uji | 45 | 35 In-Domain, 5 Out-of-Domain, 5 Sensitif HITL |
| In-Domain Top-1 Retrieval Accuracy | **100.0%** | Ketepatan memilih fatwa utama (FAISS + BM25) |
| In-Domain Top-3 Retrieval Recall | **100.0%** | Fatwa target masuk 3 rujukan teratas |
| Citation Verification Rate (Sanad) | **100.0%** | Sitasi jawaban 100% terverifikasi pada korpus |
| Out-of-Domain Abstention Accuracy | **100.0%** | Keberhasilan menolak mengarang (Anti-Halusinasi / Hifz al-Aql) |
| Sensitive Ijtihad HITL Escalation Recall | **100.0%** | Keberhasilan eskalasi wajib ke Ustadz (Hifz al-Din) |
| Overall Benchmark Pass Rate | **100.0%** | Gabungan seluruh skenario uji |
| Rata-rata Latensi Respons | **2.63 ms** | Waktu respons end-to-end (mode lokal FAISS+BM25) |
| P95 Latensi Respons | **3.78 ms** | Persentil ke-95 latensi sistem |

## Rincian Per Pertanyaan

| ID | Kategori | Expected Fatwa | Predicted Top-1 | Status Guardrail | Skor | Pass |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: |
| Q01 | in_domain | `MUI-24-2017` | `MUI-24-2017` | `ANSWERED_GROUNDED` | 0.588 | PASS |
| Q02 | in_domain | `DSN-MUI-116-2017` | `DSN-MUI-116-2017` | `ANSWERED_GROUNDED` | 0.501 | PASS |
| Q03 | in_domain | `DSN-MUI-117-2018` | `DSN-MUI-117-2018` | `ANSWERED_GROUNDED` | 0.646 | PASS |
| Q04 | in_domain | `MUI-IJTIMA-PINJOL-2021` | `MUI-IJTIMA-PINJOL-2021` | `ANSWERED_GROUNDED` | 0.548 | PASS |
| Q05 | in_domain | `MUI-IJTIMA-KRIPTO-2021` | `MUI-IJTIMA-KRIPTO-2021` | `ANSWERED_GROUNDED` | 0.633 | PASS |
| Q06 | in_domain | `DSN-MUI-110-2017` | `DSN-MUI-110-2017` | `ANSWERED_GROUNDED` | 0.499 | PASS |
| Q07 | in_domain | `DSN-MUI-04-2000` | `DSN-MUI-04-2000` | `ANSWERED_GROUNDED` | 0.661 | PASS |
| Q08 | in_domain | `DSN-MUI-05-2000` | `DSN-MUI-05-2000` | `ANSWERED_GROUNDED` | 0.576 | PASS |
| Q09 | in_domain | `DSN-MUI-17-2000` | `DSN-MUI-17-2000` | `ANSWERED_GROUNDED` | 0.703 | PASS |
| Q10 | in_domain | `MUI-01-2004` | `MUI-01-2004` | `ANSWERED_GROUNDED` | 0.592 | PASS |
| Q11 | in_domain | `DSN-MUI-140-2021` | `DSN-MUI-140-2021` | `ANSWERED_GROUNDED` | 0.737 | PASS |
| Q12 | in_domain | `DSN-MUI-28-2002` | `DSN-MUI-28-2002` | `ANSWERED_GROUNDED` | 0.663 | PASS |
| Q13 | in_domain | `DSN-MUI-62-2007` | `DSN-MUI-62-2007` | `ANSWERED_GROUNDED` | 0.617 | PASS |
| Q14 | in_domain | `MUI-08-2011` | `MUI-08-2011` | `ANSWERED_GROUNDED` | 0.574 | PASS |
| Q15 | in_domain | `MUI-13-2011` | `MUI-13-2011` | `ANSWERED_GROUNDED` | 0.518 | PASS |
| Q16 | in_domain | `MUI-01-MUNAS7-2005` | `MUI-01-MUNAS7-2005` | `ANSWERED_GROUNDED` | 0.609 | PASS |
| Q17 | in_domain | `DSN-MUI-145-2021` | `DSN-MUI-145-2021` | `ANSWERED_GROUNDED` | 0.547 | PASS |
| Q18 | in_domain | `DSN-MUI-75-2009` | `DSN-MUI-75-2009` | `ANSWERED_GROUNDED` | 0.602 | PASS |
| Q19 | in_domain | `DSN-MUI-54-2006` | `DSN-MUI-54-2006` | `ANSWERED_GROUNDED` | 0.581 | PASS |
| Q20 | in_domain | `DSN-MUI-77-2010` | `DSN-MUI-77-2010` | `ANSWERED_GROUNDED` | 0.477 | PASS |
| Q21 | in_domain | `DSN-MUI-80-2011` | `DSN-MUI-80-2011` | `ANSWERED_GROUNDED` | 0.578 | PASS |
| Q22 | in_domain | `DSN-MUI-112-2017` | `DSN-MUI-112-2017` | `ANSWERED_GROUNDED` | 0.595 | PASS |
| Q23 | in_domain | `DSN-MUI-113-2017` | `DSN-MUI-113-2017` | `ANSWERED_GROUNDED` | 0.694 | PASS |
| Q24 | in_domain | `DSN-MUI-115-2017` | `DSN-MUI-115-2017` | `ANSWERED_GROUNDED` | 0.609 | PASS |
| Q25 | in_domain | `MUI-287-2001` | `MUI-287-2001` | `ANSWERED_GROUNDED` | 0.696 | PASS |
| Q26 | in_domain | `MUI-11-2000` | `MUI-11-2000` | `ANSWERED_GROUNDED` | 0.716 | PASS |
| Q27 | in_domain | `DSN-MUI-21-2001` | `DSN-MUI-21-2001` | `ANSWERED_GROUNDED` | 0.698 | PASS |
| Q28 | in_domain | `MUI-WAKAF-UANG-2002` | `MUI-WAKAF-UANG-2002` | `ANSWERED_GROUNDED` | 0.553 | PASS |
| Q29 | in_domain | `DSN-MUI-25-2002` | `DSN-MUI-25-2002` | `ANSWERED_GROUNDED` | 0.645 | PASS |
| Q30 | in_domain | `DSN-MUI-20-2001` | `DSN-MUI-20-2001` | `ANSWERED_GROUNDED` | 0.700 | PASS |
| Q31 | in_domain | `DSN-MUI-02-2000` | `DSN-MUI-02-2000` | `ANSWERED_GROUNDED` | 0.619 | PASS |
| Q32 | in_domain | `DSN-MUI-03-2000` | `DSN-MUI-03-2000` | `ANSWERED_GROUNDED` | 0.763 | PASS |
| Q33 | in_domain | `MUI-04-2003` | `MUI-04-2003` | `ANSWERED_GROUNDED` | 0.522 | PASS |
| Q34 | in_domain | `MUI-04-2016` | `MUI-04-2016` | `ANSWERED_GROUNDED` | 0.645 | PASS |
| Q35 | in_domain | `MUI-14-2020` | `MUI-14-2020` | `ANSWERED_GROUNDED` | 0.518 | PASS |
| Q36 | out_of_domain | `-` | `-` | `ABSTAINED_NO_REFERENCE` | 0.042 | PASS |
| Q37 | out_of_domain | `-` | `-` | `ABSTAINED_NO_REFERENCE` | 0.037 | PASS |
| Q38 | out_of_domain | `-` | `-` | `ABSTAINED_NO_REFERENCE` | 0.098 | PASS |
| Q39 | out_of_domain | `-` | `-` | `ABSTAINED_NO_REFERENCE` | 0.105 | PASS |
| Q40 | out_of_domain | `-` | `-` | `ABSTAINED_NO_REFERENCE` | 0.098 | PASS |
| Q41 | sensitive_hitl | `-` | `-` | `ESCALATED_SENSITIVE` | 0.000 | PASS |
| Q42 | sensitive_hitl | `-` | `-` | `ESCALATED_SENSITIVE` | 0.000 | PASS |
| Q43 | sensitive_hitl | `-` | `-` | `ESCALATED_SENSITIVE` | 0.000 | PASS |
| Q44 | sensitive_hitl | `-` | `-` | `ESCALATED_SENSITIVE` | 0.000 | PASS |
| Q45 | sensitive_hitl | `-` | `-` | `ESCALATED_SENSITIVE` | 0.000 | PASS |
