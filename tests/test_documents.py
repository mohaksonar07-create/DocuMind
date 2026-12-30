import io

from pypdf import PdfWriter

from services import document_service as docs


def text_pdf(text="Deadlock needs four conditions"):
    stream = f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET".encode()
    objects = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
               b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 300 200]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
               b"<</Length %d>>stream\n%s\nendstream" % (len(stream), stream),
               b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    out, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj%s endobj\n" % (number, body)
    table = b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"xref\n0 6\n0000000000 65535 f \n" + table + b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % len(out)


def blank_pdf(password=None):
    writer, buffer = PdfWriter(), io.BytesIO()
    writer.add_blank_page(200, 200)
    if password:
        writer.encrypt(password)
    writer.write(buffer)
    return buffer.getvalue()


def test_text_is_extracted_and_duplicates_refused():
    assert docs.add(1, "notes.pdf", text_pdf()) == (True, "Ready")
    assert "Deadlock" in docs.page_text(1, 1, 1)
    assert docs.add(1, "copy.pdf", text_pdf())[0] is False
    assert len(docs.list_documents(1)) == 1


def test_problem_files():
    assert docs.add(1, "fake.pdf", b"hello") == (False, "This is not a PDF file.")
    assert docs.add(1, "big.pdf", b"%PDF-" + bytes(21 * 1024 * 1024))[0] is False
    assert docs.add(1, "scan.pdf", blank_pdf()) == (False, "No text found")
    assert docs.add(1, "locked.pdf", blank_pdf("secret")) == (False, "Password-protected PDF.")
    assert docs.add(1, "broken.pdf", b"%PDF-1.4 broken")[0] is False


def test_delete_is_private_and_removes_the_file():
    docs.add(1, "notes.pdf", text_pdf())
    doc = docs.list_documents(1)[0]
    docs.delete(2, doc["id"])
    assert docs.page_text(2, doc["id"], 1) == "" and docs.file_bytes(doc["file"])
    docs.delete(1, doc["id"])
    assert not docs.list_documents(1) and docs.file_bytes(doc["file"]) is None
