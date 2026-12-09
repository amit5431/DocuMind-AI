
from google import genai
from google.genai import types
from src.config.settings import Settings


class GeminiEmbedder:
    BATCH_SIZE = 64

    def __init__(self):
        Settings.validate()

        self.client = genai.Client(
            api_key=Settings.GEMINI_API_KEY
        )

        self.model = Settings.EMBEDDING_MODEL

    def embed_texts(
        self,
        texts: list[str],
        task_type: str = "RETRIEVAL_DOCUMENT"
    ) -> list[list[float]]:
        """
        Convert text into embedding vectors.
        """

        if not texts:
            return []

        if not all(
            isinstance(text, str) and text.strip()
            for text in texts
        ):
            raise ValueError(
                "All input texts must be non-empty strings."
            )

        embeddings: list[list[float]] = []
        for start in range(0, len(texts), self.BATCH_SIZE):
            batch = texts[start:start + self.BATCH_SIZE]
            contents: list[types.ContentUnion] = [
                text for text in batch
            ]
            response = self.client.models.embed_content(
                model=self.model,
                contents=contents,
                config={"task_type": task_type}
            )
            if not response.embeddings:
                raise RuntimeError(
                    "Gemini returned no embeddings for a text batch."
                )
            batch_embeddings = []
            for item in response.embeddings:
                if item.values is None:
                    raise RuntimeError(
                        "Gemini returned an embedding without vector values."
                    )
                batch_embeddings.append(
                    [float(value) for value in item.values]
                )
            embeddings.extend(batch_embeddings)

        if len(embeddings) != len(texts):
            raise RuntimeError(
                "Embedding count does not match input count."
            )

        return embeddings

    def embed_query(self, question: str) -> list[float]:
        """
        Generate embedding for a user question.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        embeddings = self.embed_texts(
            [question],
            task_type="RETRIEVAL_QUERY"
        )

        return embeddings[0]
