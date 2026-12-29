import pytest
from unittest.mock import MagicMock
from agent.profile import read_resume


def test_missing_file(tmp_path):
    path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        read_resume(path)


def test_empty_pdf(tmp_path, monkeypatch):
    path = tmp_path / "empty.pdf"
    path.write_bytes(b"")

    fake_page = MagicMock()
    fake_page.extract_text.return_value = ""

    fake_pdf = MagicMock()
    fake_pdf.pages = [fake_page]

    fake_open = MagicMock()
    fake_open.return_value.__enter__.return_value = fake_pdf

    monkeypatch.setattr("agent.profile.pdfplumber.open", fake_open)

    with pytest.raises(ValueError):
        read_resume(path)