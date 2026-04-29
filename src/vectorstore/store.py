import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

_EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
_COLLECTION_NAME = "papers"


class VectorStore:
    def __init__(self, persist_dir: str = "./data/chroma"):
        self._client = chromadb.PersistentClient(path=persist_dir)
        ef = SentenceTransformerEmbeddingFunction(model_name=_EMBEDDING_MODEL)
        self._collection = self._client.get_or_create_collection(
            name=_COLLECTION_NAME,
            embedding_function=ef,
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(self, chunks: list[dict]) -> None:
        existing = set(self._collection.get(ids=[c["id"] for c in chunks])["ids"])
        new = [c for c in chunks if c["id"] not in existing]
        if not new:
            return
        self._collection.add(
            ids=[c["id"] for c in new],
            documents=[c["content"] for c in new],
            metadatas=[{"source": c["source"]} for c in new],
        )

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        n = min(n_results, self._collection.count())
        if n == 0:
            return []
        results = self._collection.query(query_texts=[query], n_results=n)
        return [
            {
                "content": doc,
                "source": meta["source"],
                "distance": dist,
            }
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            )
        ]

    def list_sources(self) -> list[str]:
        if self._collection.count() == 0:
            return []
        all_items = self._collection.get()
        return sorted({m["source"] for m in all_items["metadatas"]})

    def count(self) -> int:
        return self._collection.count()

    def delete_source(self, source: str) -> None:
        results = self._collection.get(where={"source": source})
        if results["ids"]:
            self._collection.delete(ids=results["ids"])
