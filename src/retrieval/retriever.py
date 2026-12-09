
from src.embeddings.gemini_embedder import GeminiEmbedder
from src.vectorstore.faiss_store import FAISSVectorStore


class DocumentRetriever:

    def __init__(self, chunks: list):
        if not chunks:
            raise ValueError("No document chunks provided.")
        if any(
            not isinstance(chunk, dict)
            or not isinstance(chunk.get("text"), str)
            or not chunk["text"].strip()
            for chunk in chunks
        ):
            raise ValueError("Each document chunk must contain non-empty text.")

        self.chunks = chunks

        self.embedder = GeminiEmbedder()
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedder.embed_texts(
            texts,
            task_type="RETRIEVAL_DOCUMENT"
        )
        if not embeddings:
            raise RuntimeError("No embeddings were generated for the document.")

        dimension = len(embeddings[0])
        self.vector_store = FAISSVectorStore(
            dimension=dimension
        )
        self.vector_store.add_embeddings(
            embeddings=embeddings,
            metadata=chunks
        )

    def retrieve(self, question: str, top_k: int = 5) -> list:
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")
        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        query_embedding = self.embedder.embed_query(question)
        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )
