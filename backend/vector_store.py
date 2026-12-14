"""Hybrid Vector Store berbasis FAISS (IndexFlatIP) + BM25 untuk Korpus Fatwa."""

from collections import Counter
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np

from backend.config import settings
from backend.pdf_ingestor import FatwaChunk, load_all_corpus_chunks
from backend.text_utils import extract_features, tokenize


@dataclass
class RetrievalHit:
    """Hasil pencarian satu potongan fatwa beserta rincian skor vektor dan leksikal."""

    chunk: FatwaChunk
    vector_score: float
    lexical_score: float
    hybrid_score: float


class HybridFatwaVectorStore:
    """
    Mesin pencarian hibrida yang menggabungkan:
    1. Indeks Vektor FAISS (IndexFlatIP / Cosine Similarity pada vektor TF-IDF n-gram L2-normalized)
    2. BM25 Leksikal untuk ketepatan istilah fikih & nomor fatwa
    """

    def __init__(self, index_dir: Optional[Path] = None) -> None:
        self.index_dir = index_dir or settings.index_dir
        self.index_dir.mkdir(parents=True, exist_ok=True)

        self.chunks: List[FatwaChunk] = []
        self.vocab: Dict[str, int] = {}
        self.idf: Optional[np.ndarray] = None
        self.faiss_index: Optional[faiss.IndexFlatIP] = None

        # Struktur BM25
        self.doc_tokens: List[List[str]] = []
        self.doc_term_freqs: List[Counter] = []
        self.bm25_idf: Dict[str, float] = {}
        self.avg_doc_len: float = 1.0

    @property
    def _faiss_path(self) -> Path:
        return self.index_dir / "fatwa.faiss"

    @property
    def _meta_path(self) -> Path:
        return self.index_dir / "fatwa_metadata.json"

    def _chunk_indexable_text(self, chunk: FatwaChunk) -> str:
        """Gabungkan metadata penting dan isi teks agar judul & nomor fatwa ikut terindeks."""
        return (
            f"{chunk.nomor_fatwa} {chunk.judul} {chunk.kategori} "
            f"{chunk.bagian} {chunk.dalil_utama} {chunk.text}"
        )

    def _vectorize(self, features_list: List[str]) -> np.ndarray:
        """Mengubah daftar fitur teks menjadi vektor TF-IDF L2-normalized (float32) untuk FAISS."""
        dim = len(self.vocab)
        vec = np.zeros(dim, dtype=np.float32)
        if not features_list or dim == 0 or self.idf is None:
            return vec

        tf = Counter(features_list)
        for feat, count in tf.items():
            idx = self.vocab.get(feat)
            if idx is not None:
                # Sublinear TF scaling: 1 + log(tf)
                vec[idx] = (1.0 + math.log(count)) * float(self.idf[idx])

        norm = float(np.linalg.norm(vec))
        if norm > 0.0:
            vec /= norm
        return vec

    def build_index(self, chunks: Optional[List[FatwaChunk]] = None) -> int:
        """Membangun ulang indeks FAISS dan statistik BM25 dari seluruh korpus fatwa."""
        self.chunks = chunks if chunks is not None else load_all_corpus_chunks()
        if not self.chunks:
            raise ValueError("Korpus fatwa kosong. Pastikan data/corpus/fatwa_corpus.json tersedia.")

        # 1. Ekstraksi fitur gabungan untuk FAISS TF-IDF
        all_features: List[List[str]] = []
        df_counter: Counter = Counter()
        for chunk in self.chunks:
            raw_text = self._chunk_indexable_text(chunk)
            feats = extract_features(raw_text, expand_synonyms=False)
            all_features.append(feats)
            for unique_feat in set(feats):
                df_counter[unique_feat] += 1

        self.vocab = {feat: idx for idx, feat in enumerate(sorted(df_counter.keys()))}
        n_docs = len(self.chunks)
        self.idf = np.zeros(len(self.vocab), dtype=np.float32)
        for feat, idx in self.vocab.items():
            df = df_counter[feat]
            self.idf[idx] = math.log((n_docs + 1.0) / (df + 1.0)) + 1.0

        # 2. Bangun matriks vektor float32 L2-normalized dan masukkan ke FAISS IndexFlatIP
        matrix = np.vstack([self._vectorize(feats) for feats in all_features]).astype(np.float32)
        self.faiss_index = faiss.IndexFlatIP(matrix.shape[1])
        self.faiss_index.add(matrix)

        # 3. Bangun statistik BM25 leksikal
        self._build_bm25()

        # 4. Simpan ke disk
        self._save_to_disk()
        return len(self.chunks)

    def _build_bm25(self) -> None:
        """Menghitung statistik BM25 dari token kata setiap potongan fatwa."""
        self.doc_tokens = [
            tokenize(self._chunk_indexable_text(c), remove_stopwords=True, expand_synonyms=False)
            for c in self.chunks
        ]
        self.doc_term_freqs = [Counter(toks) for toks in self.doc_tokens]
        n_docs = len(self.doc_tokens)
        self.avg_doc_len = sum(len(t) for t in self.doc_tokens) / max(n_docs, 1)

        term_df: Counter = Counter()
        for toks in self.doc_tokens:
            for tok in set(toks):
                term_df[tok] += 1

        self.bm25_idf = {
            term: math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            for term, df in term_df.items()
        }

    def _bm25_scores(self, query_tokens: List[str], k1: float = 1.5, b: float = 0.75) -> List[float]:
        """Menghitung skor BM25 ternormalisasi [0, 1] berbasis kecocokan istilah substantif kueri."""
        if not query_tokens or not self.chunks:
            return [0.0] * len(self.chunks)

        unique_q = list(dict.fromkeys(query_tokens))
        raw_scores: List[float] = []
        # Skor maksimum teoretis jika seluruh token unik kueri muncul di dokumen
        max_possible = sum(self.bm25_idf.get(tok, 1.0) * (k1 + 1.0) for tok in unique_q)
        max_possible = max(max_possible, 1e-6)

        for idx, tf_map in enumerate(self.doc_term_freqs):
            doc_len = len(self.doc_tokens[idx])
            score = 0.0
            for tok in unique_q:
                tf = tf_map.get(tok, 0)
                if tf == 0:
                    continue
                idf = self.bm25_idf.get(tok, 0.0)
                denom = tf + k1 * (1.0 - b + b * (doc_len / max(self.avg_doc_len, 1.0)))
                score += idf * (tf * (k1 + 1.0)) / max(denom, 1e-6)
            raw_scores.append(min(score / max_possible, 1.0))

        return raw_scores

    def _save_to_disk(self) -> None:
        if self.faiss_index is None or self.idf is None:
            return
        faiss.write_index(self.faiss_index, str(self._faiss_path))
        payload = {
            "chunks": [c.to_dict() for c in self.chunks],
            "vocab": self.vocab,
            "idf": self.idf.tolist(),
        }
        self._meta_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def load_or_build(self) -> int:
        """Memuat indeks FAISS dari disk jika tersedia, atau membangun baru secara otomatis."""
        if self._faiss_path.exists() and self._meta_path.exists():
            try:
                payload = json.loads(self._meta_path.read_text(encoding="utf-8"))
                self.chunks = [FatwaChunk.from_dict(item) for item in payload["chunks"]]
                self.vocab = {k: int(v) for k, v in payload["vocab"].items()}
                self.idf = np.array(payload["idf"], dtype=np.float32)
                self.faiss_index = faiss.read_index(str(self._faiss_path))
                self._build_bm25()
                return len(self.chunks)
            except Exception:
                pass
        return self.build_index()

    def search(self, query: str, top_k: int = 4) -> List[RetrievalHit]:
        """
        Pencarian hibrida FAISS Cosine Similarity + BM25 Lexical Scoring.
        Mengembalikan maksimal `top_k` potongan fatwa terurut dari skor tertinggi.
        """
        if self.faiss_index is None or not self.chunks:
            self.load_or_build()

        q_features = extract_features(query, expand_synonyms=True)
        q_vec = self._vectorize(q_features).reshape(1, -1)

        # Ambil seluruh kandidat dari FAISS untuk digabung dengan skor BM25
        n_total = len(self.chunks)
        assert self.faiss_index is not None
        vec_scores_arr, vec_indices_arr = self.faiss_index.search(q_vec, n_total)

        vector_score_map: Dict[int, float] = {}
        for score, idx in zip(vec_scores_arr[0], vec_indices_arr[0]):
            if idx >= 0:
                vector_score_map[int(idx)] = float(max(0.0, min(1.0, score)))

        q_tokens = tokenize(query, remove_stopwords=True, expand_synonyms=True)
        bm25_list = self._bm25_scores(q_tokens)

        # Fusi hibrida: 55% FAISS Cosine Vector + 45% BM25 Lexical
        # Jika keduanya sangat lemah, skor tetap rendah agar Abstention Guardrail bekerja akurat.
        hits: List[RetrievalHit] = []
        for idx, chunk in enumerate(self.chunks):
            v_score = vector_score_map.get(idx, 0.0)
            l_score = bm25_list[idx]
            hybrid = 0.55 * v_score + 0.45 * l_score
            # Boost ringan hanya jika ada kecocokan leksikal nyata DAN vektor nyata
            if v_score >= 0.20 and l_score >= 0.25:
                hybrid = min(1.0, hybrid + 0.12)

            hits.append(
                RetrievalHit(
                    chunk=chunk,
                    vector_score=round(v_score, 4),
                    lexical_score=round(l_score, 4),
                    hybrid_score=round(hybrid, 4),
                )
            )

        hits.sort(key=lambda h: h.hybrid_score, reverse=True)
        return hits[:top_k]

    def list_documents(self) -> List[Dict]:
        """Daftar ringkasan dokumen unik yang saat ini terindeks di korpus."""
        if not self.chunks:
            self.load_or_build()

        grouped: Dict[str, Dict] = {}
        for chunk in self.chunks:
            if chunk.fatwa_id not in grouped:
                grouped[chunk.fatwa_id] = {
                    "fatwa_id": chunk.fatwa_id,
                    "nomor_fatwa": chunk.nomor_fatwa,
                    "judul": chunk.judul,
                    "lembaga": chunk.lembaga,
                    "tahun": chunk.tahun,
                    "kategori": chunk.kategori,
                    "source_type": chunk.source_type,
                    "chunk_count": 0,
                    "sumber_url": chunk.sumber_url,
                }
            else:
                existing_type = grouped[chunk.fatwa_id]["source_type"]
                if chunk.source_type not in existing_type:
                    grouped[chunk.fatwa_id]["source_type"] = f"{existing_type} + {chunk.source_type}"
            grouped[chunk.fatwa_id]["chunk_count"] += 1
        return list(grouped.values())
