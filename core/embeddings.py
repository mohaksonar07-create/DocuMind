"""Free embedding model that runs inside the app: no API key and no quota."""
from functools import lru_cache

import numpy as np

from utils.config import ROOT

MODEL = "BAAI/bge-small-en-v1.5"


class EmbeddingError(Exception):
    pass


@lru_cache(maxsize=1)
def _model():
    from fastembed import TextEmbedding
    return TextEmbedding(MODEL, cache_dir=str(ROOT / "data" / "models"))


def _unit(vectors) -> np.ndarray:
    array = np.asarray(list(vectors), dtype="float32")
    return array / np.linalg.norm(array, axis=1, keepdims=True).clip(min=1e-12)


def _run(method: str, data) -> np.ndarray:
    try:
        return _unit(getattr(_model(), method)(data, batch_size=16))
    except Exception as exc:
        raise EmbeddingError("The search model could not load. The first run needs internet to download it.") from exc


def embed_passages(texts: list) -> np.ndarray:
    return _run("passage_embed", texts)


def embed_query(text: str) -> np.ndarray:
    try:
        return _unit(_model().query_embed(text))[0]
    except Exception as exc:
        raise EmbeddingError("The search model could not load. The first run needs internet to download it.") from exc
