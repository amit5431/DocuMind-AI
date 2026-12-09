
from pathlib import Path

from src.ingestion.pdf_loader import extract_pdf_pages


def main():

    pdf_path = Path("sample.pdf")

    if not pdf_path.exists():
        print("Please place a PDF named sample.pdf in project root.")
        return

    pdf_bytes = pdf_path.read_bytes()

    pages = extract_pdf_pages(pdf_bytes)

    print("\nPDF extraction successful!")
    print("Total extracted pages:", len(pages))

    for page in pages:

        print("\nPage Number:", page["page_number"])

        print("Extracted Text:")
        print(page["text"][:300])


if __name__ == "__main__":
    main()
