from pathlib import Path
import pdfplumber


def load_pdf(path: str | Path) -> str:
    path = Path(path)
    with pdfplumber.open(path) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n".join(pages).strip()


def load_documents(directory: str | Path) -> list[dict]:
    directory = Path(directory)
    docs = []
    for pdf_path in sorted(directory.glob("*.pdf")):
        text = load_pdf(pdf_path)
        if text:
            docs.append({"source": pdf_path.name, "content": text})
    return docs
