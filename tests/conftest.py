import re
import zlib

import numpy as np
import pytest

from core import embeddings, vector_store
from database import db_manager
from services import auth, document_service as docs


def fake_embed(texts):
    """Word-count vectors, so most tests need no model download."""
    vectors = np.zeros((len(texts), 64), dtype="float32")
    for row, text in enumerate(texts):
        for word in re.findall(r"\w+", text.lower()):
            vectors[row, zlib.crc32(word.encode()) % 64] += 1
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True).clip(min=1e-12)


@pytest.fixture(autouse=True)
def temp_storage(request, tmp_path, monkeypatch):
    monkeypatch.setattr(db_manager, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(docs, "UPLOADS", tmp_path / "uploads")
    monkeypatch.setattr(vector_store, "INDEXES", tmp_path / "indexes")
    monkeypatch.setenv("APP_MODE", "local")
    if "real_model" not in request.keywords:
        monkeypatch.setattr(embeddings, "embed_passages", fake_embed)
        monkeypatch.setattr(embeddings, "embed_query", lambda text: fake_embed([text])[0])
    auth.register("a@example.com", "password123")
