from src.rag.answer_generator import AnswerGenerator


def main():

    retrieved_chunks = [
        {
            "score": 0.92,
            "metadata": {
                "chunk_id": 0,
                "page_number": 1,
                "text": "Machine Learning is a subset of Artificial Intelligence that enables computers to learn from data without being explicitly programmed."
            }
        },
        {
            "score": 0.85,
            "metadata": {
                "chunk_id": 1,
                "page_number": 2,
                "text": "Supervised learning uses labeled datasets to train machine learning models."
            }
        }
    ]

    question = "What is Machine Learning?"

    print("Initializing Answer Generator...")

    generator = AnswerGenerator()

    print("\nQuestion:", question)
    print("\nGenerating answer...")

    result = generator.generate_answer( # type: ignore
        question=question,
        retrieved_chunks=retrieved_chunks
    )

    print("\nAI Answer:")
    print(result["answer"])

    print("\nSource Pages:")
    print(result["sources"])

    print("\nAnswer Generator test completed successfully!")


if __name__ == "__main__":
    main()