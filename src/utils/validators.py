
def validate_pdf_file(
    filename: str,
    file_bytes: bytes,
    max_size_mb: float = 20.0
) -> bool:
    """
    Validate an uploaded PDF file.

    Checks:
    1. Filename extension
    2. Empty file
    3. PDF file signature
    4. Maximum file size

    Returns:
        True if valid.

    Raises:
        ValueError if validation fails.
    """

    # Check filename
    if not filename or not isinstance(filename, str):
        raise ValueError("Invalid filename.")

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are allowed.")

    # Check file content
    if not isinstance(file_bytes, bytes):
        raise ValueError("File content must be bytes.")

    if not file_bytes:
        raise ValueError("Uploaded file is empty.")

    # Check PDF signature
    # PDF header normally starts with %PDF-
    header = file_bytes[:1024]

    if b"%PDF-" not in header:
        raise ValueError("Invalid PDF file format.")

    # Check file size
    if max_size_mb <= 0:
        raise ValueError("Maximum file size must be positive.")

    file_size_mb = len(file_bytes) / (1024 * 1024)

    if file_size_mb > max_size_mb:
        raise ValueError(
            f"File is too large. Maximum allowed size is "
            f"{max_size_mb} MB."
        )

    return True
