
from pathlib import Path

from src.rag.pipeline import RAGPipeline


def main():

    print("\nInitializing RAG Pipeline...")

    rag = RAGPipeline()

    # PDF file path
    pdf_path = Path("data/uploads/sample.pdf")

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF not found: {pdf_path}"
        )

    # Read PDF bytes
    with open(pdf_path, "rb") as file:
        pdf_bytes = file.read()

    # Process PDF
    print("\nProcessing PDF...")

    result = rag.process_document(
        pdf_bytes=pdf_bytes,
        filename=pdf_path.name
    )

    print("\nDocument Processing Result:")
    print(result)

    # Ask question
    question = "Explain the proposed solution of this project."
    print("\nQuestion:", question)
    print("\nGenerating answer...")

    answer = rag.ask_question(question)

    print("\nGenerated Answer:")
    print(answer["answer"])

    print("\nSources:")

    for i, source in enumerate(answer["sources"], start=1):
        print(f"\nSource {i}")
        print("Score:", source["score"])
        print("Text:", source["metadata"]["text"])

    print("\nRAG Pipeline Test Completed!")


if __name__ == "__main__":
    main()
