"""One FAISS index per document. Vectors are unit length, so inner product is cosine similarity."""
import faiss

from utils.config import ROOT

INDEXES = ROOT / "data" / "indexes"


def _path(doc_id: int):
    return INDEXES / f"{doc_id}.faiss"


def exists(doc_id: int) -> bool:
    return _path(doc_id).exists()


def save(doc_id: int, vectors) -> None:
    INDEXES.mkdir(parents=True, exist_ok=True)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(_path(doc_id)))


def search(doc_id: int, query, k: int) -> list:
    index = faiss.read_index(str(_path(doc_id)))
    scores, positions = index.search(query[None, :], min(k, index.ntotal))
    return [(float(s), int(p)) for s, p in zip(scores[0], positions[0])]


def delete(doc_id: int) -> None:
    _path(doc_id).unlink(missing_ok=True)
