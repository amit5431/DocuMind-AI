
from src.utils.validators import validate_pdf_file


def main():

    # Test 1: Valid PDF signature
    valid_pdf = b"%PDF-1.4\nSample PDF content"

    result = validate_pdf_file(
        "sample.pdf",
        valid_pdf
    )

    print("Test 1: Valid PDF:", result)

    # Test 2: Invalid extension
    try:
        validate_pdf_file(
            "sample.txt",
            valid_pdf
        )
    except ValueError as error:
        print("Test 2:", error)

    # Test 3: Empty file
    try:
        validate_pdf_file(
            "empty.pdf",
            b""
        )
    except ValueError as error:
        print("Test 3:", error)

    # Test 4: Invalid PDF content
    try:
        validate_pdf_file(
            "fake.pdf",
            b"This is not a PDF file"
        )
    except ValueError as error:
        print("Test 4:", error)

    # Test 5: File size limit
    try:
        validate_pdf_file(
            "large.pdf",
            b"%PDF-1.4\n" + b"A" * 100,
            max_size_mb=0.00001
        )
    except ValueError as error:
        print("Test 5:", error)

    print("\nAll validation tests completed!")


if __name__ == "__main__":
    main()
