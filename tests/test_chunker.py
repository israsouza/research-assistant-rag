import pytest
from src.ingestion.chunker import chunk_text, chunk_documents


class TestChunkText:
    def test_short_text_returns_single_chunk(self):
        text = "Short text."
        result = chunk_text(text, chunk_size=1000)
        assert result == ["Short text."]

    def test_long_text_produces_multiple_chunks(self):
        text = "word " * 500
        result = chunk_text(text, chunk_size=100, chunk_overlap=20)
        assert len(result) > 1

    def test_chunk_size_respected(self):
        text = "a" * 2000
        result = chunk_text(text, chunk_size=200, chunk_overlap=50)
        assert all(len(c) <= 250 for c in result)

    def test_overlap_creates_continuity(self):
        text = "sentence one. sentence two. sentence three. " * 30
        chunks = chunk_text(text, chunk_size=100, chunk_overlap=30)
        assert len(chunks) >= 2

    def test_empty_text_returns_empty_list(self):
        assert chunk_text("") == []

    def test_whitespace_only_returns_empty_list(self):
        assert chunk_text("   \n\n   ") == []


class TestChunkDocuments:
    def test_basic_chunking(self, sample_docs):
        chunks = chunk_documents(sample_docs)
        assert len(chunks) > 0

    def test_chunk_has_required_fields(self, sample_docs):
        chunks = chunk_documents(sample_docs)
        for chunk in chunks:
            assert "id" in chunk
            assert "content" in chunk
            assert "source" in chunk

    def test_chunk_ids_are_unique(self, sample_docs):
        chunks = chunk_documents(sample_docs)
        ids = [c["id"] for c in chunks]
        assert len(ids) == len(set(ids))

    def test_source_preserved_in_chunks(self, sample_docs):
        chunks = chunk_documents(sample_docs)
        sources = {c["source"] for c in chunks}
        assert "paper1.pdf" in sources
        assert "paper2.pdf" in sources

    def test_empty_docs_returns_empty(self):
        assert chunk_documents([]) == []

    def test_id_format_contains_source(self, sample_docs):
        chunks = chunk_documents([sample_docs[0]])
        assert all("paper1.pdf" in c["id"] for c in chunks)
