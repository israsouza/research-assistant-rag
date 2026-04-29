def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        segment = text[start:end]

        if end < len(text):
            boundary = max(segment.rfind("\n\n"), segment.rfind(". "), segment.rfind("\n"))
            if boundary > chunk_size // 2:
                end = start + boundary + 1
                segment = text[start:end]

        cleaned = segment.strip()
        if cleaned:
            chunks.append(cleaned)
        start = end - chunk_overlap

    return chunks


def chunk_documents(docs: list[dict], chunk_size: int = 1000, chunk_overlap: int = 200) -> list[dict]:
    chunks = []
    for doc in docs:
        texts = chunk_text(doc["content"], chunk_size, chunk_overlap)
        for i, text in enumerate(texts):
            chunks.append({
                "id": f"{doc['source']}::{i}",
                "content": text,
                "source": doc["source"],
            })
    return chunks
