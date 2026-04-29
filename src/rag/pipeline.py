from pathlib import Path

from src.ingestion.loader import load_pdf, load_documents
from src.ingestion.chunker import chunk_documents
from src.vectorstore.store import VectorStore
from src.llm.client import LLMClient


class RAGPipeline:
    def __init__(
        self,
        persist_dir: str = "./data/chroma",
        n_results: int = 5,
    ):
        self._store = VectorStore(persist_dir=persist_dir)
        self._llm = LLMClient()
        self._n_results = n_results

    def ingest_file(self, pdf_path: str | Path) -> int:
        path = Path(pdf_path)
        text = load_pdf(path)
        if not text:
            return 0
        chunks = chunk_documents([{"source": path.name, "content": text}])
        self._store.add_chunks(chunks)
        return len(chunks)

    def ingest_directory(self, directory: str | Path) -> int:
        docs = load_documents(directory)
        chunks = chunk_documents(docs)
        self._store.add_chunks(chunks)
        return len(chunks)

    def query(self, question: str) -> dict:
        results = self._store.search(question, n_results=self._n_results)
        if not results:
            return {
                "answer": "Nenhum documento relevante encontrado na base. Faça upload de artigos primeiro.",
                "sources": [],
                "chunks": [],
            }
        context = "\n\n---\n\n".join(
            f"[{r['source']}]\n{r['content']}" for r in results
        )
        answer = self._llm.answer(question, context)
        return {
            "answer": answer,
            "sources": sorted({r["source"] for r in results}),
            "chunks": results,
        }

    def list_sources(self) -> list[str]:
        return self._store.list_sources()

    def delete_source(self, source: str) -> None:
        self._store.delete_source(source)

    def document_count(self) -> int:
        return self._store.count()
