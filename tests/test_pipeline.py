import pytest
from unittest.mock import MagicMock, patch
from src.rag.pipeline import RAGPipeline


@pytest.fixture
def pipeline(temp_dir):
    with patch("src.rag.pipeline.LLMClient"):
        p = RAGPipeline(persist_dir=temp_dir)
        p._llm = MagicMock()
        p._llm.answer.return_value = "Mocked answer based on context."
        return p


class TestRAGPipeline:
    def test_initial_document_count_is_zero(self, pipeline):
        assert pipeline.document_count() == 0

    def test_list_sources_initially_empty(self, pipeline):
        assert pipeline.list_sources() == []

    def test_query_with_no_documents(self, pipeline):
        result = pipeline.query("What is RAG?")
        assert "answer" in result
        assert "sources" in result
        assert "chunks" in result
        assert result["sources"] == []

    def test_query_returns_answer_when_docs_exist(self, pipeline, sample_docs):
        from src.ingestion.chunker import chunk_documents
        chunks = chunk_documents(sample_docs)
        pipeline._store.add_chunks(chunks)

        result = pipeline.query("What is RAG?")
        assert result["answer"] == "Mocked answer based on context."
        assert len(result["sources"]) > 0

    def test_ingest_file_increases_count(self, pipeline, tmp_path):
        pdf_path = tmp_path / "paper.pdf"
        pdf_path.write_bytes(b"fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = "RAG content " * 50

        with patch("src.rag.pipeline.load_pdf") as mock_load:
            mock_load.return_value = "RAG content " * 50
            n = pipeline.ingest_file(pdf_path)

        assert n > 0
        assert pipeline.document_count() > 0

    def test_delete_source_removes_from_store(self, pipeline, sample_docs):
        from src.ingestion.chunker import chunk_documents
        chunks = chunk_documents(sample_docs)
        pipeline._store.add_chunks(chunks)

        pipeline.delete_source("paper1.pdf")
        sources = pipeline.list_sources()
        assert "paper1.pdf" not in sources

    def test_query_result_structure(self, pipeline, sample_docs):
        from src.ingestion.chunker import chunk_documents
        pipeline._store.add_chunks(chunk_documents(sample_docs))

        result = pipeline.query("embeddings")
        assert isinstance(result["answer"], str)
        assert isinstance(result["sources"], list)
        assert isinstance(result["chunks"], list)
