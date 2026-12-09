from src.retrieval.retriever import DocumentRetriever


def main():

    sample_chunks = [
        {
            "chunk_id": 0,
            "page_number": 1,
            "text": "Machine Learning is a subset of Artificial Intelligence."
        },
        {
            "chunk_id": 1,
            "page_number": 2,
            "text": "Deep Learning uses artificial neural networks."
        },
        {
            "chunk_id": 2,
            "page_number": 3,
            "text": "Python is widely used for data science and machine learning."
        },
        {
            "chunk_id": 3,
            "page_number": 4,
            "text": "Natural Language Processing helps computers understand human language."
        }
    ]

    print("Initializing Document Retriever...")

    retriever = DocumentRetriever(sample_chunks)

    question = "What is Machine Learning?"

    print("\nQuestion:", question)
    print("\nRetrieving relevant information...")

    results = retriever.retrieve(question, top_k=2)

    for i, result in enumerate(results, start=1):

        print(f"\nResult {i}")
        print("Similarity Score:", round(result["score"], 4))
        print("Page:", result["metadata"]["page_number"])
        print("Text:", result["metadata"]["text"])

    print("\nRetriever test completed successfully!")


if __name__ == "__main__":
    main()