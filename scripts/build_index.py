"""Skrip CLI untuk membangun ulang indeks vektor FAISS dari korpus JSON & folder data/pdfs/."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.vector_store import HybridFatwaVectorStore


def main() -> None:
    store = HybridFatwaVectorStore()
    total_chunks = store.build_index()
    docs = store.list_documents()
    print(f"[OK] Indeks FAISS berhasil dibangun di: {store.index_dir}")
    print(f"     Total dokumen fatwa : {len(docs)}")
    print(f"     Total potongan teks : {total_chunks}")
    print(f"     Dimensi vektor FAISS: {len(store.vocab)}")


if __name__ == "__main__":
    main()
