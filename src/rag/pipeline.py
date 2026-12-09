
import logging

from src.ingestion.pipeline import process_pdf
from src.retrieval.retriever import DocumentRetriever
from src.rag.answer_generator import AnswerGenerator
from src.config.settings import Settings


logger = logging.getLogger(__name__)


class RAGPipeline:

    def __init__(self):
        self.retriever = None
        self.answer_generator = None
        self.document_info = None
        self.is_document_loaded = False

    def process_document(
        self,
        pdf_bytes: bytes,
        filename: str
    ) -> dict:
        """Process a PDF and create searchable embeddings."""
        document_data = process_pdf(
            filename=filename,
            pdf_bytes=pdf_bytes
        )

        chunks = document_data["chunks"]

        if not chunks:
            raise ValueError("No text chunks found in PDF.")

        new_retriever = DocumentRetriever(chunks)
        self.retriever = new_retriever

        self.document_info = {
            "filename": filename,
            "total_pages": document_data["total_pages"],
            "total_chunks": document_data["total_chunks"]
        }

        self.is_document_loaded = True

        logger.info(
            "Processed %s pages from uploaded document %s",
            document_data["total_pages"],
            filename,
        )
        return {
            "success": True,
            "message": "Document processed successfully!",
            "filename": filename,
            "total_pages": document_data["total_pages"],
            "total_chunks": document_data["total_chunks"]
        }

    def ask_question(self, question: str) -> dict:
        if not self.is_document_loaded or self.retriever is None:
            raise ValueError(
                "Please upload and process a PDF first."
            )

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        retrieved_chunks = self.retriever.retrieve(
            question=question,
            top_k=Settings.TOP_K
        )
        relevant_chunks = [
            item for item in retrieved_chunks
            if item["score"] >= Settings.MIN_RELEVANCE_SCORE
        ]

        if not relevant_chunks:
            return {
                "success": False,
                "question": question,
                "answer": (
                    "I could not find relevant information in the uploaded PDF."
                ),
                "sources": []
            }

        if self.answer_generator is None:
            self.answer_generator = AnswerGenerator()
        result = self.answer_generator.generate_answer(
            question=question,
            retrieved_chunks=relevant_chunks
        )

        return {
            "success": True,
            "question": question,
            "answer": result["answer"],
            "sources": relevant_chunks
        }
