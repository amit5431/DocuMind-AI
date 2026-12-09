
from src.config.settings import Settings


def split_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[str]:
    """
    Split text into smaller overlapping chunks.

    Chunk size and overlap are measured in characters.
    """

    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    if chunk_size is None:
        chunk_size = Settings.CHUNK_SIZE

    if chunk_overlap is None:
        chunk_overlap = Settings.CHUNK_OVERLAP

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + chunk_size, text_length)

        # Try to end at a word boundary
        if end < text_length:
            boundary = text.rfind(" ", start, end)

            # Use the boundary only if it is reasonably close
            if boundary > start + chunk_size // 2:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        # Move forward while retaining overlapping context
        next_start = end - chunk_overlap

        # Prevent an infinite loop
        if next_start <= start:
            next_start = end

        start = next_start

    return chunks


def create_document_chunks(
    pages: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[dict]:
    """
    Create chunks from PDF pages while preserving page numbers.

    Each chunk contains:
    - chunk_id
    - page_number
    - text
    """

    if not isinstance(pages, list):
        raise TypeError("Pages must be a list.")

    all_chunks = []
    chunk_id = 0

    for page in pages:

        page_number = page.get("page_number")
        page_text = page.get("text", "")

        if page_number is None:
            raise ValueError("Page number is missing.")

        if not isinstance(page_text, str):
            raise TypeError("Page text must be a string.")

        if not page_text.strip():
            continue

        page_chunks = split_text(
            page_text,
            chunk_size,
            chunk_overlap
        )

        for chunk_text in page_chunks:

            all_chunks.append({
                "chunk_id": chunk_id,
                "page_number": page_number,
                "text": chunk_text
            })

            chunk_id += 1

    return all_chunks
