import pytest
from src.vectorstore.store import VectorStore


@pytest.fixture
def store(temp_dir):
    return VectorStore(persist_dir=temp_dir)


@pytest.fixture
def populated_store(store):
    chunks = [
        {"id": "rag::0", "content": "RAG uses vector search to retrieve relevant documents", "source": "rag.pdf"},
        {"id": "rag::1", "content": "Embeddings represent text as dense vectors", "source": "rag.pdf"},
        {"id": "nlp::0", "content": "Natural language processing handles text understanding", "source": "nlp.pdf"},
    ]
    store.add_chunks(chunks)
    return store


class TestVectorStore:
    def test_initial_count_is_zero(self, store):
        assert store.count() == 0

    def test_add_chunks_increases_count(self, store):
        store.add_chunks([{"id": "a::0", "content": "test content", "source": "a.pdf"}])
        assert store.count() == 1

    def test_duplicate_ids_not_added_twice(self, store):
        chunk = {"id": "x::0", "content": "some text", "source": "x.pdf"}
        store.add_chunks([chunk])
        store.add_chunks([chunk])
        assert store.count() == 1

    def test_search_returns_results(self, populated_store):
        results = populated_store.search("vector retrieval")
        assert len(results) > 0

    def test_search_returns_required_fields(self, populated_store):
        results = populated_store.search("embeddings")
        for r in results:
            assert "content" in r
            assert "source" in r
            assert "distance" in r

    def test_search_empty_store_returns_empty(self, store):
        assert store.search("anything") == []

    def test_search_n_results_limit(self, populated_store):
        results = populated_store.search("language", n_results=1)
        assert len(results) == 1

    def test_list_sources(self, populated_store):
        sources = populated_store.list_sources()
        assert "rag.pdf" in sources
        assert "nlp.pdf" in sources

    def test_list_sources_empty_store(self, store):
        assert store.list_sources() == []

    def test_delete_source(self, populated_store):
        populated_store.delete_source("nlp.pdf")
        sources = populated_store.list_sources()
        assert "nlp.pdf" not in sources
        assert "rag.pdf" in sources
