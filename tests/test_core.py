from io import BytesIO
from pathlib import Path

import pytest
from pypdf import PdfWriter

from src.config.settings import Settings
from src.ingestion.chunker import create_document_chunks, split_text
from src.ingestion.pdf_loader import extract_pdf_pages
from src.ingestion.pipeline import process_pdf
from src.rag.answer_generator import AnswerGenerator
from src.rag.pipeline import RAGPipeline
from src.utils.validators import validate_pdf_file
from src.vectorstore.faiss_store import FAISSVectorStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_settings_validation_reports_missing_api_key(monkeypatch):
    monkeypatch.setattr(Settings, "GEMINI_API_KEY", None)

    with pytest.raises(ValueError, match="GEMINI_API_KEY is required"):
        Settings.validate()


def test_settings_validation_rejects_invalid_relevance_score(monkeypatch):
    monkeypatch.setattr(Settings, "GEMINI_API_KEY", "configured")
    monkeypatch.setattr(Settings, "MIN_RELEVANCE_SCORE", 1.1)

    with pytest.raises(ValueError, match="between 0 and 1"):
        Settings.validate()


def test_pdf_validation_rejects_wrong_extension():
    with pytest.raises(ValueError, match="Only PDF files"):
        validate_pdf_file("document.txt", b"%PDF-1.4")


def test_pdf_loader_rejects_scanned_or_empty_text_pdf():
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    pdf_content = BytesIO()
    writer.write(pdf_content)

    with pytest.raises(ValueError, match="No readable text"):
        extract_pdf_pages(pdf_content.getvalue())


def test_ingestion_pipeline_processes_sample_pdf():
    pdf_bytes = (PROJECT_ROOT / "sample.pdf").read_bytes()

    result = process_pdf("sample.pdf", pdf_bytes)

    assert result["total_pages"] > 0
    assert result["processed_pages"] > 0
    assert result["total_chunks"] > 0
    assert all(chunk["text"].strip() for chunk in result["chunks"])
    assert all(chunk["page_number"] > 0 for chunk in result["chunks"])


def test_chunker_respects_size_and_overlap():
    text = " ".join(f"word{i}" for i in range(40))
    chunks = split_text(text, chunk_size=50, chunk_overlap=10)

    assert len(chunks) > 1
    assert all(len(chunk) <= 50 for chunk in chunks)
    assert chunks[0][-10:] in chunks[1]


def test_document_chunker_keeps_page_numbers():
    chunks = create_document_chunks(
        [
            {"page_number": 1, "text": "first page text"},
            {"page_number": 2, "text": "second page text"},
        ],
        chunk_size=30,
        chunk_overlap=5,
    )

    assert [chunk["page_number"] for chunk in chunks] == [1, 2]


def test_faiss_search_and_save_load(tmp_path):
    store = FAISSVectorStore(dimension=3)
    store.add_embeddings(
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
        [{"text": "first"}, {"text": "second"}],
    )

    result = store.search([0.9, 0.1, 0.0], top_k=1)

    assert result[0]["metadata"]["text"] == "first"
    assert result[0]["score"] > 0.9

    store.save(str(tmp_path))
    restored = FAISSVectorStore.load(str(tmp_path), dimension=3)

    assert restored.index.ntotal == 2
    assert restored.search([1.0, 0.0, 0.0])[0]["metadata"]["text"] == "first"


def test_faiss_rejects_invalid_vectors():
    store = FAISSVectorStore(dimension=2)

    with pytest.raises(ValueError, match="zero"):
        store.add_embeddings([[0.0, 0.0]], [{"text": "empty vector"}])
    with pytest.raises(ValueError, match="dimension"):
        store.search([1.0], top_k=1)


def test_answer_generator_abstains_without_retrieved_context():
    generator = AnswerGenerator.__new__(AnswerGenerator)
    result = generator.generate_answer(
        "What is documented?",
        [],
    )

    assert "could not find relevant information" in result["answer"]
    assert result["sources"] == []


def test_rag_pipeline_rejects_questions_without_a_processed_document():
    with pytest.raises(ValueError, match="process a PDF first"):
        RAGPipeline().ask_question("What does the PDF say?")


def test_streamlit_application_starts_without_external_api_calls():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(PROJECT_ROOT / "app.py")).run(timeout=10)

    assert not app.exception


def test_streamlit_application_disables_processing_without_api_key(monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.setattr(Settings, "GEMINI_API_KEY", None)
    app = AppTest.from_file(str(PROJECT_ROOT / "app.py")).run(timeout=10)

    assert not app.exception
    assert any(
        "GEMINI_API_KEY is required" in error.value
        for error in app.error
    )
    process_button = next(
        button for button in app.button if button.label == "Process PDF"
    )
    assert process_button.disabled
