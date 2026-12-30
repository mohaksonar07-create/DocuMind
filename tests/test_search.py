import io

import pytest
from pypdf import PdfWriter

from core import embeddings, vector_store
from core.chunker import split_page
from services import document_service as docs, search_service
from tests.test_documents import text_pdf


def test_passages_are_bounded_and_keep_the_end():
    chunks = split_page("word " * 1000 + "finalword")
    assert len(chunks) > 1 and max(map(len, chunks)) <= 1200 and chunks[-1].endswith("finalword")


def test_search_finds_the_page_and_stays_private():
    writer, buffer = PdfWriter(), io.BytesIO()
    for text in ["Paging removes external fragmentation", "Deadlock needs four conditions"]:
        writer.append(io.BytesIO(text_pdf(text)))
    writer.write(buffer)
    docs.add(1, "os.pdf", buffer.getvalue())
    doc_id = docs.list_documents(1)[0]["id"]
    assert search_service.search(1, [doc_id], "deadlock conditions")[0]["page"] == 2
    assert search_service.search(2, [doc_id], "deadlock") == []
    docs.delete(1, doc_id)
    assert not vector_store.exists(doc_id)


@pytest.mark.real_model
def test_real_model_ranks_by_meaning():
    passages = ["Paging splits memory into fixed-size frames.",
                "Processes wait forever when each holds a resource another one needs.",
                "SQL joins combine rows from two tables."]
    vector_store.save(1, embeddings.embed_passages(passages))
    assert vector_store.search(1, embeddings.embed_query("What is a deadlock?"), 1)[0][1] == 1
