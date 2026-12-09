
from src.config.settings import Settings


def main():

    print("Starting project configuration test...")

    Settings.validate()

    print("Project configuration loaded successfully!")

    print("Gemini Model:", Settings.GEMINI_MODEL)
    print("Embedding Model:", Settings.EMBEDDING_MODEL)

    print("Chunk Size:", Settings.CHUNK_SIZE)
    print("Chunk Overlap:", Settings.CHUNK_OVERLAP)
    print("Top K:", Settings.TOP_K)

    print("Upload Directory:", Settings.UPLOAD_DIR)
    print("Index Directory:", Settings.INDEX_DIR)

    print("\nPhase 1 setup completed successfully!")


if __name__ == "__main__":
    main()
