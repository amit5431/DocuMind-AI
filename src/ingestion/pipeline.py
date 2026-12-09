
from src.config.settings import Settings

from src.utils.validators import validate_pdf_file
from src.ingestion.pdf_loader import extract_pdf_pages
from src.ingestion.text_cleaner import clean_text
from src.ingestion.chunker import create_document_chunks


def process_pdf(
    filename: str,
    pdf_bytes: bytes
) -> dict:
    """
    Complete PDF ingestion pipeline.

    Steps:
    1. Validate PDF
    2. Extract text
    3. Clean extracted text
    4. Generate overlapping chunks
    5. Preserve page metadata

    Returns:
        Dictionary containing document information and chunks.
    """

    # Step 1: Validate PDF
    validate_pdf_file(
        filename=filename,
        file_bytes=pdf_bytes,
        max_size_mb=Settings.MAX_UPLOAD_SIZE_MB
    )

    # Step 2: Extract PDF pages
    pages = extract_pdf_pages(pdf_bytes)

    # Step 3: Clean text page by page
    cleaned_pages = []

    for page in pages:

        cleaned_text = clean_text(page["text"])

        if cleaned_text:
            cleaned_pages.append({
                "page_number": page["page_number"],
                "text": cleaned_text
            })

    if not cleaned_pages:
        raise ValueError("No readable text found in PDF.")

    # Step 4: Generate document chunks
    chunks = create_document_chunks(
        pages=cleaned_pages,
        chunk_size=Settings.CHUNK_SIZE,
        chunk_overlap=Settings.CHUNK_OVERLAP
    )

    if not chunks:
        raise ValueError("No chunks could be generated.")

    # Step 5: Return processed document
    result = {
        "filename": filename,
        "total_pages": len(pages),
        "processed_pages": len(cleaned_pages),
        "total_chunks": len(chunks),
        "chunks": chunks
    }

    return result
