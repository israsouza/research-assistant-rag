import pytest
import tempfile
from pathlib import Path


@pytest.fixture
def sample_docs():
    return [
        {
            "source": "paper1.pdf",
            "content": (
                "Retrieval Augmented Generation (RAG) combines retrieval systems with "
                "large language models. The model retrieves relevant documents before generating "
                "a response. This improves factual accuracy significantly. " * 10
            ),
        },
        {
            "source": "paper2.pdf",
            "content": (
                "Processamento de linguagem natural é uma área da inteligência artificial. "
                "Modelos de linguagem como BERT e GPT revolucionaram o campo. "
                "Embeddings semânticos permitem busca por similaridade. " * 10
            ),
        },
    ]


@pytest.fixture
def temp_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


@pytest.fixture
def sample_pdf(tmp_path):
    try:
        import pdfplumber
        import io
        from reportlab.pdfgen import canvas

        pdf_path = tmp_path / "test.pdf"
        buf = io.BytesIO()
        c = canvas.Canvas(buf)
        c.drawString(100, 750, "This is a test PDF for unit testing.")
        c.save()
        pdf_path.write_bytes(buf.getvalue())
        return pdf_path
    except ImportError:
        pytest.skip("reportlab not installed — skipping PDF fixture")
