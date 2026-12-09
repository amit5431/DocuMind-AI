
from pathlib import Path

from src.ingestion.pipeline import process_pdf


def main():

    pdf_path = Path("sample.pdf")

    if not pdf_path.exists():
        print("Please add sample.pdf to project root.")
        return

    pdf_bytes = pdf_path.read_bytes()

    try:

        result = process_pdf(
            filename=pdf_path.name,
            pdf_bytes=pdf_bytes
        )

        print("\nPDF PIPELINE SUCCESSFUL!")

        print("\nDocument Information")
        print("--------------------")

        print("Filename:", result["filename"])
        print("Total Pages:", result["total_pages"])
        print("Processed Pages:", result["processed_pages"])
        print("Total Chunks:", result["total_chunks"])

        print("\nFirst 3 Chunks")
        print("--------------")

        for chunk in result["chunks"][:3]:

            print("\nChunk ID:", chunk["chunk_id"])
            print("Page Number:", chunk["page_number"])
            print("Text:", chunk["text"][:200])

        print("\nIntegration testing completed successfully!")

    except Exception as error:

        print("\nPipeline failed!")
        print("Error:", error)


if __name__ == "__main__":
    main()
