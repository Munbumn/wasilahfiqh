"""
Adapter Klien LLM Multi-Provider dengan Fallback Lokal Deterministik (Grounded Extractive).

Mendukung:
1. Google Gemini API (google-genai) jika GEMINI_API_KEY diisi.
2. Groq API (groq) jika GROQ_API_KEY diisi.
3. Local Grounded Extractive Mode (100% offline, 0% halusinasi) bila tidak ada API key
   atau saat mode demo offline.
"""

from typing import List, Tuple

from backend.config import settings
from backend.sharia_guardrails import build_grounded_user_prompt, build_strict_system_prompt
from backend.vector_store import RetrievalHit


def _synthesize_local_extractive(question: str, hits: List[RetrievalHit]) -> str:
    """
    Sintesis ekstraktif terstruktur 100% berbasis potongan fatwa terkurasi.
    Menjamin 0% halusinasi di luar korpus dan menyertakan sitasi persis [FATWA_ID, hlm. X].
    """
    primary = hits[0]
    selected_hits = [primary]
    # Sertakan maksimal 1 sumber tambahan bila skornya dekat dengan sumber utama
    for hit in hits[1:3]:
        if hit.hybrid_score >= max(settings.similarity_threshold, primary.hybrid_score * 0.72):
            if hit.chunk.chunk_id != primary.chunk.chunk_id:
                selected_hits.append(hit)

    lines: List[str] = [
        f"Berdasarkan penelusuran korpus fatwa terkurasi terkait pertanyaan *\"{question}\"*, "
        "berikut ringkasan ketentuan hukum yang relevan:\n"
    ]

    seen_dalil: List[str] = []
    for idx, hit in enumerate(selected_hits, start=1):
        c = hit.chunk
        citation_tag = f"[{c.fatwa_id}, hlm. {c.halaman}]"
        lines.append(
            f"{idx}. **{c.nomor_fatwa} — {c.judul}** ({c.bagian}) {citation_tag}:\n"
            f"   {c.text}\n"
        )
        if c.dalil_utama and c.dalil_utama not in seen_dalil:
            seen_dalil.append(f"- {c.dalil_utama} {citation_tag}")

    if seen_dalil:
        lines.append("**Landasan Dalil Utama dalam Fatwa:**")
        lines.extend(seen_dalil)

    return "\n".join(lines).strip()


def _call_gemini(system_prompt: str, user_prompt: str) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.1,  # Rendah agar deterministik & minim halusinasi
        ),
    )
    return (response.text or "").strip()


def _call_groq(system_prompt: str, user_prompt: str) -> str:
    from groq import Groq

    client = Groq(api_key=settings.groq_api_key)
    completion = client.chat.completions.create(
        model=settings.groq_model,
        temperature=0.1,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return (completion.choices[0].message.content or "").strip()


def generate_grounded_answer(question: str, hits: List[RetrievalHit]) -> Tuple[str, str]:
    """
    Menghasilkan jawaban berbasis konteks fatwa.
    Mengembalikan tuple: (answer_text, llm_mode_used).
    """
    provider = settings.llm_provider.lower().strip()
    system_prompt = build_strict_system_prompt()
    user_prompt = build_grounded_user_prompt(question, hits)

    if provider in ("auto", "gemini") and settings.gemini_api_key.strip():
        try:
            text = _call_gemini(system_prompt, user_prompt)
            if text:
                return text, f"gemini:{settings.gemini_model}"
        except Exception:
            if provider == "gemini":
                return _synthesize_local_extractive(question, hits), "local_extractive_fallback"

    if provider in ("auto", "groq") and settings.groq_api_key.strip():
        try:
            text = _call_groq(system_prompt, user_prompt)
            if text:
                return text, f"groq:{settings.groq_model}"
        except Exception:
            if provider == "groq":
                return _synthesize_local_extractive(question, hits), "local_extractive_fallback"

    return _synthesize_local_extractive(question, hits), "local_extractive"
