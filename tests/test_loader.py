import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from src.ingestion.loader import load_pdf, load_documents


class TestLoadPdf:
    def test_returns_string(self, tmp_path):
        fake_path = tmp_path / "test.pdf"
        fake_path.write_bytes(b"fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Extracted content"

        with patch("src.ingestion.loader.pdfplumber.open") as mock_open:
            mock_open.return_value.__enter__.return_value.pages = [mock_page]
            result = load_pdf(fake_path)

        assert isinstance(result, str)
        assert "Extracted content" in result

    def test_handles_empty_pages(self, tmp_path):
        fake_path = tmp_path / "empty.pdf"
        fake_path.write_bytes(b"fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = None

        with patch("src.ingestion.loader.pdfplumber.open") as mock_open:
            mock_open.return_value.__enter__.return_value.pages = [mock_page]
            result = load_pdf(fake_path)

        assert result == ""

    def test_joins_multiple_pages(self, tmp_path):
        fake_path = tmp_path / "multi.pdf"
        fake_path.write_bytes(b"fake")

        pages = [MagicMock(), MagicMock()]
        pages[0].extract_text.return_value = "Page one"
        pages[1].extract_text.return_value = "Page two"

        with patch("src.ingestion.loader.pdfplumber.open") as mock_open:
            mock_open.return_value.__enter__.return_value.pages = pages
            result = load_pdf(fake_path)

        assert "Page one" in result
        assert "Page two" in result


class TestLoadDocuments:
    def test_empty_directory_returns_empty_list(self, temp_dir):
        assert load_documents(temp_dir) == []

    def test_ignores_non_pdf_files(self, temp_dir):
        Path(temp_dir, "readme.txt").write_text("not a pdf")
        Path(temp_dir, "data.csv").write_text("a,b,c")
        assert load_documents(temp_dir) == []

    def test_returns_correct_structure(self, temp_dir):
        pdf_path = Path(temp_dir, "paper.pdf")
        pdf_path.write_bytes(b"fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Paper content"

        with patch("src.ingestion.loader.pdfplumber.open") as mock_open:
            mock_open.return_value.__enter__.return_value.pages = [mock_page]
            docs = load_documents(temp_dir)

        assert len(docs) == 1
        assert docs[0]["source"] == "paper.pdf"
        assert "Paper content" in docs[0]["content"]

    def test_skips_empty_pdfs(self, temp_dir):
        pdf_path = Path(temp_dir, "empty.pdf")
        pdf_path.write_bytes(b"fake")

        mock_page = MagicMock()
        mock_page.extract_text.return_value = None

        with patch("src.ingestion.loader.pdfplumber.open") as mock_open:
            mock_open.return_value.__enter__.return_value.pages = [mock_page]
            docs = load_documents(temp_dir)

        assert docs == []
