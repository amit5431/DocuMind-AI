
from src.ingestion.chunker import (
    split_text,
    create_document_chunks
)


def main():

    sample_pages = [
        {
            "page_number": 1,
            "text": (
                "Artificial Intelligence is a field of "
                "computer science. Machine Learning is a "
                "subset of Artificial Intelligence. "
                "Deep Learning uses neural networks. "
                "Natural Language Processing helps computers "
                "understand human language."
            )
        },
        {
            "page_number": 2,
            "text": (
                "Computer Vision enables machines to "
                "understand images and videos. "
                "Neural networks are used in deep learning."
            )
        }
    ]

    # Test 1: Simple text splitting
    chunks = split_text(
        sample_pages[0]["text"],
        chunk_size=100,
        chunk_overlap=20
    )

    print("\nTEST 1: TEXT SPLITTING")

    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i + 1}:")
        print(chunk)

    # Test 2: Document chunking
    document_chunks = create_document_chunks(
        sample_pages,
        chunk_size=100,
        chunk_overlap=20
    )

    print("\nTEST 2: DOCUMENT CHUNKING")

    for chunk in document_chunks:
        print("\nChunk ID:", chunk["chunk_id"])
        print("Page Number:", chunk["page_number"])
        print("Text:", chunk["text"])

    print("\nChunker testing completed successfully!")


if __name__ == "__main__":
    main()
