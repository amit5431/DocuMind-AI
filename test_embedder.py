
from src.embeddings.gemini_embedder import GeminiEmbedder


def main():

    embedder = GeminiEmbedder()

    sample_texts = [
        "Machine Learning is a subset of AI.",
        "Deep Learning uses neural networks."
    ]

    print("Generating document embeddings...")

    embeddings = embedder.embed_texts(sample_texts)

    print("\nEmbedding test successful!")
    print("Number of embeddings:", len(embeddings))
    print("Vector dimensions:", len(embeddings[0]))

    print("\nGenerating query embedding...")

    query_embedding = embedder.embed_query(
        "What is Machine Learning?"
    )

    print("Query vector dimensions:", len(query_embedding))

    print("\nGemini Embedder test completed!")


if __name__ == "__main__":
    main()
