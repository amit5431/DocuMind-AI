
from io import BytesIO

from pypdf import PdfReader


def extract_pdf_pages(pdf_bytes: bytes) -> list[dict]:
    """
    Extract text from a PDF while preserving page numbers.

    Args:
        pdf_bytes: PDF file content in bytes.

    Returns:
        List of dictionaries containing page numbers and text.

    Example:
        [
            {
                "page_number": 1,
                "text": "Introduction to AI..."
            },
            {
                "page_number": 2,
                "text": "Machine Learning..."
            }
        ]
    """

    # Validate input
    if not pdf_bytes:
        raise ValueError("PDF file is empty.")

    try:
        # Read PDF from memory
        pdf_file = BytesIO(pdf_bytes)

        reader = PdfReader(pdf_file, strict=False)

        # Check encrypted PDF
        if reader.is_encrypted:
            try:
                result = reader.decrypt("")
            except Exception as error:
                raise ValueError(
                    "Unable to open encrypted PDF."
                ) from error
            if result == 0:
                raise ValueError("This PDF is password protected.")

        if len(reader.pages) == 0:
            raise ValueError("PDF contains no pages.")

        extracted_pages = []

        # Extract text page by page
        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

        # Check whether any readable text exists
        has_text = any(
            page["text"] for page in extracted_pages
        )

        if not has_text:
            raise ValueError(
                "No readable text found. "
                "This may be a scanned PDF requiring OCR."
            )

        return extracted_pages

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"PDF extraction failed: {error}"
        ) from error
