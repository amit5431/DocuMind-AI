
import faiss
import numpy as np
import pickle
from pathlib import Path


class FAISSVectorStore:

    def __init__(self, dimension: int):
        if dimension <= 0:
            raise ValueError("Embedding dimension must be positive.")
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.metadata = []

    def add_embeddings(self, embeddings: list, metadata: list):

        if len(embeddings) != len(metadata):
            raise ValueError("Embeddings and metadata count must match.")

        if not embeddings:
            return

        vectors = np.asarray(embeddings, dtype=np.float32)

        if vectors.ndim != 2 or vectors.shape[1] != self.dimension:
            raise ValueError("Invalid embedding dimensions.")

        if not np.isfinite(vectors).all():
            raise ValueError("Invalid embedding values.")
        if np.any(np.linalg.norm(vectors, axis=1) == 0):
            raise ValueError("Embedding vectors must not be zero.")

        faiss.normalize_L2(vectors)

        self.index.add(vectors)
        self.metadata.extend(metadata)

    def search(self, query_embedding: list, top_k: int = 5):

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        query_vector = np.asarray(
            [query_embedding], dtype=np.float32
        )

        if query_vector.ndim != 2 or query_vector.shape[1] != self.dimension:
            raise ValueError("Query dimension mismatch.")
        if not np.isfinite(query_vector).all():
            raise ValueError("Query embedding contains invalid values.")
        if np.linalg.norm(query_vector) == 0:
            raise ValueError("Query embedding must not be zero.")

        if self.index.ntotal == 0:
            return []

        faiss.normalize_L2(query_vector)

        scores, indices = self.index.search(
            query_vector,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):
            if idx != -1:
                results.append({
                    "score": float(score),
                    "metadata": self.metadata[idx]
                })

        return results

    def save(self, directory: str, filename: str = "document_index"):

        directory_path = Path(directory)
        directory_path.mkdir(parents=True, exist_ok=True)

        index_path = directory_path / f"{filename}.faiss"
        metadata_path = directory_path / f"{filename}.pkl"

        faiss.write_index(self.index, str(index_path))

        with open(metadata_path, "wb") as file:
            pickle.dump(self.metadata, file)

    @classmethod
    def load(cls, directory: str, dimension: int,
             filename: str = "document_index"):

        directory_path = Path(directory)

        index_path = directory_path / f"{filename}.faiss"
        metadata_path = directory_path / f"{filename}.pkl"

        if not index_path.exists() or not metadata_path.exists():
            raise FileNotFoundError("Saved FAISS files not found.")

        store = cls(dimension)
        store.index = faiss.read_index(str(index_path))

        with open(metadata_path, "rb") as file:
            store.metadata = pickle.load(file)

        if store.index.d != dimension:
            raise ValueError("Dimension mismatch.")

        if store.index.ntotal != len(store.metadata):
            raise ValueError("Metadata count mismatch.")

        return store
