from src.vectorstore.faiss_store import FAISSVectorStore


def main():

    embeddings = [
        [0.9, 0.1, 0.2],
        [0.1, 0.9, 0.2],
        [0.8, 0.2, 0.1]
    ]

    metadata = [
        {"text": "Machine Learning is a subset of AI.", "page_number": 1},
        {"text": "Deep Learning uses neural networks.", "page_number": 2},
        {"text": "AI helps computers learn.", "page_number": 3}
    ]

    store = FAISSVectorStore(dimension=3)

    print("Adding embeddings...")
    store.add_embeddings(embeddings, metadata)

    print("\nSearching...")
    results = store.search([0.85, 0.15, 0.2], top_k=2)

    for result in results:
        print("Score:", result["score"])
        print("Text:", result["metadata"]["text"])

    print("\nSaving index...")
    store.save("data/indexes")

    print("\nLoading index...")
    loaded_store = FAISSVectorStore.load(
        "data/indexes",
        dimension=3
    )

    print("Loaded vectors:", loaded_store.index.ntotal)
    print("\nFAISS test completed successfully!")


if __name__ == "__main__":
    main()